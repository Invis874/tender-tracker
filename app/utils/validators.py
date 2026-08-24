from typing import List, Optional
from app.models import TenderStatus

# Матрица допустимых переходов
STATUS_TRANSITIONS = {
    TenderStatus.DRAFT: [TenderStatus.ACTIVE, TenderStatus.LOST],
    TenderStatus.ACTIVE: [TenderStatus.WON, TenderStatus.LOST],
    TenderStatus.WON: [],  # Финальный статус - нельзя изменить
    TenderStatus.LOST: [],  # Финальный статус - нельзя изменить
}

# Дополнительные правила для каждого статуса
STATUS_RULES = {
    TenderStatus.DRAFT: {
        "description": "Черновик - можно редактировать все поля",
        "can_edit": True,
        "can_delete": True,
        "requires_approval": False
    },
    TenderStatus.ACTIVE: {
        "description": "Активен - можно только менять статус",
        "can_edit": False,
        "can_delete": False,
        "requires_approval": True
    },
    TenderStatus.WON: {
        "description": "Выигран - финальный статус, изменения запрещены",
        "can_edit": False,
        "can_delete": False,
        "requires_approval": False
    },
    TenderStatus.LOST: {
        "description": "Проигран - финальный статус, изменения запрещены",
        "can_edit": False,
        "can_delete": False,
        "requires_approval": False
    }
}

def validate_status_transition(
    old_status: TenderStatus, 
    new_status: TenderStatus
) -> bool:
    """
    Проверяет, допустим ли переход из одного статуса в другой
    
    Args:
        old_status: Текущий статус
        new_status: Новый статус
    
    Returns:
        bool: True если переход допустим
    """
    allowed = STATUS_TRANSITIONS.get(old_status, [])
    return new_status in allowed

def get_allowed_transitions(status: TenderStatus) -> List[TenderStatus]:
    """Возвращает список допустимых следующих статусов"""
    return STATUS_TRANSITIONS.get(status, [])

def get_status_rules(status: TenderStatus) -> dict:
    """Возвращает правила для конкретного статуса"""
    return STATUS_RULES.get(status, {})

def is_final_status(status: TenderStatus) -> bool:
    """Проверяет, является ли статус финальным"""
    return status in [TenderStatus.WON, TenderStatus.LOST]

def can_edit_tender(status: TenderStatus) -> bool:
    """Можно ли редактировать тендер в данном статусе"""
    rules = get_status_rules(status)
    return rules.get("can_edit", False)