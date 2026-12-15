# Expose ticket operations to the agent

from langchain_core.tools import tool
from engops_agent.database import get_connection
from engops_agent.ticket_service import (
    assign_ticket_service,
    update_ticket_service
)

@tool
def get_tickets() -> dict:
    "Retrieve all engineering tickets with their status, priority and assigned developer names."

    conn = get_connection()

    rows = conn.execute("""
        SELECT tickets.*, team_members.name AS assigned_name
        FROM tickets
        LEFT JOIN team_members
        ON tickets.assigned_to = team_members.id
    """).fetchall()

    conn.close()

    # return [dict(row) for row in rows]
    return {
    "count": len(rows),
    "tickets": [dict(row) for row in rows]
    }

@tool
def get_ticket_details(ticket_id: int) -> dict:
    "Retrieve details of a specific engineering ticket using its ID."

    conn = get_connection()

    row = conn.execute("""
    SELECT tickets.*, team_members.name AS assigned_name
    FROM tickets
    LEFT JOIN team_members
    ON tickets.assigned_to = team_members.id
    WHERE tickets.id = ?
""", (ticket_id,)).fetchone()
    
    conn.close()

    if row is None:
        return {"error" : "Ticket not found"}

    return dict(row)

@tool
def create_ticket(
    title : str,
    description : str,
    department : str,
    priority: str = "Medium"
) -> dict:
    "Create a new engineering ticket."

    if priority not in ["Low","Medium", "High", "Critical"]:
        return {"error" : "Invalid priority"}

    conn = get_connection()

    cursor = conn.execute("""
INSERT INTO tickets(title, description, department, priority)
VALUES (?,?,?,?)
""",[title, description, department, priority])

    ticket_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return {
        "message" : "Ticket created successfully",
        "ticket_id": ticket_id
    }

@tool
def assign_ticket(ticket_id: int, member_id: int ) -> dict:
    """Assign an enginnering ticket to a team member using their IDs"""

    conn = get_connection()

    try:
        assign_ticket_service(conn, ticket_id, member_id)
        conn.commit()

        return {"message": "Ticket assigned successfully"}
    except Exception as e:
        conn.rollback()
        return {"error" : str(e)}
    finally:
        conn.close()


@tool
def update_ticket(
    ticket_id: int,
    title : str | None = None,
    department : str | None = None,
    description : str | None = None,
    priority : str | None = None,
    status: str | None = None
) -> dict:
    """Update the provided fiels of an existing engineering ticket"""


    conn = get_connection()

    try:
        update_ticket_service(
            conn,
            ticket_id,
            title=title,
            department=department,
            description=description,
            priority=priority,
            status=status
        )

        conn.commit()

        return {"message" : "Ticket updated successfully"}

    except Exception as e:
        conn.rollback()
        return {"error" : str(e)}
    finally:
        conn.close()



