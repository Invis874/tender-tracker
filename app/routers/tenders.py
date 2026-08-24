from typing import List
from typing import Optional
from uuid import UUID

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import Query
from fastapi import status
from sqlalchemy import and_
from sqlalchemy import func
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import StatusHistory
from app.models import Tender
from app.schemas import StatusHistoryResponse
from app.schemas import TenderCreate
from app.schemas import TenderResponse
from app.schemas import TenderStatus
from app.schemas import TenderUpdateStatus
from app.tasks import generate_tender_report
from app.tasks import log_status_change
from app.tasks import send_status_notification
from app.utils.logger import logger
from app.utils.validators import get_allowed_transitions
from app.utils.validators import validate_status_transition

router = APIRouter(prefix="/api/v1/tenders", tags=["tenders"])


@router.post(
    "/",
    response_model=TenderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать новый тендер",
    description="Создает новый тендер со статусом 'Черновик'",
)
async def create_tender(tender_data: TenderCreate, db: AsyncSession = Depends(get_db)):
    """Создание нового тендера"""
    try:
        # Создаем тендер
        new_tender = Tender(
            title=tender_data.title,
            description=tender_data.description,
            budget=tender_data.budget,
            deadline=tender_data.deadline,
            created_by=tender_data.created_by,
            status=TenderStatus.DRAFT,  # Всегда начинаем с черновика
        )

        db.add(new_tender)

        # Сразу создаем запись в истории (первый статус)
        history = StatusHistory(
            tender=new_tender,
            old_status=None,
            new_status=TenderStatus.DRAFT,
            changed_by=tender_data.created_by,
            reason="Создание тендера",
        )
        db.add(history)

        await db.commit()
        await db.refresh(new_tender)

        logger.info(
            f"Создан тендер {new_tender.id} пользователем {tender_data.created_by}"
        )
        return new_tender

    except Exception as e:
        await db.rollback()
        logger.error(f"Ошибка при создании тендера: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка при создании тендера",
        )


@router.get(
    "/",
    response_model=List[TenderResponse],
    summary="Получить список тендеров",
    description="Возвращает список всех тендеров с пагинацией и фильтрацией",
)
async def get_tenders(
    db: AsyncSession = Depends(get_db),
    status_filter: Optional[TenderStatus] = Query(
        None, description="Фильтр по статусу"
    ),
    search: Optional[str] = Query(None, description="Поиск по названию или описанию"),
    limit: int = Query(20, ge=1, le=100, description="Количество записей"),
    offset: int = Query(0, ge=0, description="Смещение для пагинации"),
    sort_by: str = Query("created_at", description="Поле для сортировки"),
    sort_order: str = Query(
        "desc", regex="^(asc|desc)$", description="Порядок сортировки"
    ),
):
    """Получение списка тендеров с фильтрацией"""

    # Базовый запрос
    query = select(Tender)
    count_query = select(func.count()).select_from(Tender)

    # Фильтрация
    filters = []
    if status_filter:
        filters.append(Tender.status == status_filter)

    if search:
        search_pattern = f"%{search}%"
        filters.append(
            (
                Tender.title.ilike(search_pattern)
                | Tender.description.ilike(search_pattern)
            )
        )

    if filters:
        query = query.where(and_(*filters))
        count_query = count_query.where(and_(*filters))

    # Сортировка
    sort_field = getattr(Tender, sort_by, Tender.created_at)
    if sort_order == "desc":
        query = query.order_by(sort_field.desc())
    else:
        query = query.order_by(sort_field.asc())

    # Пагинация
    query = query.offset(offset).limit(limit)

    # Выполнение
    result = await db.execute(query)
    tenders = result.scalars().all()

    # Получаем общее количество
    total_count = await db.scalar(count_query)

    # Добавляем в response headers
    # Можно вернуть через Custom Response или добавить заголовки
    logger.info(f"Запрошено {len(tenders)} тендеров (всего: {total_count})")

    return tenders


@router.get(
    "/{tender_id}",
    response_model=TenderResponse,
    summary="Получить тендер по ID",
    description="Возвращает полную информацию о тендере",
)
async def get_tender(tender_id: UUID, db: AsyncSession = Depends(get_db)):
    """Получение тендера по ID"""
    result = await db.execute(select(Tender).where(Tender.id == tender_id))
    tender = result.scalar_one_or_none()

    if not tender:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Тендер с ID {tender_id} не найден",
        )

    return tender


@router.put(
    "/{tender_id}/status",
    response_model=TenderResponse,
    summary="Обновить статус тендера",
    description="Изменяет статус тендера с валидацией переходов и логированием",
)
async def update_tender_status(
    tender_id: UUID,
    status_update: TenderUpdateStatus,
    db: AsyncSession = Depends(get_db),
):
    """Обновление статуса тендера"""

    # Получаем тендер
    result = await db.execute(select(Tender).where(Tender.id == tender_id))
    tender = result.scalar_one_or_none()

    if not tender:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Тендер с ID {tender_id} не найден",
        )

    old_status = tender.status

    # Проверяем возможность перехода
    if not validate_status_transition(old_status, status_update.new_status):
        allowed = get_allowed_transitions(old_status)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Недопустимый переход статуса из '{old_status.value}' в '{status_update.new_status.value}'. "
            f"Допустимые переходы: {[s.value for s in allowed]}",
        )

    try:
        # Обновляем статус
        tender.status = status_update.new_status

        # Создаем запись в истории
        history = StatusHistory(
            tender_id=tender.id,
            old_status=old_status,
            new_status=status_update.new_status,
            changed_by=status_update.changed_by,
            reason=status_update.reason
            or f"Изменение статуса на {status_update.new_status.value}",
        )
        db.add(history)

        await db.commit()
        await db.refresh(tender)

        logger.info(
            f"Обновлен статус тендера {tender_id}: "
            f"{old_status.value} -> {status_update.new_status.value} "
            f"пользователем {status_update.changed_by}"
        )

        # Отправляем уведомление в фоне
        send_status_notification.delay(
            str(tender_id),
            old_status.value,
            status_update.new_status.value,
            status_update.changed_by,
        )

        # Генерируем отчет в фоне
        generate_tender_report.delay(str(tender_id))

        # Логируем в отдельную систему
        log_status_change.delay(
            str(tender_id),
            old_status.value,
            status_update.new_status.value,
            status_update.changed_by,
        )

        return tender

    except Exception as e:
        await db.rollback()
        logger.error(f"Ошибка при обновлении статуса тендера {tender_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка при обновлении статуса",
        )


@router.get(
    "/{tender_id}/history",
    response_model=List[StatusHistoryResponse],
    summary="Получить историю статусов",
    description="Возвращает полную историю изменений статусов тендера",
)
async def get_tender_history(
    tender_id: UUID,
    db: AsyncSession = Depends(get_db),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    """Получение истории статусов тендера"""

    # Проверяем существование тендера
    result = await db.execute(select(Tender.id).where(Tender.id == tender_id))
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Тендер с ID {tender_id} не найден",
        )

    # Получаем историю
    result = await db.execute(
        select(StatusHistory)
        .where(StatusHistory.tender_id == tender_id)
        .order_by(StatusHistory.changed_at.desc())
        .offset(offset)
        .limit(limit)
    )
    history = result.scalars().all()

    return history


@router.delete(
    "/{tender_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить тендер",
    description="Удаляет тендер и всю связанную историю",
)
async def delete_tender(tender_id: UUID, db: AsyncSession = Depends(get_db)):
    """Удаление тендера"""

    result = await db.execute(select(Tender).where(Tender.id == tender_id))
    tender = result.scalar_one_or_none()

    if not tender:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Тендер с ID {tender_id} не найден",
        )

    try:
        # Историю удалит каскадно благодаря ondelete="CASCADE"
        await db.delete(tender)
        await db.commit()

        logger.info(f"Удален тендер {tender_id}")

    except Exception as e:
        await db.rollback()
        logger.error(f"Ошибка при удалении тендера {tender_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка при удалении тендера",
        )
