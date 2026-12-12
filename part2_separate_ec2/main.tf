terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# Fetch latest Ubuntu 22.04 LTS AMI
data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"]

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-amd64-server-*"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

# 1. Custom VPC, Internet Gateway & Subnets
resource "aws_vpc" "custom_vpc" {
  cidr_block           = var.vpc_cidr
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Name      = "terraform-multi-ec2-vpc"
    Candidate = "Vineela Mutyala"
    ManagedBy = "Terraform"
  }
}

resource "aws_internet_gateway" "igw" {
  vpc_id = aws_vpc.custom_vpc.id

  tags = {
    Name = "terraform-multi-ec2-igw"
  }
}

resource "aws_subnet" "public_subnet" {
  vpc_id                  = aws_vpc.custom_vpc.id
  cidr_block              = var.public_subnet_cidr
  map_public_ip_on_launch = true
  availability_zone       = "${var.aws_region}a"

  tags = {
    Name = "terraform-multi-ec2-public-subnet"
  }
}

resource "aws_route_table" "public_rt" {
  vpc_id = aws_vpc.custom_vpc.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.igw.id
  }

  tags = {
    Name = "terraform-multi-ec2-public-rt"
  }
}

resource "aws_route_table_association" "public_assoc" {
  subnet_id      = aws_subnet.public_subnet.id
  route_table_id = aws_route_table.public_rt.id
}

# 2. Security Groups
# Frontend SG: Allows port 3000 and SSH (22) from anywhere
resource "aws_security_group" "frontend_sg" {
  name        = "frontend-ec2-sg"
  description = "Allow inbound port 3000 and SSH"
  vpc_id      = aws_vpc.custom_vpc.id

  ingress {
    description = "Express Frontend Port"
    from_port   = 3000
    to_port     = 3000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    description = "Outbound"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "frontend-ec2-sg"
  }
}

# Backend SG: Allows port 5000 from Frontend SG and VPC CIDR, plus SSH
resource "aws_security_group" "backend_sg" {
  name        = "backend-ec2-sg"
  description = "Allow inbound port 5000 from Frontend SG and SSH"
  vpc_id      = aws_vpc.custom_vpc.id

  ingress {
    description     = "Flask API from Frontend SG"
    from_port       = 5000
    to_port         = 5000
    protocol        = "tcp"
    security_groups = [aws_security_group.frontend_sg.id]
  }

  ingress {
    description = "Flask API from VPC CIDR"
    from_port   = 5000
    to_port     = 5000
    protocol    = "tcp"
    cidr_blocks = [var.vpc_cidr]
  }

  ingress {
    description = "Flask API Public Access"
    from_port   = 5000
    to_port     = 5000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "backend-ec2-sg"
  }
}

# 3. Instance 1: Flask Backend EC2
resource "aws_instance" "backend_server" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.instance_type
  subnet_id                   = aws_subnet.public_subnet.id
  vpc_security_group_ids      = [aws_security_group.backend_sg.id]
  associate_public_ip_address = true

  root_block_device {
    volume_size = 20
    volume_type = "gp3"
  }

  user_data = <<-EOF
              #!/bin/bash
              set -ex
              apt-get update -y
              DEBIAN_FRONTEND=noninteractive apt-get install -y python3 python3-pip python3-venv git curl

              mkdir -p /opt/app/backend
              cd /opt/app/backend

              cat << 'PYEOF' > /opt/app/backend/app.py
              from flask import Flask, jsonify, request
              from flask_cors import CORS
              import socket
              from datetime import datetime

              app = Flask(__name__)
              CORS(app)

              ITEMS = [
                  {"id": 1, "title": "Part 2: Separate EC2 Architecture", "status": "Active"},
                  {"id": 2, "title": "Frontend -> Backend Private IP Interconnect", "status": "Connected"},
                  {"id": 3, "title": "VPC & Security Group Isolation", "status": "Secured"}
              ]

              @app.route("/", methods=["GET"])
              def health():
                  return jsonify({
                      "status": "healthy",
                      "tier": "Flask Backend Instance",
                      "hostname": socket.gethostname()
                  })

              @app.route("/api/status", methods=["GET"])
              def status():
                  return jsonify({
                      "status": "online",
                      "backend": "Python Flask",
                      "server_host": socket.gethostname(),
                      "server_time": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
                      "architecture": "Separate Backend EC2 Instance"
                  })

              @app.route("/api/items", methods=["GET", "POST"])
              def items():
                  if request.method == "POST":
                      data = request.get_json() or {}
                      item = {"id": len(ITEMS) + 1, "title": data.get("title", "New Item"), "status": "Active"}
                      ITEMS.append(item)
                      return jsonify(item), 201
                  return jsonify({"count": len(ITEMS), "items": ITEMS})

              if __name__ == "__main__":
                  app.run(host="0.0.0.0", port=5000)
              PYEOF

              cat << 'REQEOF' > /opt/app/backend/requirements.txt
              Flask==3.0.0
              Flask-Cors==4.0.0
              gunicorn==21.2.0
              REQEOF

              python3 -m venv /opt/app/backend/venv
              /opt/app/backend/venv/bin/pip install --upgrade pip
              /opt/app/backend/venv/bin/pip install -r /opt/app/backend/requirements.txt

              cat << 'SYSEOF' > /etc/systemd/system/flask-backend.service
              [Unit]
              Description=Flask Backend Service
              After=network.target

              [Service]
              User=root
              WorkingDirectory=/opt/app/backend
              ExecStart=/opt/app/backend/venv/bin/gunicorn --bind 0.0.0.0:5000 app:app --workers 2
              Restart=always
              RestartSec=5

              [Install]
              WantedBy=multi-user.target
              SYSEOF

              systemctl daemon-reload
              systemctl enable --now flask-backend
              EOF

  tags = {
    Name      = "backend-ec2-instance"
    Tier      = "Backend"
    Candidate = "Vineela Mutyala"
  }
}

# 4. Instance 2: Express Frontend EC2 (Points to backend's private IP)
resource "aws_instance" "frontend_server" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.instance_type
  subnet_id                   = aws_subnet.public_subnet.id
  vpc_security_group_ids      = [aws_security_group.frontend_sg.id]
  associate_public_ip_address = true
  depends_on                  = [aws_instance.backend_server]

  root_block_device {
    volume_size = 20
    volume_type = "gp3"
  }

  user_data = <<-EOF
              #!/bin/bash
              set -ex
              apt-get update -y
              DEBIAN_FRONTEND=noninteractive apt-get install -y git curl

              curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
              apt-get install -y nodejs

              mkdir -p /opt/app/frontend/public
              cd /opt/app/frontend

              cat << 'JSEOF' > /opt/app/frontend/server.js
              const express = require('express');
              const path = require('path');
              const cors = require('cors');

              const app = express();
              const PORT = process.env.PORT || 3000;
              const BACKEND_URL = process.env.BACKEND_URL || 'http://${aws_instance.backend_server.private_ip}:5000';

              app.use(cors());
              app.use(express.json());
              app.use(express.static(path.join(__dirname, 'public')));

              app.get('/api/config', (req, res) => {
                  res.json({ backendUrl: BACKEND_URL, port: PORT });
              });

              app.get('/api/proxy/status', async (req, res) => {
                  try {
                      const resp = await fetch(BACKEND_URL + '/api/status');
                      const data = await resp.json();
                      res.json(data);
                  } catch (e) {
                      res.status(502).json({ error: e.message, backendUrl: BACKEND_URL });
                  }
              });

              app.get('/api/proxy/items', async (req, res) => {
                  try {
                      const resp = await fetch(BACKEND_URL + '/api/items');
                      const data = await resp.json();
                      res.json(data);
                  } catch (e) {
                      res.status(502).json({ error: e.message, backendUrl: BACKEND_URL });
                  }
              });

              app.listen(PORT, '0.0.0.0', () => {
                  console.log('Frontend running on port ' + PORT);
                  console.log('Interconnected Backend URL: ' + BACKEND_URL);
              });
              JSEOF

              cat << 'PKEOF' > /opt/app/frontend/package.json
              {
                "name": "express-frontend",
                "version": "1.0.0",
                "main": "server.js",
                "dependencies": {
                  "express": "^4.18.2",
                  "cors": "^2.8.5"
                }
              }
              PKEOF

              cat << 'HTMLEOF' > /opt/app/frontend/public/index.html
              <!DOCTYPE html>
              <html>
              <head>
                <meta charset="utf-8">
                <title>DevOps Terraform Multi-EC2 | Vineela Mutyala</title>
                <style>
                  body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0b132b; color: #f8fafc; padding: 40px; }
                  .container { max-width: 800px; margin: 0 auto; background: #1c2541; padding: 30px; border-radius: 12px; box-shadow: 0 4px 20px rgba(0,0,0,0.5); }
                  h1 { color: #6fffe9; margin-top: 0; }
                  .badge { display: inline-block; padding: 4px 12px; background: #3a86ff; color: white; border-radius: 20px; font-weight: 600; font-size: 14px; }
                  .card { background: #3a506b; padding: 16px; border-radius: 8px; margin-top: 20px; }
                  pre { background: #0b132b; padding: 12px; border-radius: 6px; overflow-x: auto; color: #5bc0be; }
                </style>
              </head>
              <body>
                <div class="container">
                  <h1>🚀 Terraform Deployment: Multi-EC2 Architecture</h1>
                  <span class="badge">Part 2 Active</span>
                  <p><strong>Candidate:</strong> Vineela Mutyala</p>
                  <p><strong>Architecture:</strong> Express Frontend EC2 communicating over internal VPC subnet to Flask Backend EC2 at private IP <code>${aws_instance.backend_server.private_ip}:5000</code>.</p>
                  <div class="card">
                    <h3>Backend Live API Status (via internal VPC network):</h3>
                    <div id="status">Connecting to Backend EC2...</div>
                  </div>
                  <div class="card">
                    <h3>Backend Tasks:</h3>
                    <div id="items">Loading data...</div>
                  </div>
                </div>
                <script>
                  fetch('/api/proxy/status')
                    .then(r => r.json())
                    .then(d => document.getElementById('status').innerHTML = '<pre>' + JSON.stringify(d, null, 2) + '</pre>')
                    .catch(e => document.getElementById('status').innerText = 'Error: ' + e);

                  fetch('/api/proxy/items')
                    .then(r => r.json())
                    .then(d => document.getElementById('items').innerHTML = '<pre>' + JSON.stringify(d, null, 2) + '</pre>')
                    .catch(e => document.getElementById('items').innerText = 'Error: ' + e);
                </script>
              </body>
              </html>
              HTMLEOF

              cd /opt/app/frontend && npm install --production

              cat << 'SYSEOF' > /etc/systemd/system/express-frontend.service
              [Unit]
              Description=Express Frontend Service
              After=network.target

              [Service]
              User=root
              WorkingDirectory=/opt/app/frontend
              Environment=PORT=3000
              Environment=BACKEND_URL=http://${aws_instance.backend_server.private_ip}:5000
              ExecStart=/usr/bin/node server.js
              Restart=always
              RestartSec=5

              [Install]
              WantedBy=multi-user.target
              SYSEOF

              systemctl daemon-reload
              systemctl enable --now express-frontend
              EOF

  tags = {
    Name      = "frontend-ec2-instance"
    Tier      = "Frontend"
    Candidate = "Vineela Mutyala"
  }
}
