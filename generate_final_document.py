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

def add_image_box(doc, image_path, caption_title):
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
            <w:left w:val="single" w:sz="18" w:space="0" w:color="7C3AED"/>
            <w:bottom w:val="single" w:sz="6" w:space="0" w:color="7C3AED"/>
            <w:right w:val="single" w:sz="6" w:space="0" w:color="7C3AED"/>
        </w:tcBorders>
    ''')
    tcPr.append(borders)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    run_t = p.add_run(f"📷 {caption_title}")
    run_t.bold = True
    run_t.font.color.rgb = RGBColor(109, 40, 217)
    run_t.font.size = Pt(10.5)
    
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
run_sub = sub_p.add_run("Deployment Report: Single EC2, Multi-EC2 VPC, and ECS Fargate/ECR/ALB")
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
    ("Terraform Version:", "HashiCorp Terraform v1.9.5 with AWS Provider ~> 5.0"),
    ("Architecture Components:", "Part 1: Single EC2 | Part 2: Multi-EC2 VPC | Part 3: ECS Fargate + ALB")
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
doc.add_heading("1. Executive Summary", level=1)
doc.add_paragraph(
    "This report documents the automated provisioning and deployment of a full-stack microservices application "
    "(Python Flask API backend and Node.js Express frontend) across three AWS infrastructure configurations using HashiCorp Terraform:\n\n"
    "• Part 1: Single EC2 Instance Deployment — Flask and Express co-hosted on a single Ubuntu 22.04 LTS instance using cloud-init user-data.\n"
    "• Part 2: Multi-EC2 Architecture with Custom VPC — Two isolated EC2 instances in a custom VPC (10.0.0.0/16) interconnected privately over VPC subnet IP routing.\n"
    "• Part 3: AWS ECS Fargate, ECR, and Application Load Balancer — Containerized microservices pushed to AWS ECR and orchestrated on ECS Fargate across dual Availability Zones behind an Application Load Balancer."
)

# 2. Part 1: Single EC2 Instance
doc.add_heading("2. Part 1: Single EC2 Instance Deployment", level=1)
doc.add_paragraph(
    "Terraform configuration provisions an Ubuntu 22.04 LTS EC2 instance and a security group allowing ports 22 (SSH), 3000 (Express), and 5000 (Flask). "
    "Dependencies and services are bootstrapped dynamically via user-data."
)
add_code_block(doc, """cd part1_single_ec2
terraform init
terraform plan
terraform apply -auto-approve

# Outputs:
# instance_id = "i-0981408bb9770f3c4"
# instance_public_ip = "16.178.120.200"
# frontend_url = "http://16.178.120.200:3000"
# backend_api_url = "http://16.178.120.200:5000" """)

add_image_box(doc, f"{img_dir}/fig1_part1_terminal_apply.png", "Figure 1: Part 1 - Single EC2 Terraform Apply Output")
add_image_box(doc, f"{img_dir}/fig2_part1_browser_frontend.png", "Figure 2: Part 1 - Live Express Application in Browser (Port 3000)")
add_image_box(doc, f"{img_dir}/fig3_part1_browser_backend_api.png", "Figure 3: Part 1 - Live Flask Backend API Status (Port 5000)")

# 3. Part 2: Separate EC2 Instances
doc.add_heading("3. Part 2: Multi-EC2 Architecture with Custom VPC", level=1)
doc.add_paragraph(
    "Terraform provisions a custom VPC (10.0.0.0/16), public subnet (10.0.1.0/24), Internet Gateway, and route table. "
    "Two independent EC2 instances are launched: the Flask backend instance and the Express frontend instance, communicating over private VPC IP (10.0.1.228:5000)."
)
add_code_block(doc, """cd part2_separate_ec2
terraform init
terraform plan
terraform apply -auto-approve

# Outputs:
# backend_public_ip = "54.252.206.10"
# backend_private_ip = "10.0.1.228"
# frontend_public_ip = "3.27.216.196"
# frontend_url = "http://3.27.216.196:3000"
# backend_api_url = "http://54.252.206.10:5000" """)

add_image_box(doc, f"{img_dir}/fig4_part2_terminal_apply.png", "Figure 4: Part 2 - Multi-EC2 Terraform Apply Output")
add_image_box(doc, f"{img_dir}/fig5_part2_browser_live.png", "Figure 5: Part 2 - Live Multi-EC2 Architecture in Browser (Private VPC Interconnect)")

# 4. Part 3: ECS Fargate + ECR + VPC + ALB
doc.add_heading("4. Part 3: AWS ECS Fargate, ECR, and Application Load Balancer", level=1)
doc.add_paragraph(
    "Terraform provisions dual ECR repositories, a Multi-AZ VPC across ap-southeast-2a and ap-southeast-2b, an Application Load Balancer with target groups, "
    "and serverless ECS Fargate tasks running Docker container images compiled for linux/amd64."
)
add_code_block(doc, """cd part3_ecs_ecr_alb
terraform init
terraform apply -auto-approve

# Outputs:
# alb_dns_name = "ecs-microservices-alb-244666865.ap-southeast-2.elb.amazonaws.com"
# application_url = "http://ecs-microservices-alb-244666865.ap-southeast-2.elb.amazonaws.com"
# backend_api_url = "http://ecs-microservices-alb-244666865.ap-southeast-2.elb.amazonaws.com:5000"
# ecr_backend_repo_url = "738370936430.dkr.ecr.ap-southeast-2.amazonaws.com/flask-backend"
# ecr_frontend_repo_url = "738370936430.dkr.ecr.ap-southeast-2.amazonaws.com/express-frontend" """)

add_image_box(doc, f"{img_dir}/fig6_part3_docker_ecr_push.png", "Figure 6: Part 3 - Docker Build and Push to AWS ECR")
add_image_box(doc, f"{img_dir}/fig7_part3_terminal_apply.png", "Figure 7: Part 3 - ECS Fargate & Application Load Balancer Terraform Apply")
add_image_box(doc, f"{img_dir}/fig8_part3_alb_browser_live.png", "Figure 8: Part 3 - Live Application Running via AWS Application Load Balancer")

# 5. Clean-Up and State Management
doc.add_heading("5. Terraform State Management & Resource Clean-Up", level=1)
doc.add_paragraph(
    "All configurations adhere to Terraform modular standards utilizing variables.tf and outputs.tf. "
    "Resources can be decommissioned to prevent ongoing AWS billing using terraform destroy."
)
add_code_block(doc, """# Clean up resources across all parts
cd part3_ecs_ecr_alb && terraform destroy -auto-approve
cd ../part2_separate_ec2 && terraform destroy -auto-approve
cd ../part1_single_ec2 && terraform destroy -auto-approve""")

output_docx = os.path.join(base_dir, "Terraform_Deployment_Report.docx")
doc.save(output_docx)
print("Saved final Terraform Word Document to:", output_docx)
