output "alb_dns_name" {
  description = "Application Load Balancer Public DNS Name"
  value       = aws_lb.main_alb.dns_name
}

output "application_url" {
  description = "Live Frontend URL via ALB (Port 80)"
  value       = "http://${aws_lb.main_alb.dns_name}"
}

output "backend_api_url" {
  description = "Live Backend API URL via ALB (Port 5000)"
  value       = "http://${aws_lb.main_alb.dns_name}:5000"
}

output "ecr_backend_repo_url" {
  description = "ECR Repository URL for Flask Backend"
  value       = aws_ecr_repository.backend_repo.repository_url
}

output "ecr_frontend_repo_url" {
  description = "ECR Repository URL for Express Frontend"
  value       = aws_ecr_repository.frontend_repo.repository_url
}

output "ecs_cluster_name" {
  description = "Name of the provisioned ECS Cluster"
  value       = aws_ecs_cluster.app_cluster.name
}
