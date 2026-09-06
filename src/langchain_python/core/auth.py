from typing import Never

from langgraph_sdk import Auth

auth = Auth()


def _raise_invalid_token() -> Never:
    raise Auth.exceptions.HTTPException(status_code=401, detail="invalid token")


MOCK_USER: dict[str, Auth.types.MinimalUserDict] = {
    "user_1": {
        "identity": "user_id_001",  # 必填
        "display_name": "铁锤",  # 可选
        "permissions": ["thread:create", "assistant:create"],  # 可选
    },
    "user_2": {
        "identity": "user_id_002",  # 必填
        "display_name": "丧彪",  # 可选
        "permissions": ["thread:create", "assistant:create"],  # 可选
    },
}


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
