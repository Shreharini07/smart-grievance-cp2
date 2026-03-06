Smart Grievance Management System
Overview

The Smart Grievance Management System is a web application that allows students to submit complaints digitally. The system analyzes the complaint using NLP techniques like classification and sentiment analysis, then automatically routes it to the correct department for faster resolution.

It improves transparency, tracking, and efficiency in university grievance handling.

Technology Stack

Frontend

React.js

Axios

Backend

Python

Flask

AI/NLP

Complaint classification

Sentiment analysis

Storage

Simple database / in-memory storage.

Architecture
backend
 ├─ app.py
 ├─ classifier.py
 ├─ sentiment.py
 └─ database.py

frontend
 ├─ api.js
 ├─ StudentDashboard.jsx
 └─ AuthorityDashboard.jsx
Workflow

Student submits a complaint.

Backend receives the complaint.

NLP performs classification and sentiment analysis.

Complaint is routed to the correct department.

Authority views complaint in dashboard.

Authority updates status until resolution.

User Roles

Student

Submit complaints

Track status

Authority/Admin

View complaints

Update resolution status
