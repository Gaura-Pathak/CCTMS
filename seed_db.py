from app import app, db, Task, ActivityLog
from datetime import datetime, timedelta, timezone
import random

def seed_db():
    with app.app_context():
        # Clear existing data if needed
        db.drop_all()
        db.create_all()

        sample_tasks = [
            ("Commuted via Bicycle", 8.4, "travel", "Fantastic! Cycling is the most efficient travel mode.", True),
            ("Public Transport Ride", 3.2, "travel", "Good job avoiding car travel today.", True),
            ("Planned Weekly Groceries", 1.5, "food", "Buying in bulk reduces packaging waste.", True),
            ("Switched to LED bulbs", 2.1, "office", "LEDs use up to 75% less energy.", True),
            ("Digital instead of Paper", 0.5, "office", "Always opt for digital documentation.", True),
            ("Used Reusable Water Bottle", 1.2, "other", "Avoid single-use plastics whenever possible.", True),
            ("Plant-based Meal", 4.5, "food", "A beef-free meal can save over 4kg of CO2.", True),
            ("Upcoming: Carpooling", 5.0, "travel", "Carpooling splits the carbon cost per person.", False),
            ("Upcoming: Meatless Monday", 3.5, "food", "Start your week with zero-meat meals.", False)
        ]

        # Seed data across various dates for charts
        today = datetime.now(timezone.utc)
        for name, carbon, category, suggestion, completed in sample_tasks:
            # Randomly spread across last 10 days
            created_at = today - timedelta(days=random.randint(0, 10))
            task = Task(
                name=name,
                carbon=carbon,
                category=category,
                suggestion=suggestion,
                completed=completed,
                created_at=created_at
            )
            db.session.add(task)
            db.session.add(ActivityLog(
                action=f"{'Completed' if completed else 'Added'} task: {name}",
                timestamp=created_at
            ))

        db.session.commit()
        print("Database refreshed and seeded successfully.")

if __name__ == "__main__":
    seed_db()
