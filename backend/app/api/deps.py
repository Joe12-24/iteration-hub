from fastapi import Header


def get_current_username(authorization: str | None = Header(default=None)) -> str:
    if authorization and authorization.startswith("Bearer stub-token-"):
        return authorization.removeprefix("Bearer stub-token-")
    return "admin"
