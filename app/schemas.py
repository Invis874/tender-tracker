from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from uuid import UUID
from typing import Optional
from enum import Enum

class TenderStatus(str, Enum):
    DRAFT = "Черновик"
    ACTIVE = "Активен"
    WON = "Выигран"
    LOST = "Проигран"

class TenderCreate(BaseModel):
    """Схема для создания тендера"""
    title: str = Field(
        ..., 
        min_length=1, 
        max_length=255,
        description="Название тендера",
        examples=["Закупка оборудования для офиса"]
    )
    description: Optional[str] = Field(
        None,
        max_length=5000,
        description="Описание тендера",
        examples=["Необходимо закупить 10 ноутбуков и 5 мониторов"]
    )
    budget: Optional[float] = Field(
        None,
        gt=0,
        description="Бюджет тендера",
        examples=[1500000.00]
    )
    deadline: Optional[datetime] = Field(
        None,
        description="Дедлайн подачи заявок",
        examples=["2026-12-31T23:59:59"]
    )
    created_by: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Кто создает тендер",
        examples=["Иванов Иван"]
    )
    
    @field_validator('title')
    @classmethod
    def validate_title(cls, v: str) -> str:
        if not v.strip():
            raise ValueError('Название не может быть пустым')
        return v.strip()

class TenderUpdateStatus(BaseModel):
    """Схема для обновления статуса"""
    new_status: TenderStatus = Field(
        ...,
        description="Новый статус тендера"
    )
    changed_by: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Кто меняет статус",
        examples=["Петров Петр"]
    )
    reason: Optional[str] = Field(
        None,
        max_length=1000,
        description="Причина изменения статуса",
        examples=["Победитель определен"]
    )
    
    @field_validator('reason')
    @classmethod
    def validate_reason(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.strip():
            return None
        return v

class TenderResponse(BaseModel):
    """Схема ответа с тендером"""
    id: UUID = Field(..., description="ID тендера")
    title: str = Field(..., description="Название")
    description: Optional[str] = Field(None, description="Описание")
    status: TenderStatus = Field(..., description="Статус")
    created_by: str = Field(..., description="Создатель")
    budget: Optional[float] = Field(None, description="Бюджет")
    deadline: Optional[datetime] = Field(None, description="Дедлайн")
    created_at: datetime = Field(..., description="Дата создания")
    updated_at: datetime = Field(..., description="Дата обновления")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "title": "Закупка оборудования",
                "status": "Активен",
                "created_by": "Иванов Иван",
                "budget": 1500000.00,
                "created_at": "2026-01-15T10:30:00"
            }
        }
    }

class StatusHistoryResponse(BaseModel):
    """Схема ответа с историей изменения статуса"""
    id: int = Field(..., description="ID записи")
    old_status: Optional[TenderStatus] = Field(None, description="Предыдущий статус")
    new_status: TenderStatus = Field(..., description="Новый статус")
    changed_by: str = Field(..., description="Кто изменил")
    reason: Optional[str] = Field(None, description="Причина")
    changed_at: datetime = Field(..., description="Дата изменения")