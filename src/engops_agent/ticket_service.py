# Perform ticket database mutations
from engops_agent.validation import validate_ticket_update

def assign_ticket_service(conn, ticket_id: int, member_id: int):

    ticket = conn.execute(
        "SELECT 1 FROM tickets WHERE id = ?", [ticket_id]
    ).fetchone()

    if ticket is None:
        raise ValueError("Ticket does not exist")

    member = conn.execute(
        "SELECT 1 FROM team_members WHERE id = ?", [member_id]
    ).fetchone()

    if member is None:
        raise ValueError("Member does not exist")

    conn.execute("""
        UPDATE tickets
        SET assigned_to = ?
        WHERE id = ?
    """, [member_id, ticket_id])


def update_ticket_service(
    conn,
    ticket_id: int,
    title: str | None = None,
    department: str | None = None,
    description: str | None = None,
    priority: str | None = None,
    status: str | None = None
):

    # Ensure at least one field is provided
    # if all(value is None for value in [
    #     title, department, description, priority, status
    # ]):
    #     raise ValueError("No fields provided to update")

    validate_ticket_update(title=title, department=department, description=description, priority=priority, status=status)

    # Check whether ticket exists
    ticket = conn.execute(
        "SELECT 1 FROM tickets WHERE id = ?", [ticket_id]
    ).fetchone()

    if ticket is None:
        raise ValueError("Ticket does not exist")

    # Update only the provided fields
    conn.execute("""
        UPDATE tickets
        SET title = COALESCE(?, title),
            department = COALESCE(?, department),
            description = COALESCE(?, description),
            priority = COALESCE(?, priority),
            status = COALESCE(?, status)
        WHERE id = ?
    """, [title, department, description, priority, status, ticket_id])