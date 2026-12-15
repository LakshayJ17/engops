# Enforce authorization and route operations

from langchain.agents.middleware import wrap_tool_call
from langchain_core.messages import ToolMessage

from engops_agent.auth import get_current_user
from engops_agent.permissions import check_permission
from engops_agent.approvals import create_approval_request
from engops_agent.validation import validate_ticket_update


@wrap_tool_call
def authorization_middleware(request, handler):

    member_id = request.runtime.context.member_id

    print(f"[DEBUG] Middleware member ID: {member_id}")
    print(f"[DEBUG] Tool call: {request.tool_call}")

    user = get_current_user(member_id)

    tool_name = request.tool_call["name"]
    tool_args = request.tool_call["args"]

    permission = check_permission(user, tool_name, tool_args) if user else "denied"

    # Execute directly if allowed
    if permission == "allowed":
        return handler(request)

    # Handle operations requiring admin approval
    if permission == "approval_required":

        # Validate update fields before creating an approval request
        if tool_name == "update_ticket":

            values = ["title", "description", "department", "status", "priority"]

            title, description, department, status, priority = [
                tool_args.get(value) for value in values
            ]

            try:
                validate_ticket_update(
                    title=title,
                    description=description,
                    department=department,
                    status=status,
                    priority=priority
                )

            except ValueError as e:
                return ToolMessage(
                    content=str(e),
                    tool_call_id=request.tool_call["id"]
                )

        # Create approval request for a valid operation
        request_id = create_approval_request(
            member_id, tool_name, tool_args
        )

        return ToolMessage(
            content=f"Approval request {request_id} created. Awaiting admin approval.",
            tool_call_id=request.tool_call["id"]
        )

    # Reject unauthorized operations
    return ToolMessage(
        content=permission,
        tool_call_id=request.tool_call["id"]
    )