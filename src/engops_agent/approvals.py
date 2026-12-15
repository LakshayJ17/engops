# Manage approval lifecycle and execution

import json

from engops_agent.database import get_connection
from engops_agent.auth import get_current_user
from langchain.tools import tool, ToolRuntime
from engops_agent.context import UserContext

# Creates and stores a new request with the default status Pending.
def create_approval_request(member_id: int, tool_name: str, tool_args: dict):
    conn = get_connection()

    cursor = conn.execute("""
INSERT INTO approval_requests (requested_by, tool_name, tool_args)
VALUES (?,?,?)
""", [member_id, tool_name, json.dumps(tool_args)])

    request_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return request_id


@tool
def get_approvals(runtime: ToolRuntime[UserContext], member_id : int | None = None, request_id: int | None = None, status : str | None = None):
    """Retrieve approval requests using optional filters.

The authenticated user's identity is automatically
available through runtime context.

For developers, omit member_id to retrieve their
own approval requests.

Administrators can omit member_id to retrieve all
requests or provide it to filter by a specific member.

Never ask developers for their own member ID.
"""
    caller_id = runtime.context.member_id
    print(f"[DEBUG] Runtime caller ID: {caller_id}")
    print(f"[DEBUG] Requested member ID: {member_id}")

    user = get_current_user(caller_id)

    if not user:
        return {"error" : 'Invalid member'}

    if user["access_role"] != "admin":
        if member_id is not None and member_id != caller_id:
            return {"error": "Access denied"}
        
        member_id = caller_id

    conn = get_connection()

    rows = conn.execute("""
SELECT * FROM approval_requests
WHERE requested_by = COALESCE(?, requested_by)
AND id = COALESCE(?,id)
AND status = COALESCE(?, status)
""",[member_id, request_id, status]).fetchall()

    conn.close()

    return {
        "count": len(rows),
        "requests": [dict(row) for row in rows]
    }

# Verifies admin access and changes a pending request to Approved or Rejected.
def review_approval(request_id: int, admin_id: int, decision: str):
    user = get_current_user(admin_id)

    if not user or user["access_role"] != "admin":
        return {"error" : 'Admin access required'}

    if decision not in ["Approved", "Rejected"]:
        return {"error" : "Invalid Decision"}

    conn = get_connection()

    cursor = conn.execute("""
UPDATE approval_requests
SET status = ?, reviewed_by = ?
WHERE id = ? AND status = 'Pending'
""",[decision, admin_id, request_id])

    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        return {"error": "Pending request not found"}

    return {"message": f"Request {decision.lower()}"}