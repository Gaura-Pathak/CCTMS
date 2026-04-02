# 🌱 CCTMS - Carbon Care Tracking & Management System

CCTMS is a modern, high-performance web application designed to help individuals track their carbon footprint and adopt eco-friendly habits. Built with a focus on premium user experience and data-driven insights.

## ✨ Key Features

- **Personalized Dashboard**: Visual representation of your daily and weekly carbon savings using Chart.js.
- **Task Management**: Log activities across categories (Travel, Food, Office, Other) and get real-time eco-suggestions.
- **Gamification**: Earn carbon points (5 pts per kg saved) and climb the global leaderboard.
- **Milestone Tracking**: Unlock achievements as you reach environmental impact goals.
- **Activity History**: Detailed audit logs of all your eco-actions with timestamps.
- **Dynamic Themes**: Seamless transitions between premium Light and Dark modes.
- **Responsive Design**: Fully optimized for Desktop, Tablet, and Mobile viewing.

## 🛠️ Tech Stack

- **Backend**: Python 3, Flask, Flask-SQLAlchemy (SQLite)
- **Frontend**: HTML5, Vanilla CSS3 (Glassmorphism), JavaScript (ES6+)
- **Visuals**: Chart.js for data visualization, FontAwesome for iconography
- **Typography**: Inter (Google Fonts)

## 🚀 Getting Started

1. **Install Dependencies**:
   ```bash
   pip install flask flask-sqlalchemy
   ```

2. **Initialize Database**:
   ```bash
   flask init-db
   ```

3. **Run the Application**:
   ```bash
   python app.py
   ```
   Access the app at `http://127.0.0.1:5000`

## 📂 Project Structure

- `app.py`: Main Flask application, routes, and models.
- `templates/`: Jinja2 templates (Base, Dashboard, Tasks, Logs).
- `instance/`: SQLite database storage.
- `seed_db.py`: Utility script for populating the database with sample data.

---
*Created as a high-quality internship project showcasing full-stack development, UI/UX design, and data persistence.*
