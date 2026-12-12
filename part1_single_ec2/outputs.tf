output "instance_id" {
  description = "EC2 Instance ID"
  value       = aws_instance.app_server.id
}

output "instance_public_ip" {
  description = "Public IP address of the EC2 instance"
  value       = aws_instance.app_server.public_ip
}

output "frontend_url" {
  description = "Express Frontend URL"
  value       = "http://${aws_instance.app_server.public_ip}:3000"
}

output "backend_api_url" {
  description = "Flask Backend API URL"
  value       = "http://${aws_instance.app_server.public_ip}:5000"
}

output "ssh_command" {
  description = "SSH Command to access the instance"
  value       = "ssh ubuntu@${aws_instance.app_server.public_ip}"
}
