# Smart Grievance Management System

An AI-assisted university grievance management prototype that routes student complaints to relevant departments and supports resolution tracking.

## Features
- Student complaint submission and status tracking.
- Pretrained Hugging Face sentiment analysis and GPT-3.5 Turbo API integration.
- Complaint classification across six departments and three priority levels.
- Priority-based service-level agreement (SLA) deadlines.
- Duplicate complaint checking, escalation and email notification workflows.
- Authority dashboard and administrative statistics.

## Technology stack
React, Axios, Python, Flask, REST APIs, Hugging Face Transformers and OpenAI API. The current backend stores records in in-memory Python data structures.

## Workflow
Student submits complaint → Flask API → sentiment analysis and LLM classification → department and priority assignment → SLA calculation → authority review and status updates.

## Repository structure
- `backend/app.py`: Flask API and application workflows.
- `backend/classifier.py`: complaint classification integration.
- `backend/sentiment.py`: sentiment analysis.
- `backend/database.py`: in-memory storage.
- `frontend/`: React student and authority interfaces.

## Local development
Set up a Python virtual environment and install the backend dependencies, including Flask and the AI integration libraries. Configure API credentials securely using local environment variables or adapt the configuration to read them. Start the Flask backend and install the frontend dependencies with npm from the frontend project directory; use the start script defined in its package configuration.

## Limitations
- Uses pretrained models and external LLM APIs; no custom Transformer training is claimed.
- In-memory records are lost when the backend restarts.
- AI classifications require human review, especially for urgent complaints.
- Authentication, authorization, persistent storage and secure secret management need further work before production deployment.
- Do not submit sensitive student information to external APIs without appropriate safeguards.

## Author
Shre Harini AK
