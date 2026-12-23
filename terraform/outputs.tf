output "vpc_id" {
  value = module.networking.vpc_id
}

output "public_subnet_id" {
  value = module.networking.public_subnet_id
}

output "ec2_public_ip" {
  value = module.ec2.public_ip
}

output "iam_role_arn" {
  value = module.iam.role_arn
}

output "next_step" {
  value = "Verify AWS Free Tier eligibility and billing alerts before running terraform apply. Run terraform destroy when finished!"
}
