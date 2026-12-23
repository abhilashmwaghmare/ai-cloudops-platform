variable "project_name" { type = string }

data "aws_iam_policy_document" "ec2_assume" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["ec2.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "readonly_collector" {
  name               = "${var.project_name}-readonly-role"
  assume_role_policy = data.aws_iam_policy_document.ec2_assume.json
  tags               = { Name = "${var.project_name}-readonly-role" }
}

# Least-privilege read-only policy for optional EC2/CloudWatch resource discovery
data "aws_iam_policy_document" "readonly_describe" {
  statement {
    effect = "Allow"
    actions = [
      "ec2:DescribeInstances",
      "ec2:DescribeVolumes",
      "ec2:DescribeRegions",
      "cloudwatch:GetMetricStatistics",
      "cloudwatch:ListMetrics"
    ]
    resources = ["*"]
  }
}

resource "aws_iam_role_policy" "readonly_attach" {
  name   = "${var.project_name}-readonly-policy"
  role   = aws_iam_role.readonly_collector.id
  policy = data.aws_iam_policy_document.readonly_describe.json
}

resource "aws_iam_instance_profile" "profile" {
  name = "${var.project_name}-instance-profile"
  role = aws_iam_role.readonly_collector.name
}

output "role_arn" { value = aws_iam_role.readonly_collector.arn }
output "instance_profile_name" { value = aws_iam_instance_profile.profile.name }
