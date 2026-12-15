from engops_agent.database import get_connection
from argon2 import PasswordHasher

ph = PasswordHasher()


def seed_db():
    conn = get_connection()

    team_members = [
        (1, "Rahul", "rahul1", ph.hash("rahul123"),
         "Senior Developer", "Backend", "developer"),

        (2, "Aman", "aman2", ph.hash("aman123"),
         "Software Developer", "Backend", "developer"),

        (3, "Priya", "priya3", ph.hash("priya123"),
         "AI Engineer", "AI", "developer"),

        (4, "Neha", "neha4", ph.hash("neha123"),
         "Software Developer", "Frontend", "developer"),

        (5, "Arjun", "arjun5", ph.hash("arjun123"),
         "DevOps Engineer", "Infrastructure", "developer"),

        (6, "Lakshay", "lakshay6", ph.hash("lakshay123"),
         "Engineering Manager", "Backend", "admin")
    ]

    conn.executemany("""
        INSERT OR IGNORE INTO team_members
        (id, name, username, password_hash, role, department, access_role)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, team_members)

    tickets = [
        (1, "Fix login failure", "Users cannot log in",
         "High", "Open", "Backend", 1),

        (2, "Optimize API response", "Reduce API latency",
         "Medium", "In Progress", "Backend", 1),

        (3, "Fix payment validation", "Invalid payment accepted",
         "Critical", "Open", "Backend", None),

        (4, "Improve model evaluation", "Add evaluation cases",
         "High", "In Progress", "AI", 3),

        (5, "Fix dashboard layout", "Layout breaks on mobile",
         "Low", "Open", "Frontend", 4),

        (6, "Fix session expiry", "Sessions expire too early",
         "High", "Open", "Backend", None)
    ]

    conn.executemany("""
        INSERT OR IGNORE INTO tickets
        (id, title, description, priority, status, department, assigned_to)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, tickets)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    seed_db()
    print("Database seeded successfully")