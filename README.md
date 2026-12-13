# Habit Tracker Web Application

A beginner-friendly full-stack habit tracker built with HTML, CSS, JavaScript, Python Flask and MySQL-compatible database support.

## Features
- User registration and login (passwords are hashed)
- Add, edit and delete habits
- Mark a habit complete or incomplete for today
- Dashboard showing today's completion count
- Seven-day progress summary
- User-specific habit records

## Requirements
- Python 3.10+
- VS Code (recommended)
- MySQL Server only if you choose the MySQL setup

## 1. Open the project
Extract the ZIP, open the `habit_tracker_project` folder in VS Code, then open Terminal.

## 2. Create and activate a virtual environment (Windows PowerShell)
```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```
If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## 3. Install packages
```powershell
python -m pip install -r requirements.txt
```

## 4. Configure environment
Copy `.env.example` to `.env`. The default `DB_TYPE=sqlite` works without installing MySQL, so you can run the project immediately.

## 5. Run
```powershell
python app.py
```
Open http://127.0.0.1:5000 in your browser and register an account.

## Optional: switch to MySQL
1. Start MySQL Server.
2. Create a database or let the app create `habit_tracker` for you.
3. In `.env`, set:
   - `DB_TYPE=mysql`
   - `DB_HOST=localhost`
   - `DB_USER=root`
   - `DB_PASSWORD=your actual MySQL password`
   - `DB_NAME=habit_tracker`
4. Restart the app. The tables are created automatically.

You can also run `schema.sql` in MySQL Workbench to create the database and tables manually.

## Project structure
```text
habit_tracker_project/
├── app.py
├── database.py
├── requirements.txt
├── .env.example
├── schema.sql
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   └── progress.html
└── static/
    └── style.css
```

## Important
This is an educational starter project. Before production deployment, add CSRF protection, rate limiting, secure cookie settings, email verification/password reset, and production server configuration. Never upload your real `.env` file or database password to GitHub.
