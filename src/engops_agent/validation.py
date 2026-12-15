# Reusable input validation
from typing import Literal, get_args

Priority = Literal["Low", "Medium", "High", "Critical"]
TicketStatus = Literal["Open", "In Progress", "Resolved"]
ApprovalStatus = Literal["Pending", "Approved", "Rejected"]
ApprovalDecision = Literal["Approved", "Rejected"]

def validate_ticket_update(
    title: str | None = None,
    department: str | None = None,
    description: str | None = None,
    priority: str | None = None,
    status: str | None = None
    ):

    values = [title, department, description, priority, status]
    if not any(value is not None for value in values):
        raise ValueError("No fields provided to update")


    valid_priorities = ["Low", "Medium", "High", "Critical"]
    if priority is not None and priority not in valid_priorities:
        raise ValueError("Invalid priority")

    valid_status = ["Open", "In Progress", "Resolved"]

    if status is not None and status not in valid_status:
        raise ValueError("Invalid status")