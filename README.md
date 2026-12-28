# 🚀 Three-Tier App on Amazon EKS

![AWS](https://img.shields.io/badge/AWS-EKS-FF9900)
![Python](https://img.shields.io/badge/Python-3.12-3776AB)
![Flask](https://img.shields.io/badge/Flask-Gunicorn-000000)
![PostgreSQL](https://img.shields.io/badge/RDS-PostgreSQL-4169E1)
![CI/CD](https://img.shields.io/badge/CI%2FCD-CodeBuild-2E7D32)

A containerized Flask application running on *Amazon EKS, connected to **Amazon RDS for PostgreSQL, and built and deployed with **AWS CodeBuild*.

## 🏗️ Architecture

mermaid
flowchart LR
    U[User] -->|HTTP 80| LB[Load Balancer]
    subgraph EKS[Amazon EKS]
        LB --> P1[Flask Pod 1]
        LB --> P2[Flask Pod 2]
    end
    P1 -->|5432| DB[(RDS PostgreSQL)]
    P2 -->|5432| DB
    GH[GitHub] --> CB[CodeBuild]
    CB -->|push image| ECR[Amazon ECR]
    CB -->|kubectl apply| EKS
    ECR -->|pull image| EKS


| Tier | Technology |
|---|---|
| Presentation | HTML and JavaScript, served by Flask |
| Application | Flask with Gunicorn |
| Data | Amazon RDS for PostgreSQL |

## ✨ Features

- Two replicas behind a load balancer
- Readiness and liveness probes on /health
- Database credentials supplied through a Kubernetes Secret
- Images tagged with the Git commit ID
- Live database test at /db-check

## 📁 Project Structure

| File | Purpose |
|---|---|
| app.py | Flask application |
| index.html | Web page |
| Dockerfile | Container image |
| buildspec.yml | CodeBuild pipeline |
| k8s-deployment.yml | Deployment and Service |
| db-secret.example.yaml | Example Secret |
| requirements.txt | Python dependencies |

## ⚙️ Deployment

*Prerequisites:* AWS CLI, kubectl, an EKS cluster and an RDS PostgreSQL instance in the same VPC, with a database named appdb.

1. Create the image repository.

bash
aws ecr create-repository --repository-name eks-three-tier-app --region ap-southeast-2


2. Create the database Secret.

bash
read -p "RDS endpoint: " HOST
read -s -p "DB password: " PW; echo
kubectl create secret generic db-credentials \
  --from-literal=DB_HOST="$HOST" --from-literal=DB_PORT=5432 \
  --from-literal=DB_NAME=appdb --from-literal=DB_USER=dbadmin \
  --from-literal=DB_PASSWORD="$PW"


3. Allow port 5432 on the RDS security group from the EKS cluster security group.
4. Create a CodeBuild project for this repository with *privileged mode* enabled.
5. Give the CodeBuild role these permissions:
   - AmazonEC2ContainerRegistryPowerUser
   - eks:DescribeCluster
   - CloudWatch Logs write access
   - Use of the GitHub connection
6. Add an EKS access entry for the role with AmazonEKSEditPolicy on the default namespace.
7. Set your cluster name in buildspec.yml, then start the build.
8. Get the application address.

bash
kubectl get svc app-service


## 🛠️ Troubleshooting

| Problem | Fix |
|---|---|
| Access denied to GitHub connection | Allow the CodeBuild role to use the connection |
| DNS_PROBE_FINISHED_NXDOMAIN | Wait a few minutes for the load balancer DNS |
| database "appdb" does not exist | Create appdb inside the RDS instance |
| Wrong or missing image | Keep image: __IMAGE_URI__ in the deployment file |

## 🔮 Roadmap

- [ ] GitHub Actions pipeline
- [ ] HTTPS
- [ ] AWS Secrets Manager
- [ ] Hide database error details from users

## 🧹 Cleanup

EKS, RDS and load balancers cost money while they exist. Delete the Service first with kubectl delete -f k8s-deployment.yml, then remove the cluster, database and ECR repository if you no longer need them.

## 👤 Author

*Farhad Ali Zahid*
[GitHub](https://github.com/farhadalizahid) · [LinkedIn](https://www.linkedin.com/in/farhad-ali-zahid-99a846446)
