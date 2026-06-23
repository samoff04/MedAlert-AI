# MedAlert AI

AI-powered medicine tracking and health assistant built using Flask and Gemini AI.

---

## Features

- User Authentication
- Medicine Tracker
- Add/Delete Medicines
- Mark Medicines as Taken
- AI Health Insights
- Gemini AI Health Assistant
- Modern Glassmorphism UI
- Responsive Dashboard

---

## Overview

![alt text](images/image.png)
![alt text](images/image-1.png)
![alt text](images/image-2.png)

---

## Tech Stack

Backend:
- Python
- Flask
- SQLAlchemy
- SQLite

AI:
- Google Gemini API

Frontend:
- HTML
- CSS
- Glassmorphism UI

---

## Project Structure

```text
MedAlert-AI/
│
├── app.py
├── requirements.txt
├── .gitignore
├── .env.example
├── README.md
│
├── templates/
│   ├── login.html
│   └── dashboard.html
│
├── images/
└── static/
    └── style.css
```

---

## Installation

Clone repository:

```bash
git clone https://github.com/samoff04/MedAlert-AI.git
```

Move into project:

```bash
cd MedAlert-AI
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create `.env`:

```text
GEMINI_API_KEY=your_api_key_here
```

Run:

```bash
python app.py
```

---

## Use Case

MedAlert AI helps users:

- Track medicines
- Improve medicine adherence
- Receive AI-powered health guidance
- Manage daily medication routines

---

## Future Improvements

- Medicine reminder notifications
- Email/SMS reminders
- Voice assistant
- Health history analytics
- Multi-user AI memory

---

## Author

Samarth Varshney