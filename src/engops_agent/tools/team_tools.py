# Retrieve team information

from langchain_core.tools import tool
from engops_agent.database import get_connection

# tools 

@tool
def get_team_members() -> list[dict]:
    """Retrieve all engineering team members with their roles and department"""

    conn = get_connection()
    rows = conn.execute("SELECT id, name, username, role, department, access_role FROM team_members").fetchall()
    conn.close()

    # return [dict(row) for row in rows]
    return {
    "count": len(rows),
    "members": [dict(row) for row in rows]
    }


# FROM → ON → LEFT JOIN → GROUP BY → SELECT
@tool
def get_team_workload() -> list[dict]:
    "Retrieve the number of active tickets assigned to each team member"

    conn = get_connection()

    rows = conn.execute("""
SELECT team_members.id, name, username, role, team_members.department, access_role, COUNT(tickets.id) AS active_tickets
FROM team_members
LEFT JOIN tickets
ON team_members.id = tickets.assigned_to
AND tickets.status != 'Resolved'
GROUP BY team_members.id
""").fetchall()

    conn.close()

    # return [dict(row) for row in rows]
    return {
    "count": len(rows),
    "members": [dict(row) for row in rows]
    }

# @tool
# def add_team_member(name : str, role : str, department: str) -> dict:
#     """Add a new member to the engineering team """

#     conn = get_connection()

#     cursor = conn.execute("""
# INSERT INTO team_members (name, role, department)
# VALUES (?,?,?)
# """,[name, role, department])

#     member_id = cursor.lastrowid

#     conn.commit()
#     conn.close()

#     return {
#         "message": "Team Member successfully added.",
#         "member_id": member_id
#     }
