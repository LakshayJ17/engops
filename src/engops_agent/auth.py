# Authenticate users and retrieve their identity

from engops_agent.database import get_connection
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError

ph = PasswordHasher()

def authenticate_user(username : str, password: str):
    conn = get_connection()

    row = conn.execute("""
SELECT * FROM team_members
where username = ?
""",[username]).fetchone()

    conn.close()

    if not row:
        return None

    try:
        ph.verify(row["password_hash"], password)
    except VerificationError:
        return None

    user = dict(row)
    user.pop("password_hash")
    
    return user


def get_current_user(member_id : int):
    conn = get_connection()

    row = conn.execute("SELECT id, name, username, role, department, access_role from team_members where id = ?", [member_id]).fetchone()

    conn.close()

    return dict(row) if row else None