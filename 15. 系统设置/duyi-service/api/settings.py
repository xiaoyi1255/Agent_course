from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.exception import NotFoundException
from app.schema.setting import SettingGroupResponse, SettingGroupUpdate
from app.service.setting_service import SettingService

router = APIRouter(prefix="/api/settings", tags=["系统设置"])


@router.get("", response_model=list[SettingGroupResponse])
async def get_settings(db: Annotated[AsyncSession, Depends(get_db)]):
    return await SettingService(db).get_all()


@router.put("/{group_key}", response_model=SettingGroupResponse)
async def update_settings(
    group_key: str,
    data: SettingGroupUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await SettingService(db).update_by_group(group_key, data)
    if result is None:
        raise NotFoundException(message="设置分组不存在")
    return result
