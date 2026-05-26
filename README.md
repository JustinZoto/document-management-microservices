# Document Management Microservices Platform

A Dockerized document management system that was built with Flask microservices. The platform separates user authentication, document management, search, and logging into services that communicate through REST APIs.

## Features

- JWT-based authentication
- Group-based document access control
- Document creation and editing
- SHA-256 document hashing
- Distributed logging system
- Docker Compose deployment
- Inter-service communication using REST APIs

## Architecture

The system consists of four microservices:

### Users Service
- User creation and login
- JWT generation and verification
- Group lookup functionality

### Documents Service
- Document creation and editing
- Access validation
- SHA-256 hash generation

### Search Service
- Aggregates metadata across services
- Retrieves document ownership and modification data

### Logging Service
- Tracks document creation, editing, and search events
- Returns document log summaries

## Technologies Used

- Python
- Flask
- SQLite
- Docker
- Docker Compose
- REST APIs
- JWT / HMAC-SHA256
- SHA-256 hashing

## Running the Project

Build and start the services:

```bash
docker compose build
docker compose up