# End-to-End CI/CD Pipeline & Container Orchestration with Monitoring

![Jenkins](https://img.shields.io/badge/Jenkins-CI%2FCD-D24939?logo=jenkins)
![Docker](https://img.shields.io/badge/Docker-Swarm-2496ED?logo=docker)
![AWS](https://img.shields.io/badge/AWS-EC2%20%7C%20CloudWatch-FF9900?logo=amazon-aws)
![Prometheus](https://img.shields.io/badge/Prometheus-Monitoring-E6522C?logo=prometheus)
![Grafana](https://img.shields.io/badge/Grafana-Dashboards-F46800?logo=grafana)

## Overview

Full CI/CD pipeline for a Python/MySQL application running on Docker Swarm across AWS EC2 instances. Jenkins automates build → test → deploy with SonarQube quality gates. Prometheus and Grafana provide real-time monitoring with DORA metrics tracking.

## Architecture

```
Developer Push
      │
      ▼
  GitHub Repo ──── Webhook ────▶ Jenkins Pipeline
                                       │
                          ┌────────────┼────────────┐
                          ▼            ▼             ▼
                      Build &      SonarQube     Unit Tests
                      Docker       Quality        (pytest)
                      Image         Gate
                          │
                          ▼
                   Docker Registry
                          │
                          ▼
               Docker Swarm (AWS EC2)
               ┌──────────────────────┐
               │  Manager Node (EC2)  │
               │  ├── app replica 1   │
               │  ├── app replica 2   │
               │  ├── MySQL container │
               │  └── Nginx LB        │
               └──────────────────────┘
                          │
                    ┌─────┴─────┐
                    ▼           ▼
               Prometheus    CloudWatch
                    │
                    ▼
                 Grafana
              (DORA Metrics)
```

## Tech Stack

| Component | Technology |
|---|---|
| Application | Python (Flask) + MySQL |
| Containerisation | Docker + Docker Swarm |
| CI/CD | Jenkins |
| Code Quality | SonarQube |
| Infrastructure | AWS EC2 |
| Monitoring | Prometheus + Grafana + CloudWatch |
| Alerting | Prometheus AlertManager |

## Project Structure

```
.
├── app/
│   ├── app.py           # Flask application
│   ├── requirements.txt
│   ├── Dockerfile
│   └── init.sql         # DB schema
├── monitoring/
│   ├── prometheus.yml
│   ├── alert_rules.yml
│   └── grafana-dashboard.json
├── scripts/
│   ├── deploy.sh
│   └── health-check.sh
├── docker-compose.yml   # Local development
├── docker-stack.yml     # Docker Swarm production
└── Jenkinsfile
```

## Quick Start

### Local Development

```bash
docker-compose up -d
# App runs at http://localhost:5000
```

### Production (Docker Swarm)

```bash
# Initialise Swarm on EC2 manager node
docker swarm init

# Deploy the stack
docker stack deploy -c docker-stack.yml appstack

# Check services
docker service ls
docker service ps appstack_app
```

### Jenkins Setup

1. Install Jenkins on EC2 (Java 17+)
2. Install plugins: Docker Pipeline, SonarQube Scanner, AWS CLI
3. Add credentials: Docker registry, SonarQube token, AWS keys
4. Create pipeline job pointing to this repo's Jenkinsfile

### Monitoring

```bash
# Prometheus at :9090, Grafana at :3000
docker-compose -f monitoring/docker-compose-monitoring.yml up -d

# Default Grafana login: admin / admin
```

## DORA Metrics Tracked

| Metric | Target |
|---|---|
| Deployment Frequency | Daily |
| Lead Time for Changes | < 1 hour |
| Change Failure Rate | < 5% |
| MTTR | < 30 minutes |

## Author

**Sri Charan Garikapati** — DevOps Engineer  
[LinkedIn](https://linkedin.com/in/Sricharan36) | [GitHub](https://github.com/garikapatisricharan-1408)
