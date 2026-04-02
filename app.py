from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta, timezone
import random
import os

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///cctms.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# ----------------------------
# Database Models
# ----------------------------
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50), default="other")
    carbon = db.Column(db.Float, default=0.0)  # kg of carbon saved
    suggestion = db.Column(db.String(300), default="Consider a greener alternative")
    completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

class ActivityLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(200))
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

# ----------------------------
# Helper Functions
# ----------------------------
def generate_suggestion(category):
    tips = {
        "travel": [
            "Try carpooling to reduce fuel consumption 🚗",
            "Use public transport whenever possible 🚌",
            "Walk or cycle for short distances 🚴",
            "Plan routes efficiently to avoid traffic 🗺️"
        ],
        "food": [
            "Switch to plant-based meals more often 🥦",
            "Try to minimize food waste at home ♻️",
            "Support local farmers and buy seasonal produce 🥕",
            "Carry a reusable water bottle and cloth bag 🎒"
        ],
        "office": [
            "Switch off all unused electronic devices 💡",
            "Embrace a paperless workflow 📄",
            "Optimize AC and heating settings 🌡️",
            "Use reusable coffee cups and utensils ☕"
        ],
        "other": [
            "Recycle and segregate your waste properly ♻️",
            "Be mindful of your daily water consumption 🌍",
            "Support eco-friendly and local products 🌱",
            "Participate in local tree planting drives 🌲"
        ]
    }
    return random.choice(tips.get(category, ["Think sustainable! 🌿"]))

def calculate_daily():
    """Carbon saved per day (last 7 days including today)"""
    data = {}
    today = datetime.now(timezone.utc).date()
    for i in range(7):
        day = today - timedelta(days=i)
        start_time = datetime.combine(day, datetime.min.time())
        end_time = datetime.combine(day, datetime.max.time())
        
        total = db.session.query(db.func.sum(Task.carbon)) \
            .filter(Task.completed == True) \
            .filter(Task.created_at >= start_time) \
            .filter(Task.created_at <= end_time) \
            .scalar() or 0
        data[day.strftime("%a")] = round(total, 2)
    return dict(reversed(data.items()))

def calculate_weekly():
    """Carbon saved per week (last 4 weeks)"""
    data = {}
    today = datetime.now(timezone.utc).date()
    for i in range(4):
        # Week starts from Monday (adjust as needed)
        start = today - timedelta(days=today.weekday() + (i * 7))
        end = start + timedelta(days=6)
        
        total = db.session.query(db.func.sum(Task.carbon)) \
            .filter(Task.completed == True) \
            .filter(Task.created_at >= datetime.combine(start, datetime.min.time())) \
            .filter(Task.created_at <= datetime.combine(end, datetime.max.time())) \
            .scalar() or 0
        data[f"Week-{i+1}"] = round(total, 2)
    return dict(reversed(data.items()))

def calculate_categories():
    """Carbon saved per category"""
    categories = ["travel", "food", "office", "other"]
    data = {}
    for c in categories:
        total = db.session.query(db.func.sum(Task.carbon)) \
            .filter(Task.completed == True) \
            .filter(Task.category == c).scalar() or 0
        data[c.capitalize()] = round(total, 2)
    return data

def calculate_streak():
    """Returns number of consecutive days (including today) with at least one completed task"""
    today = datetime.now(timezone.utc).date()
    streak = 0
    while True:
        day = today - timedelta(days=streak)
        daily_count = Task.query.filter(
            Task.completed == True,
            db.func.date(Task.created_at) == day
        ).count()
        
        if daily_count > 0:
            streak += 1
        else:
            # If no tasks today, but were yesterday, streak continues from yesterday
            if streak == 0:
                yesterday = today - timedelta(days=1)
                yesterday_count = Task.query.filter(
                    Task.completed == True,
                    db.func.date(Task.created_at) == yesterday
                ).count()
                if yesterday_count == 0: return 0
                today = yesterday
                continue # Retry from yesterday
            break
    return streak

def calculate_leaderboard():
    """Leaderboard based on carbon saved (simulated data for internship project)"""
    total_completed_carbon = db.session.query(db.func.sum(Task.carbon)).filter(Task.completed == True).scalar() or 0
    
    # Simulate other users for the leaderboard
    leaderboard = [
        ("User1 (You)", round(total_completed_carbon, 2)),
        ("EcoWarrior", round(max(15.5, total_completed_carbon * 0.8), 2)),
        ("GreenThumb", round(max(12.0, total_completed_carbon * 0.6), 2)),
        ("PlanetProtector", round(max(8.5, total_completed_carbon * 0.45), 2))
    ]
    leaderboard.sort(key=lambda x: x[1], reverse=True)
    return leaderboard

def calculate_carbon_points(total_carbon):
    """5 carbon points per kg saved"""
    return int(total_carbon * 5)

# ----------------------------
# Routes
# ----------------------------
@app.route("/")
def home():
    return redirect(url_for("overview"))

@app.route("/dashboard")
@app.route("/overview")
def overview():
    streak_days = calculate_streak()
    total_carbon = db.session.query(db.func.sum(Task.carbon)).filter(Task.completed == True).scalar() or 0
    carbon_points = calculate_carbon_points(total_carbon)
    
    milestones = [10, 25, 50, 100, 250, 500]
    achieved_milestones = [m for m in milestones if total_carbon >= m]
    
    leaderboard = calculate_leaderboard()
    daily = calculate_daily()
    weekly = calculate_weekly()
    categories = calculate_categories()
    
    target_carbon = 100
    target_points = target_carbon * 5
    
    return render_template("dashboard.html",
                           streak_days=streak_days,
                           total_carbon=round(total_carbon, 2),
                           carbon_points=carbon_points,
                           milestones=achieved_milestones,
                           leaderboard=leaderboard,
                           daily=daily,
                           weekly=weekly,
                           categories=categories,
                           target_carbon=target_carbon,
                           target_points=target_points)

@app.route("/tasks")
def tasks_dashboard():
    tasks = Task.query.order_by(Task.created_at.desc()).all()
    total_saved = db.session.query(db.func.sum(Task.carbon)).filter(Task.completed == True).scalar() or 0
    carbon_points = calculate_carbon_points(total_saved)
    return render_template("tasks.html", tasks=tasks, total=round(total_saved, 2), carbon_points=carbon_points)

@app.route("/add", methods=["POST"])
def add_task():
    name = request.form.get("name")
    category = request.form.get("category", "other")
    carbon = request.form.get("carbon")
    try:
        carbon_value = float(carbon) if carbon else round(random.uniform(1,5),2)
    except:
        carbon_value = 0.0
    suggestion = generate_suggestion(category)
    task = Task(name=name, category=category, carbon=carbon_value, suggestion=suggestion)
    db.session.add(task)
    db.session.add(ActivityLog(action=f"Added task '{name}' ({carbon_value}kg)"))
    db.session.commit()
    return redirect(url_for("tasks_dashboard"))

@app.route("/delete/<int:task_id>")
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.add(ActivityLog(action=f"Deleted task '{task.name}'"))
    db.session.commit()
    return redirect(url_for("tasks_dashboard"))

@app.route("/done/<int:task_id>")
def mark_done(task_id):
    task = Task.query.get_or_404(task_id)
    task.completed = True
    db.session.add(ActivityLog(action=f"Completed task '{task.name}'"))
    db.session.commit()
    return redirect(url_for("tasks_dashboard"))

@app.route("/clear")
def clear_tasks():
    Task.query.delete()
    db.session.add(ActivityLog(action="Cleared all tasks"))
    db.session.commit()
    return redirect(url_for("tasks_dashboard"))

@app.route("/logs")
def logs():
    logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).all()
    return render_template("logs.html", logs=logs)

# ----------------------------
# Initialize DB
# ----------------------------
@app.cli.command("init-db")
def init_db():
    if os.path.exists("cctms.db"):
        os.remove("cctms.db")
    db.create_all()
    print("Fresh database initialized.")

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
