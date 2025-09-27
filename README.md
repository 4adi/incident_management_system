# Incident Management System — Starter Repository

## Overview

A simplified microservice incident management starter project using:
- FastAPI (Incident service)
- MongoDB (data store)
- Redis (cache & optional pubsub)
- Dapr (optional pub/sub & service invocation)
- Docker + docker-compose

## Architecture

```mermaid
flowchart LR
  A[User / API Client] -->|HTTP| B(Incident Service)
  B -->|store| C[MongoDB]
  B -->|cache| D[Redis]
  B -->|publish| E[Dapr Pub/Sub] --> F(Notification Service)
  G(Workflow Service) -->|invoke| B
