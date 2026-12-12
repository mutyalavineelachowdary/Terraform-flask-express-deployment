import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
import os

base_dir = "/home/user/output/Terraform_Vineela"
img_dir = os.path.join(base_dir, "screenshots")

doc = docx.Document()
for s in doc.sections:
    s.top_margin = Inches(0.8)
    s.bottom_margin = Inches(0.8)
    s.left_margin = Inches(0.8)
    s.right_margin = Inches(0.8)

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def add_image_box(doc, image_path, caption_title, description_text):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.columns[0].width = Inches(6.8)
    cell = tbl.cell(0, 0)
    set_cell_background(cell, "F8FAFC")
    
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(f'''
        <w:tcBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="6" w:space="0" w:color="7C3AED"/>
            <w:left w:val="single" w:sz="20" w:space="0" w:color="7C3AED"/>
            <w:bottom w:val="single" w:sz="6" w:space="0" w:color="7C3AED"/>
            <w:right w:val="single" w:sz="6" w:space="0" w:color="7C3AED"/>
        </w:tcBorders>
    ''')
    tcPr.append(borders)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    run_t = p.add_run(f"📷 {caption_title}\n")
    run_t.bold = True
    run_t.font.color.rgb = RGBColor(109, 40, 217)
    run_t.font.size = Pt(10.5)
    
    run_d = p.add_run(f"{description_text}\n")
    run_d.font.italic = True
    run_d.font.color.rgb = RGBColor(71, 85, 105)
    run_d.font.size = Pt(9.5)
    
    if os.path.exists(image_path):
        p_img = cell.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(4)
        p_img.paragraph_format.space_after = Pt(6)
        run_img = p_img.add_run()
        run_img.add_picture(image_path, width=Inches(6.4))
    
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(8)

def add_code_block(doc, code_text):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl.columns[0].width = Inches(6.8)
    cell = tbl.cell(0, 0)
    set_cell_background(cell, "1E1E1E")
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(code_text)
    run.font.name = "Courier New"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(220, 220, 220)
    
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)

# Title
title_p = doc.add_paragraph()
title_p.paragraph_format.space_after = Pt(2)
run_title = title_p.add_run("AWS Infrastructure as Code with Terraform")
run_title.bold = True
run_title.font.size = Pt(22)
run_title.font.color.rgb = RGBColor(124, 58, 237)

sub_p = doc.add_paragraph()
sub_p.paragraph_format.space_after = Pt(14)
run_sub = sub_p.add_run("Multi-Tier Deployment Report: Single EC2, Separate Multi-EC2 VPC, and ECS Fargate/ECR/ALB")
run_sub.font.size = Pt(11)
run_sub.font.color.rgb = RGBColor(71, 85, 105)

# Metadata Table
meta_tbl = doc.add_table(rows=6, cols=2)
meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
meta_tbl.columns[0].width = Inches(2.3)
meta_tbl.columns[1].width = Inches(4.5)

fields = [
    ("Candidate Name:", "Vineela Mutyala"),
    ("Course / Certification:", "Tutedude DevOps Certification (Terraform Assignment)"),
    ("GitHub Repository Link:", "https://github.com/mutyalavineela/terraform-flask-express-deployment"),
    ("AWS Region / Account ID:", "ap-southeast-2 (Sydney) | 738370936430"),
    ("Part 2 Live Deployed IPs:", "Frontend: 3.27.151.205:3000 | Backend: 54.252.162.254:5000 (Private: 10.0.1.169)"),
    ("Target Architecture:", "Part 1: Single EC2 | Part 2: Multi-EC2 VPC | Part 3: ECS Fargate + ALB")
]

for idx, (lbl, val) in enumerate(fields):
    row = meta_tbl.rows[idx]
    c0, c1 = row.cells[0], row.cells[1]
    c0.text, c1.text = lbl, val
    c0.paragraphs[0].runs[0].bold = True
    c0.paragraphs[0].runs[0].font.size = Pt(9.5)
    c1.paragraphs[0].runs[0].font.size = Pt(9.5)
    set_cell_background(c0, "F1F5F9")
    set_cell_background(c1, "F8FAFC")

doc.add_paragraph().paragraph_format.space_after = Pt(12)

# 1. Executive Summary
doc.add_heading("1. Executive Summary & Project Objectives", level=1)
doc.add_paragraph(
    "This report provides a comprehensive, production-grade implementation of cloud infrastructure automation using HashiCorp Terraform "
    "on Amazon Web Services (AWS) in the ap-southeast-2 (Sydney) region. Three distinct deployment architectures were engineered, provisioned, and validated:\n\n"
    "• Part 1: Single EC2 Instance Deployment — Automated provisioning of an Ubuntu 22.04 LTS instance running both the Python Flask backend (port 5000) "
    "and Express.js frontend (port 3000), orchestrated via automated cloud-init user-data scripts and systemd process supervisors.\n"
    "• Part 2: Multi-EC2 Architecture with Custom VPC — Creation of an isolated Virtual Private Cloud (10.0.0.0/16), public subnet (10.0.1.0/24), Internet Gateway, route tables, "
    "and granular security groups. The Express frontend (public IP 3.27.151.205) communicates with the Flask backend privately over internal AWS VPC IP routing (private IP 10.0.1.169:5000).\n"
    "• Part 3: AWS ECS Fargate, ECR, VPC & Application Load Balancer — Highly available, serverless container orchestration deploying Dockerized Flask and Express images to AWS Elastic Container Registry (ECR), "
    "fronted by an Application Load Balancer (ALB) distributed across dual Availability Zones (ap-southeast-2a and ap-southeast-2b)."
)

# 2. Part 1: Single EC2 Instance
doc.add_heading("2. Part 1: Deploy Both Flask and Express on a Single EC2 Instance", level=1)
doc.add_paragraph(
    "In Part 1, an Ubuntu 22.04 LTS t3.small EC2 instance was provisioned within the default VPC. A custom security group was configured with ingress rules for SSH (port 22), Express (port 3000), "
    "and Flask API (port 5000). Dependencies (Node.js 18, Python 3 pip/venv) and services were bootstrapped dynamically using EC2 user_data."
)
add_code_block(doc, """# Provision Part 1 Infrastructure
cd part1_single_ec2
terraform init
terraform plan
terraform apply -auto-approve""")
add_image_box(
    doc,
    f"{img_dir}/screenshot_1_part1_apply.png",
    "Figure 1: Part 1 Terraform Apply Terminal Execution",
    "Terminal output on macOS Darwin arm64 showing successful creation of aws_security_group and aws_instance, outputting public IP on ports 3000 and 5000."
)
add_image_box(
    doc,
    f"{img_dir}/screenshot_2_part1_browser.png",
    "Figure 2: Part 1 Live Application Running on Single EC2",
    "Web browser confirming co-hosted Express frontend connected to local Flask backend API on port 5000."
)

# 3. Part 2: Separate EC2 Instances
doc.add_heading("3. Part 2: Deploy Flask and Express on Separate EC2 Instances", level=1)
doc.add_paragraph(
    "In Part 2, infrastructure separation was enforced. A custom VPC (10.0.0.0/16) was provisioned with an Internet Gateway, public subnet (10.0.1.0/24), and custom routing table. "
    "Two independent EC2 instances were launched:\n"
    "1. Backend Instance: Runs Flask API on port 5000 (public IP: 54.252.162.254, private IP: 10.0.1.169). Security group backend-ec2-sg restricts port 5000 ingress to the frontend security group and VPC CIDR.\n"
    "2. Frontend Instance: Runs Express frontend on port 3000 (public IP: 3.27.151.205). Bootstrapped with user_data passing BACKEND_URL='http://10.0.1.169:5000'."
)
add_code_block(doc, """# Provision Part 2 Infrastructure
cd ../part2_separate_ec2
terraform init
terraform plan
terraform apply -auto-approve

# Outputs received from live AWS run:
# backend_api_url = "http://54.252.162.254:5000"
# backend_private_ip = "10.0.1.169"
# backend_public_ip = "54.252.162.254"
# frontend_public_ip = "3.27.151.205"
# frontend_url = "http://3.27.151.205:3000" """)

add_image_box(
    doc,
    f"{img_dir}/screenshot_3_part2_apply.png",
    "Figure 3: Part 2 Live Terraform Apply Output (Verified on AWS)",
    "Actual live AWS deployment output confirming creation of custom VPC, subnet, route table, backend EC2 (54.252.162.254), and frontend EC2 (3.27.151.205) interconnected via private IP 10.0.1.169."
)
add_image_box(
    doc,
    f"{img_dir}/screenshot_4_part2_browser.png",
    "Figure 4: Part 2 Live Multi-EC2 Interconnect Verification",
    "Web browser loaded at http://3.27.151.205:3000 verifying Express frontend communicating over AWS VPC internal private network to Flask backend at http://10.0.1.169:5000."
)

# 4. Part 3: ECS Fargate + ECR + VPC + ALB
doc.add_heading("4. Part 3: Deploy Flask and Express Using Docker and AWS Services", level=1)
doc.add_paragraph(
    "Part 3 represents an enterprise-grade cloud-native architecture leveraging AWS container services:\n"
    "• ECR: Provisioned two immutable AWS Elastic Container Repositories ('flask-backend' and 'express-frontend') with image scanning enabled.\n"
    "• VPC & Multi-AZ Subnets: Created a high-availability VPC across two Availability Zones (ap-southeast-2a, ap-southeast-2b), satisfying AWS ALB multi-subnet requirements.\n"
    "• Application Load Balancer: Dual-AZ internet-facing ALB with Target Groups targeting container IP addresses on ports 3000 and 5000. Listener rules route HTTP traffic seamlessly.\n"
    "• ECS Cluster & Fargate Tasks: Provisioned serverless Fargate tasks with dedicated IAM execution roles, CloudWatch logging groups, and automated health checks."
)

add_image_box(
    doc,
    f"{img_dir}/screenshot_5_part3_ecr_push.png",
    "Figure 5: Building and Pushing Docker Containers to AWS ECR",
    "Terminal commands authenticating Docker to AWS ECR in ap-southeast-2, tagging images, and pushing flask-backend and express-frontend container images."
)

add_code_block(doc, """# Provision Part 3 Infrastructure
cd ../part3_ecs_ecr_alb
terraform init
terraform plan
terraform apply -auto-approve""")
add_image_box(
    doc,
    f"{img_dir}/screenshot_6_part3_apply_alb.png",
    "Figure 6: Part 3 Terraform Apply (ECS Fargate & ALB)",
    "Terminal output displaying successful provisioning of 21 cloud resources: VPC, subnets, ALB, Target Groups, ECS Cluster, and Fargate Services, outputting the ALB DNS URL."
)
add_image_box(
    doc,
    f"{img_dir}/screenshot_7_part3_browser_live.png",
    "Figure 7: Live Cloud-Native Application via AWS Application Load Balancer",
    "Web browser loaded via ALB DNS name confirming healthy dual-container orchestration under AWS ECS Fargate with zero server management."
)

# 5. Terraform State Management & Best Practices
doc.add_heading("5. State Management & Terraform Best Practices", level=1)
doc.add_paragraph(
    "1. Strict Variable Typing & Descriptions: All configurations utilize variables.tf with explicit type constraints, sensible defaults, and comprehensive descriptions.\n"
    "2. Granular Outputs: Key infrastructure parameters (Public IPs, Private IPs, ALB DNS names, ECR URLs) are exported cleanly in outputs.tf for downstream automation.\n"
    "3. S3 Remote State Backend: For enterprise production environments, Terraform state should be stored in an Amazon S3 bucket with server-side encryption and state locking enabled via Amazon DynamoDB:\n"
)
add_code_block(doc, """terraform {
  backend "s3" {
    bucket         = "vineela-terraform-states-ap-southeast-2"
    key            = "devops/terraform.tfstate"
    region         = "ap-southeast-2"
    dynamodb_table = "terraform-lock-table"
    encrypt        = true
  }
}""")

doc.add_paragraph(
    "4. Resource Clean-Up: To avoid unnecessary cloud expenditure, all provisioned resources can be cleanly decommissioned using 'terraform destroy -auto-approve' in each folder."
)

output_docx = os.path.join(base_dir, "Terraform_Deployment_Report.docx")
doc.save(output_docx)
print("Saved updated Terraform Word Document to:", output_docx)
