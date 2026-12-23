# AWS Free Tier & Terraform Deployment Guide (Mode B)

> **COST WARNING:** Always verify your actual AWS account Free Tier eligibility inside the **AWS Billing & Cost Management** console before running `terraform apply`. Not every AWS account has identical Free Tier benefits (for example, accounts older than 12 months are billed for EC2 usage).

## Services Avoided to Control Costs
- **No EKS** (avoids ~$73/month control plane charge)
- **No NAT Gateway** (avoids ~$32/month + data processing)
- **No managed RDS** in Terraform (PostgreSQL runs inside Docker Compose on the EC2 host)

## Potentially Billable Resources in Mode B
- `aws_instance` (`t3.micro` if outside Free Tier)
- `root_block_device` (`gp3`, 20 GB EBS volume)
- Public IPv4 address (AWS charges hourly for public IPv4 on non-free accounts)

## Recommended AWS Budget Setup
1. Open **AWS Billing → Budgets → Create Budget**.
2. Choose **Zero-spend budget** or **Monthly cost budget ($5.00)**.
3. Add your email address for 50%, 80%, and 100% alerts.

## Terraform Workflow
```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your existing key_name and YOUR_PUBLIC_IP/32

terraform init
terraform validate
terraform plan
# Review the plan carefully! Confirm you accept potential charges before applying:
terraform apply
```

## Mandatory Cleanup After Demo
```bash
cd terraform
terraform destroy
```
Verify in the AWS EC2 console that the instance and EBS volume are terminated.
