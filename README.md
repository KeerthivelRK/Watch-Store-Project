# Containerized Web Application Deployment Using Docker and Jenkins on AWS

This project demonstrates how to containerize a web application and deploy it on an AWS EC2 (Ubuntu) server using Docker, Docker Compose and a Jenkins pipeline. A small Flask watch store is used as the sample application.

## Tools used

| Tool | Purpose |
|---|---|
| Git and GitHub | Source code management |
| Docker | Packages the app into an image |
| Docker Compose | Runs the container with its port, volume and restart policy |
| Jenkins | Automates build, deployment and verification |
| AWS EC2 (Ubuntu) | Hosting server |

## Deployment flow

```mermaid
flowchart LR
    A[GitHub] --> B[Jenkins on the server]
    B --> C[Docker Compose build and up]
    C --> D[App container on port 5000]
    D --> E[Smoke check]
```

## Key files

- **Dockerfile:** uses `python:3.12-slim`, installs dependencies and runs the app with Gunicorn on port 5000.
- **docker-compose.yml:** builds the image, maps port `5000:5000`, stores data in the `watch_v2_data` volume and uses `restart: unless-stopped`.
- **Jenkinsfile:** defines three stages:
  1. **Checkout:** pulls the code from the repository.
  2. **Deploy with Docker Compose:** runs `docker compose up -d --build`, then lists the container status.
  3. **Smoke Check:** waits 5 seconds, then calls `/category/children` with `curl -f`. An HTTP error fails the build.

## Setup

### 1. Prepare the server

Install Git, Docker, the Docker Compose plugin, Jenkins and `curl` on an Ubuntu EC2 instance. Then let Jenkins run Docker:

```bash
sudo usermod -aG docker jenkins
sudo systemctl restart jenkins
```

In the security group, allow ports 22 (SSH), 8080 (Jenkins, default) and 5000 (app), restricted to your own IP.

### 2. Create the Jenkins job

1. Create a new **Pipeline** job.
2. Select **Pipeline script from SCM**, then **Git**.
3. Enter `https://github.com/KeerthivelRK/Watch-Store-Project.git` and your branch name.
4. Set the script path to `Jenkinsfile`, save, and click **Build Now**.

### 3. Verify

```bash
docker compose -p watch-store-project ps
```

Open `http://<EC2-public-IP>:5000`.

## Run without Jenkins

```bash
git clone https://github.com/KeerthivelRK/Watch-Store-Project.git
cd Watch-Store-Project
docker compose up -d --build
```

## Note

This is a demo application with simulated payments and no login. Use only dummy data.


