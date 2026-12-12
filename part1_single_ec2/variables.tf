variable "aws_region" {
  description = "AWS Region to deploy resources into"
  type        = string
  default     = "ap-southeast-2"
}

variable "environment" {
  description = "Environment name for tagging"
  type        = string
  default     = "dev"
}

variable "instance_type" {
  description = "EC2 instance size"
  type        = string
  default     = "t3.small"
}

variable "project_name" {
  description = "Project name"
  type        = string
  default     = "terraform-single-ec2-vineela"
}
