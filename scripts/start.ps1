Write-Host "Starting CloudBlitz AI CloudOps Platform..." -ForegroundColor Cyan
docker compose up --build -d
Write-Host "Frontend: http://localhost:3000 | API Gateway: http://localhost:8000/docs | Prometheus: http://localhost:9090 | Grafana: http://localhost:3001" -ForegroundColor Green
