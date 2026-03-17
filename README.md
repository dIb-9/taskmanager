# Task Manager — Flask + MySQL on K3s

A simple task manager web application built with Python Flask and MySQL, fully containerized with Docker and orchestrated on Kubernetes using K3s.

This project was built as a hands-on DevOps practice exercise, simulating a real-world scenario where a DevOps engineer receives application source code from a developer and takes ownership of containerization and orchestration.

---

## Project Overview

The app allows users to create, complete, and delete tasks. It is made up of two services:

- **Flask App** — a lightweight Python web application that serves the UI and handles task logic
- **MySQL** — a database that stores tasks persistently

The background color of the app is driven by a ConfigMap environment variable (`BG_COLOR`), demonstrating live configuration injection without rebuilding the image.

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Application | Python, Flask |
| Database | MySQL 8.0 |
| Containerization | Docker |
| Orchestration | Kubernetes (K3s) |
| Storage | K3s local-path provisioner |

---

## Project Structure

```
taskmanager/
├── app.py                  # Flask application source code
├── requirements.txt        # Python dependencies (Flask, mysql-connector)
├── Dockerfile              # Container image definition
├── templates/
│   └── index.html          # Frontend UI (background driven by BG_COLOR env var)
└── k8s/
    ├── ConfigMap.yml       # Non-sensitive configuration (DB connection, BG color)
    ├── Secret.yml          # Sensitive data (DB passwords, base64 encoded)
    ├── StorageClass.yml    # Storage class with Retain policy for data persistence
    ├── Hedless.yml         # Headless Service for MySQL StatefulSet DNS resolution
    ├── StateFulSet.yml     # MySQL StatefulSet with volumeClaimTemplates
    ├── Deployment.yml      # Flask app Deployment
    └── NodePort.yml        # NodePort Service to expose Flask app externally
```

---

## Kubernetes Objects

| Object | File | Purpose |
|--------|------|---------|
| ConfigMap | ConfigMap.yml | Stores DB connection details and BG_COLOR |
| Secret | Secret.yml | Stores DB_PASSWORD and MYSQL_ROOT_PASSWORD |
| StorageClass | StorageClass.yml | Defines local-path storage with Retain reclaim policy |
| Headless Service | Hedless.yml | Gives MySQL Pod a stable DNS identity |
| StatefulSet | StateFulSet.yml | Runs MySQL with persistent storage via volumeClaimTemplates |
| Deployment | Deployment.yml | Runs the Flask app, reads config from ConfigMap and Secret |
| NodePort Service | NodePort.yml | Exposes Flask app on port 31007 |
