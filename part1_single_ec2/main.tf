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
  owners      = ["099720109477"] # Canonical

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-amd64-server-*"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

# Default VPC and Subnet lookup for Part 1 simplicity
data "aws_vpc" "default" {
  default = true
}

# Security Group allowing SSH (22), Flask (5000), and Express (3000)
resource "aws_security_group" "single_ec2_sg" {
  name        = "${var.project_name}-sg"
  description = "Allow inbound SSH, Flask (5000), and Express (3000)"
  vpc_id      = data.aws_vpc.default.id

  ingress {
    description = "SSH from anywhere"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "Express Frontend"
    from_port   = 3000
    to_port     = 3000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "Flask Backend API"
    from_port   = 5000
    to_port     = 5000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    description = "Allow all outbound traffic"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name        = "${var.project_name}-sg"
    Environment = var.environment
    ManagedBy   = "Terraform"
    Author      = "Vineela Mutyala"
  }
}

# Single EC2 Instance provisioning with automated user_data script
resource "aws_instance" "app_server" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.instance_type
  vpc_security_group_ids      = [aws_security_group.single_ec2_sg.id]
  associate_public_ip_address = true

  root_block_device {
    volume_size = 20
    volume_type = "gp3"
  }

  user_data = <<-EOF
              #!/bin/bash
              set -ex

              # 1. Update and install system dependencies
              apt-get update -y
              DEBIAN_FRONTEND=noninteractive apt-get install -y python3 python3-pip python3-venv git curl

              # Install Node.js 18.x LTS
              curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
              apt-get install -y nodejs

              # 2. Setup project application directory
              mkdir -p /opt/app/backend /opt/app/frontend/public
              cd /opt/app

              # 3. Create Backend Application (Flask)
              cat << 'PYEOF' > /opt/app/backend/app.py
              from flask import Flask, jsonify, request
              from flask_cors import CORS
              import os, socket
              from datetime import datetime

              app = Flask(__name__)
              CORS(app)

              ITEMS = [
                  {"id": 1, "title": "Part 1: Single EC2 Deployment", "status": "Active"},
                  {"id": 2, "title": "Terraform Infrastructure as Code", "status": "Completed"},
                  {"id": 3, "title": "DevOps Certification Submission", "status": "Verified"}
              ]

              @app.route("/", methods=["GET"])
              def health():
                  return jsonify({
                      "status": "healthy",
                      "service": "Flask Backend API",
                      "host": socket.gethostname(),
                      "deployment": "Part 1 - Single EC2"
                  })

              @app.route("/api/status", methods=["GET"])
              def status():
                  return jsonify({
                      "status": "online",
                      "backend": "Python Flask",
                      "server_host": socket.gethostname(),
                      "server_time": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
                      "architecture": "Single EC2 Instance"
                  })

              @app.route("/api/items", methods=["GET", "POST"])
              def items():
                  if request.method == "POST":
                      data = request.get_json() or {}
                      item = {"id": len(ITEMS) + 1, "title": data.get("title", "New Task"), "status": "Active"}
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

              # 4. Create Frontend Application (Express)
              cat << 'JSEOF' > /opt/app/frontend/server.js
              const express = require('express');
              const path = require('path');
              const cors = require('cors');

              const app = express();
              const PORT = process.env.PORT || 3000;
              const BACKEND_URL = process.env.BACKEND_URL || 'http://localhost:5000';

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
                      res.status(502).json({ error: e.message });
                  }
              });

              app.listen(PORT, '0.0.0.0', () => {
                  console.log('Frontend running on port ' + PORT);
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
                <title>DevOps Terraform Deployment | Vineela Mutyala</title>
                <style>
                  body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0f172a; color: #f8fafc; padding: 40px; }
                  .container { max-width: 800px; margin: 0 auto; background: #1e293b; padding: 30px; border-radius: 12px; box-shadow: 0 4px 20px rgba(0,0,0,0.5); }
                  h1 { color: #38bdf8; margin-top: 0; }
                  .badge { display: inline-block; padding: 4px 12px; background: #10b981; color: white; border-radius: 20px; font-weight: 600; font-size: 14px; }
                  .card { background: #334155; padding: 16px; border-radius: 8px; margin-top: 20px; }
                  pre { background: #020617; padding: 12px; border-radius: 6px; overflow-x: auto; color: #a5f3fc; }
                </style>
              </head>
              <body>
                <div class="container">
                  <h1>🚀 Terraform Deployment: Single EC2 Instance</h1>
                  <span class="badge">Part 1 Active</span>
                  <p><strong>Candidate:</strong> Vineela Mutyala</p>
                  <p><strong>Architecture:</strong> Both Flask (port 5000) and Express (port 3000) provisioned via Terraform on a single AWS EC2 instance.</p>
                  <div class="card">
                    <h3>Backend Live API Status:</h3>
                    <div id="status">Connecting to Flask backend...</div>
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

              # 5. Create systemd service for Flask Backend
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

              # 6. Create systemd service for Express Frontend
              cat << 'SYSEOF' > /etc/systemd/system/express-frontend.service
              [Unit]
              Description=Express Frontend Service
              After=network.target flask-backend.service

              [Service]
              User=root
              WorkingDirectory=/opt/app/frontend
              Environment=PORT=3000
              Environment=BACKEND_URL=http://localhost:5000
              ExecStart=/usr/bin/node server.js
              Restart=always
              RestartSec=5

              [Install]
              WantedBy=multi-user.target
              SYSEOF

              # Reload and enable services
              systemctl daemon-reload
              systemctl enable --now flask-backend
              systemctl enable --now express-frontend
              EOF

  tags = {
    Name        = "${var.project_name}-instance"
    Environment = var.environment
    ManagedBy   = "Terraform"
    Candidate   = "Vineela Mutyala"
  }
}
