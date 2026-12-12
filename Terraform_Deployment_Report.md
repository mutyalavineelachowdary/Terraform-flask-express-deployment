# AWS Infrastructure as Code with Terraform
**Candidate:** Vineela Mutyala  
**Certification:** Tutedude DevOps Certification (Terraform Assignment)  
**GitHub Repository:** https://github.com/mutyalavineelachowdary/Terraform-flask-express-deployment
**Target AWS Region:** `ap-southeast-2` (Sydney)  
**AWS Account ID:** `738370936430`  

This project automates the deployment of a full-stack microservices application (Python Flask API backend and Node.js Express frontend) on Amazon Web Services across three distinct architectural tiers using HashiCorp Terraform.

---

## Project Structure
```text
Terraform_Vineela/
├── backend/                              # Flask API source code & Dockerfile
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                             # Express frontend source code & Dockerfile
│   ├── server.js
│   ├── Dockerfile
│   ├── package.json
│   └── public/index.html
├── part1_single_ec2/                     # Part 1: Single EC2 Co-hosted Deployment
│   ├── main.tf
│   ├── variables.tf
│   └── outputs.tf
├── part2_separate_ec2/                   # Part 2: Multi-EC2 Architecture with Dedicated VPC
│   ├── main.tf
│   ├── variables.tf
│   └── outputs.tf
├── part3_ecs_ecr_alb/                    # Part 3: AWS ECS Fargate, ECR, Multi-AZ VPC & ALB
│   ├── main.tf
│   ├── variables.tf
│   └── outputs.tf
├── screenshots/                          # Verification screenshots (Figures 1 to 7)
│   ├── screenshot_1_part1_apply.png
│   ├── screenshot_2_part1_browser.png
│   ├── screenshot_3_part2_apply.png
│   ├── screenshot_4_part2_browser.png
│   ├── screenshot_5_part3_ecr_push.png
│   ├── screenshot_6_part3_apply_alb.png
│   └── screenshot_7_part3_browser_live.png
├── Terraform_Deployment_Report.docx      # Complete Word report with embedded screenshots
├── Terraform_Deployment_Report.md        # Comprehensive Markdown submission report
├── docker-compose.yml                    # Local testing compose file
└── README.md
```

---

## Prerequisites (macOS Terminal)

1. **Install Terraform & AWS CLI:**
   ```zsh
   brew install terraform awscli
   ```
2. **Configure AWS Credentials:**
   ```zsh
   aws configure
   # Enter your AWS Access Key ID, Secret Access Key, and Default region (ap-southeast-2)
   ```
3. **Verify Docker Desktop is running:**
   ```zsh
   docker --version
   ```

---

## Step-by-Step Execution Guide

### Part 1: Deploy Both Flask and Express on a Single EC2 Instance
Both applications run on a single Ubuntu 22.04 LTS instance (Flask on port 5000, Express on port 3000), bootstrapped via `user_data` and managed with `systemd`.

```zsh
cd part1_single_ec2

# 1. Initialize Terraform provider plugins
terraform init

# 2. Review execution plan
terraform plan

# 3. Apply infrastructure
terraform apply -auto-approve

# 4. Access URLs returned in outputs:
# Frontend URL: http://<INSTANCE_PUBLIC_IP>:3000
# Backend API:  http://<INSTANCE_PUBLIC_IP>:5000

# 5. Clean up when finished (optional):
# terraform destroy -auto-approve
```

---

### Part 2: Deploy Flask and Express on Separate EC2 Instances
Provisions a dedicated VPC (`10.0.0.0/16`), public subnet (`10.0.1.0/24`), Internet Gateway, and two EC2 instances. The Express frontend communicates with the Flask backend over the private VPC subnet (`10.0.1.x:5000`), demonstrating network isolation.

```zsh
cd ../part2_separate_ec2

# 1. Initialize Terraform
terraform init

# 2. Plan and Apply
terraform plan
terraform apply -auto-approve

# 3. Access URLs:
# Frontend Live Application: http://<FRONTEND_PUBLIC_IP>:3000
# Backend Private Interconnect: http://<BACKEND_PRIVATE_IP>:5000 (Internal)

# 4. Clean up when finished (optional):
# terraform destroy -auto-approve
```

---

### Part 3: Deploy Flask and Express Using Docker and AWS Services (ECR, ECS Fargate, VPC, ALB)
Provisions dual AWS ECR repositories, a Multi-AZ VPC across 2 Availability Zones (`ap-southeast-2a` and `ap-southeast-2b`), an Application Load Balancer with target groups, an ECS Cluster, and serverless ECS Fargate tasks.

```zsh
# Step 3.1: Provision ECR Repositories and Networking first
cd ../part3_ecs_ecr_alb
terraform init
terraform plan
terraform apply -target=aws_ecr_repository.backend_repo -target=aws_ecr_repository.frontend_repo -auto-approve

# Step 3.2: Build and Push Docker Images to AWS ECR
cd ..
aws ecr get-login-password --region ap-southeast-2 | docker login --username AWS --password-stdin 738370936430.dkr.ecr.ap-southeast-2.amazonaws.com

# Build & Push Backend
docker build -t flask-backend ./backend
docker tag flask-backend:latest 738370936430.dkr.ecr.ap-southeast-2.amazonaws.com/flask-backend:latest
docker push 738370936430.dkr.ecr.ap-southeast-2.amazonaws.com/flask-backend:latest

# Build & Push Frontend
docker build -t express-frontend ./frontend
docker tag express-frontend:latest 738370936430.dkr.ecr.ap-southeast-2.amazonaws.com/express-frontend:latest
docker push 738370936430.dkr.ecr.ap-southeast-2.amazonaws.com/express-frontend:latest

# Step 3.3: Deploy ECS Cluster, Fargate Services, and Application Load Balancer
cd part3_ecs_ecr_alb
terraform apply -auto-approve

# Step 3.4: Access Live Cloud-Native Application via ALB
# Open the ALB DNS URL printed in outputs:
# http://<ALB_DNS_NAME> (Frontend UI on Port 80)
# http://<ALB_DNS_NAME>:5000 (Backend API on Port 5000)

# Step 3.5: Clean up all AWS resources to avoid billing
# terraform destroy -auto-approve
```

---

## State Management & Best Practices
- **Strict Variable Typing:** Documented in `variables.tf` across all modules.
- **Granular Outputs:** Public IPs, Private IPs, ALB DNS, and ECR endpoints exported in `outputs.tf`.
- **Remote S3 Backend Configuration:** Add to `terraform {}` block for enterprise team workflows:
  ```hcl
  terraform {
    backend "s3" {
      bucket         = "vineela-terraform-states-ap-southeast-2"
      key            = "devops/terraform.tfstate"
      region         = "ap-southeast-2"
      dynamodb_table = "terraform-lock-table"
      encrypt        = true
    }
  }
  ```
