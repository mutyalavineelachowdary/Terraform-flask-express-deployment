output "backend_public_ip" {
  description = "Flask Backend Public IP"
  value       = aws_instance.backend_server.public_ip
}

output "backend_private_ip" {
  description = "Flask Backend Internal VPC Private IP"
  value       = aws_instance.backend_server.private_ip
}

output "frontend_public_ip" {
  description = "Express Frontend Public IP"
  value       = aws_instance.frontend_server.public_ip
}

output "frontend_url" {
  description = "Express Frontend Live Application URL"
  value       = "http://${aws_instance.frontend_server.public_ip}:3000"
}

output "backend_api_url" {
  description = "Flask Backend Live API URL"
  value       = "http://${aws_instance.backend_server.public_ip}:5000"
}
