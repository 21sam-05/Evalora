# Evalora

**Practice intelligently. Improve measurably.**

An AI-powered adaptive interview readiness and calibrated evaluation engine.

## Problem Statement

Traditional interview preparation platforms provide generic questions and inconsistent feedback without identifying candidate-specific skill gaps or measuring improvement reliably.

Evalora aims to solve this problem through adaptive questioning, evidence-grounded answer evaluation, skill mastery tracking, and personalized practice recommendations.

## Planned Features

- Resume and job description skill-gap analysis
- Adaptive technical interview question engine
- Structured, rubric-based answer evaluation
- Reference-grounded feedback with evidence
- Per-topic mastery tracking
- Personalized practice plans
- Asynchronous evaluation processing
- Reproducible evaluator benchmarking

## Planned Technology Stack

- Backend: Django REST Framework
- Frontend: React, Vite
- Database: PostgreSQL, pgvector
- AI: Gemini, Pydantic, Tenacity
- Async processing: Celery, Redis
- Infrastructure: Docker, Docker Compose
- Testing: pytest
- CI/CD: GitHub Actions

## Evaluation Strategy

Evalora will compare a baseline LLM scorer against a rubric-based, reference-grounded evaluator using manually labeled answers.

Evaluation metrics:

- Mean Absolute Error (MAE)
- Spearman rank correlation
- Score variance across repeated runs
- Evaluation failure rate

Measured results will be published after experimentation.

## Backend Quality and Security

- JWT-based authentication with short-lived access tokens.
- Refresh token rotation and database-backed blacklisting.
- Secure password hashing and input validation.
- IP-based authentication rate limiting.
- Database-aware health monitoring.
- Automated API integration and security testing.

### Verified Test Results

| Metric | Result |
|--------|--------|
| Automated tests | 22/212 passed |
| Failed tests | 0 |
| Statement coverage (accounts and common) | 97% |
| Test execution time | 18.33 seconds |

Tests run inside Docker using PostgreSQL,
pytest, pytest-django and pytest-cov.

## Project Status

Under active development.