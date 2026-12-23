# 🚀 Three-Tier App on Amazon EKS (CI/CD with CodeBuild & ECR)

A production-style *three-tier web application* demonstrating automated container builds, private registry management, and Kubernetes deployment on AWS.

Every git push to main triggers *AWS CodeBuild* to build the Docker image, push it to *Amazon ECR, and roll it out to **Amazon EKS*—connected cleanly to a backend database via Kubernetes Secrets.

![AWS](https://img.shields.io/badge/AWS-EKS%20%7C%20ECR%20%7C%20CodeBuild-232F3E?logo=amazonaws&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0.3-000000?logo=flask&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?logo=docker&logoColor=white)
![Kubernetes](https://img.shields.io/badge/Kubernetes-EKS-326CE5?logo=kubernetes&logoColor=white)

---

## 🏗️ Architecture & CI/CD Flow

text
GitHub (main)
   │  webhook push trigger
   ▼
AWS CodeBuild (buildspec.yml)
   │  1. Authenticate & build Docker image
   │  2. Push versioned image tag (commit SHA)
   ▼
Amazon ECR (Private Registry)
   │  image pulled by worker nodes
   ▼
Amazon EKS Cluster (k8s-deployment.yml)
   ├── LoadBalancer Service (port 80 → 5000)
   ├── App Deployment (Flask + Gunicorn, 2 replicas)
   │     ├── /          → Web UI (index.html)
   │     ├── /health    → Liveness & Readiness Probe
   │     └── /db-check  → Live DB Connectivity Test
   └── Kubernetes Secret (db-credentials)
         │
         ▼
   PostgreSQL / RDS Database (Private Subnet)


---

## 📁 Repository Structure

| File | Purpose |
| :--- | :--- |
| app.py | Flask API serving the UI, /health probe, and /db-check endpoint |
| index.html | Simple frontend with a button to test live database connectivity |
| requirements.txt | Python dependencies (flask, gunicorn, psycopg2-binary) |
| Dockerfile | Lightweight python:3.12-slim container image running Gunicorn |
| buildspec.yml | AWS CodeBuild instructions (ECR login → build → push → kubectl apply) |
| k8s-deployment.yml | EKS Deployment (with health probes) and LoadBalancer Service |
| db-secret.example.yaml | Template for database credentials (never commit real passwords) |

---

## ⚡ Quick Start

### 1. Create the ECR Repository
bash
aws ecr create-repository --repository-name eks-three-tier-app --region <REGION>


### 2. Create the Database Secret in EKS
Run this from your cluster admin/jump host (do *not* hardcode credentials in Git):
bash
kubectl create secret generic db-credentials \
  --from-literal=DB_HOST="<YOUR_DB_HOST>" \
  --from-literal=DB_PORT="5432" \
  --from-literal=DB_NAME="<YOUR_DB_NAME>" \
  --from-literal=DB_USER="<YOUR_DB_USER>" \
  --from-literal=DB_PASSWORD="<YOUR_DB_PASSWORD>"


> *Networking Tip:* Ensure your database Security Group allows inbound traffic on port 5432 from your EKS worker nodes' Security Group.

### 3. Update buildspec.yml Variables
Replace the placeholders in buildspec.yml with your AWS details:
yaml
AWS_DEFAULT_REGION: "<YOUR_REGION>"
AWS_ACCOUNT_ID: "<YOUR_ACCOUNT_ID>"
IMAGE_REPO_NAME: "eks-three-tier-app"
EKS_CLUSTER_NAME: "<YOUR_EKS_CLUSTER>"


### 4. Connect GitHub to AWS CodeBuild
1. Create an *AWS CodeBuild* project connected to this GitHub repo.
2. Enable *webhook triggers* on push to main.
3. Attach IAM permissions to the CodeBuild service role for:
   - Pushing images to *Amazon ECR*
   - Accessing your *Amazon EKS* cluster (aws eks update-kubeconfig + RBAC/Access Entry)

### 5. Deploy & Verify
Push any commit to main to trigger the pipeline, then verify on your cluster:
bash
kubectl get pods
kubectl get svc app-service

Open the EXTERNAL-IP of app-service in your browser and click *Test Database Connection*.

---

## 🛡️ Security Practices
- Credentials are injected at runtime via *Kubernetes Secrets*, never baked into Docker images or committed to Git.
- Each build is tagged with the *Git commit SHA* for traceability and easy rollbacks.
- Containers run behind *readiness and liveness probes* (/health) for zero-downtime rollouts.

---

## 🛠️ Tech Stack
- *Cloud & Orchestration:* AWS (EKS, ECR, CodeBuild, IAM, VPC)
- *Containerization:* Docker
- *Backend:* Python 3.12, Flask, Gunicorn
- *Database:* PostgreSQL (RDS or in-cluster)
-
