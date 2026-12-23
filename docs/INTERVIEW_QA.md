# CloudBlitz AI CloudOps – Technical Interview Questions & Answers

1. **Why use an API Gateway in front of microservices?**  
   It provides a single entry point for the frontend, centralizes CORS/error handling, hides internal service ports/URLs, and allows independent scaling and routing.

2. **Why did you use a shared PostgreSQL database with logical table ownership?**  
   For student/demo reproducibility without running 6 heavy database servers, while preserving clean service boundaries so each service can migrate to its own DB later.

3. **How do you prevent AI hallucinations or unsafe automated cloud deletions?**  
   AI outputs are grounded in live PostgreSQL telemetry snapshots, never fabricate live AWS billing data, clearly label estimates, and are strictly advisory (human approval required).

4. **Why include a rule-based fallback alongside Ollama?**  
   Students without GPUs or paid API keys can still demonstrate end-to-end intelligence reliably, and the platform gracefully degrades when the LLM is offline.

5. **How does RBAC work in your platform?**  
   Users authenticate via bcrypt-hashed passwords and receive signed JWTs containing their role (`admin`, `engineer`, `viewer`). FastAPI dependencies (`require_roles`) enforce access on write/admin endpoints.

6. **How do Prometheus and Grafana integrate?**  
   Every FastAPI service attaches middleware exposing `/metrics` (`cloudops_http_requests_total` and latency histograms). Prometheus scrapes them every 15s, and Grafana visualizes them via provisioned dashboards.

7. **How does Terraform apply least-privilege security?**  
   The IAM role grants only read-only `DescribeInstances`, `DescribeVolumes`, and CloudWatch read actions — zero write or delete permissions. SSH ingress is restricted to `allowed_ssh_cidr`.

8. **What does Trivy scan in your CI/CD pipeline?**  
   Trivy scans both the repository filesystem (`fs`) and built Docker images for `HIGH` and `CRITICAL` CVEs and misconfigurations.
