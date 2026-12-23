variable "aws_region" {
  type        = string
  default     = "ap-south-1"
  description = "AWS region for deployment"
}

variable "project_name" {
  type        = string
  default     = "cloudblitz-ai-cloudops"
  description = "Prefix for resource naming and tagging"
}

variable "vpc_cidr" {
  type    = string
  default = "10.0.0.0/16"
}

variable "public_subnet_cidr" {
  type    = string
  default = "10.0.1.0/24"
}

variable "availability_zone" {
  type    = string
  default = "ap-south-1a"
}

variable "instance_type" {
  type        = string
  default     = "t3.micro"
  description = "Keep t3.micro/t2.micro for AWS Free Tier eligibility checks (verify your account eligibility first!)"
}

variable "key_name" {
  type        = string
  default     = ""
  description = "Existing EC2 Key Pair name for SSH access (optional)"
}

variable "allowed_ssh_cidr" {
  type        = string
  default     = "127.0.0.1/32"
  description = "Restrict SSH to YOUR_PUBLIC_IP/32 (never leave 0.0.0.0/0 in production)"
}
