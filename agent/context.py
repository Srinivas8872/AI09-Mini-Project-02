from dataclasses import dataclass

@dataclass(frozen=True)
class UserContext:
    user_id: int
    role: str

# Trusted application identity for the demo
CURRENT_USER = UserContext(
    user_id=11,
    role="employee"
)

SUPPORT_USER = UserContext(
    user_id=9,
    role="support_staff"
)
