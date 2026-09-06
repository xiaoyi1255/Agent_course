from typing import Never

from langgraph_sdk import Auth
from .mock_user import MOCK_USER

auth = Auth()


def _raise_invalid_token() -> Never:
    raise Auth.exceptions.HTTPException(status_code=401, detail="invalid token")


@auth.authenticate
async def authenticate(
    authorization: str | None,
) -> Auth.types.MinimalUserDict:
    """验证 Authorization: Bearer <token> 并返回当前用户。"""
    if not authorization:
        _raise_invalid_token()
    schema, sep, token = authorization.partition(" ")
    if not token:
        _raise_invalid_token()
    # 解析token，通常要访问后端web服务（用户中心）
    if token not in MOCK_USER:
        _raise_invalid_token()

    return MOCK_USER[token]


@auth.on
async def authorization(ctx: Auth.types.AuthContext, value: dict):
    permission = f"{ctx.resource}:{ctx.action}"
    if permission not in ctx.permissions:
        return False
    return True
