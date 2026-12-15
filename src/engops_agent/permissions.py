# Define authorization rules

from engops_agent.database import get_connection

# Tools available to all authenticated users
GENERAL_TOOLS = {
    "get_team_members",
    "get_team_workload",
    "get_tickets",
    "get_ticket_details",
    "create_ticket"
}

# Tools requiring additional permission checks
CONTEXT_TOOLS = {
    "assign_ticket",
    "update_ticket",
    "get_approvals"
}

# Tools restricted to admins
ADMIN_TOOLS = {
    "review_approval"
}

# Allowlist of all recognized tools
KNOWN_TOOLS = GENERAL_TOOLS | CONTEXT_TOOLS | ADMIN_TOOLS


def check_permission(user: dict, tool_name: str, tool_args: dict):

    # Reject unknown tools, even for admins
    if tool_name not in KNOWN_TOOLS:
        return "denied"

    # Admins can access all known tools
    if user["access_role"] == "admin":
        return "allowed"

    # Reject unrecognized roles
    if user["access_role"] != "developer":
        return "denied"

    if tool_name in GENERAL_TOOLS:
        return "allowed"

    if tool_name in ADMIN_TOOLS:
        return "denied"

    if tool_name in ["assign_ticket", "update_ticket"]:
        ticket_id = tool_args.get("ticket_id")

        conn = get_connection()

        row = conn.execute(
        "SELECT assigned_to, department FROM tickets WHERE id = ?",
        [ticket_id]
    ).fetchone()

        conn.close()

        if row is None:
            return "denied"

        
    # Context-dependent permission checks
    if tool_name == "assign_ticket":

        member_id = tool_args.get("member_id")

        # Retrieve current ticket ownership and department
        conn = get_connection()
        
        member = conn.execute("SELECT 1 FROM team_members WHERE id = ?",[member_id]).fetchone()

        conn.close()

        # Reject nonexistent member
        if member is None:
            return "denied"

        # Developer claiming an unassigned ticket
        if row["assigned_to"] is None and member_id == user["id"]:

            # Same department: allow directly
            if row["department"] == user["department"]:
                return "allowed"

            # Different department: require approval
            return "approval_required"

        #  Dev owns ticket
        if row["assigned_to"] == user["id"]:
            if member_id == user["id"]:
                return "allowed"
            
            # Transferring to someone else
            return "approval_required"




    if tool_name == "update_ticket":
        # user is not owner of ticket reuqested to updated
        if row["assigned_to"] != user["id"]:
            return "denied"

        #  No field is asked to be updated -> deny
        fields = ["title", "description", "priority", "department", "status"]

        if not any(tool_args.get(field) is not None for field in fields):
            return "denied"

        # priority or dept change is to be approved by admin
        if (
            tool_args.get("priority") is not None
            or tool_args.get("department") is not None
        ):
            return "approval_required"

        return "allowed"

    return "denied"
