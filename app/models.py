import enum
from datetime import datetime
from uuid import uuid4

from sqlalchemy import UUID
from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import Enum
from sqlalchemy import Float
from sqlalchemy import ForeignKey
from sqlalchemy import Index
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import relationship

from app.database import Base


class TenderStatus(str, enum.Enum):
    """Статусы тендера"""

    DRAFT = "Черновик"
    ACTIVE = "Активен"
    WON = "Выигран"
    LOST = "Проигран"


class Tender(Base):
    """Модель тендера (закупки/конкурса)"""

    __tablename__ = "tenders"
    __table_args__ = (
        Index("idx_tenders_status", "status"),  # индекс для частых фильтраций
        Index("idx_tenders_created_at", "created_at"),  # индекс для сортировки
        {"comment": "Таблица с информацией о тендерах"},
    )

    id = Column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        doc="Уникальный идентификатор тендера",
        comment="UUID тендера, генерируется автоматически",
    )

    title = Column(
        String(255),
        nullable=False,
        doc="Название тендера",
        comment="Краткое название закупки/конкурса",
    )

    description = Column(
        Text,
        nullable=True,
        doc="Полное описание тендера",
        comment="Детальное описание условий и требований",
    )

    status = Column(
        Enum(TenderStatus),
        nullable=False,
        default=TenderStatus.DRAFT,
        doc="Текущий статус тендера",
        comment="Статус: Черновик, Активен, Выигран, Проигран",
    )

    created_by = Column(
        String(100),
        nullable=False,
        doc="Кто создал тендер",
        comment="Имя или ID пользователя, создавшего тендер",
    )

    budget = Column(
        Float, nullable=True, doc="Бюджет тендера", comment="Планируемая сумма закупки"
    )

    deadline = Column(
        DateTime,
        nullable=True,
        doc="Дедлайн подачи заявок",
        comment="Дата и время окончания приема заявок",
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        doc="Дата и время создания",
        comment="Когда был создан тендер",
    )

    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        doc="Дата и время последнего обновления",
        comment="Когда был последний раз обновлен тендер",
    )

    # Отношения
    history = relationship(
        "StatusHistory",
        back_populates="tender",
        cascade="all, delete-orphan",
        doc="История изменений статусов",
        lazy="selectin",  # оптимизированная загрузка
    )

    def __repr__(self):
        return f"<Tender(id={self.id}, title='{self.title}', status='{self.status}')>"


class StatusHistory(Base):
    """Модель истории изменения статусов тендера"""

    __tablename__ = "status_history"
    __table_args__ = (
        Index("idx_history_tender_id", "tender_id"),
        Index("idx_history_changed_at", "changed_at"),
        Index("idx_history_tender_status", "tender_id", "new_status"),
        {"comment": "Лог всех изменений статусов тендеров"},
    )

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
        doc="Уникальный идентификатор записи",
        comment="Автоинкрементный ID записи истории",
    )

    tender_id = Column(
        PG_UUID(as_uuid=True),
        ForeignKey("tenders.id", ondelete="CASCADE"),
        nullable=False,
        doc="ID тендера",
        comment="Ссылка на тендер, к которому относится изменение",
    )

    old_status = Column(
        Enum(TenderStatus),
        nullable=True,
        doc="Предыдущий статус",
        comment="Статус до изменения (может быть None при создании)",
    )

    new_status = Column(
        Enum(TenderStatus),
        nullable=False,
        doc="Новый статус",
        comment="Статус после изменения",
    )

    changed_by = Column(
        String(100),
        nullable=False,
        doc="Кто изменил статус",
        comment="Имя или ID пользователя, внесшего изменение",
    )

    reason = Column(
        Text,
        nullable=True,
        doc="Причина изменения статуса",
        comment="Пояснение причины изменения статуса",
    )

    changed_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        doc="Дата и время изменения",
        comment="Когда было произведено изменение",
    )

    # Дополнительные поля для аналитики
    ip_address = Column(
        String(45),
        nullable=True,
        doc="IP-адрес пользователя",
        comment="IP-адрес, с которого было произведено изменение (опционально)",
    )

    user_agent = Column(
        String(255),
        nullable=True,
        doc="User-Agent пользователя",
        comment="Информация о браузере/клиенте (опционально)",
    )

    # Отношения
    tender = relationship(
        "Tender", back_populates="history", doc="Связанный тендер", lazy="selectin"
    )

    def __repr__(self):
        return f"<StatusHistory(id={self.id}, tender={self.tender_id}, {self.old_status}->{self.new_status})>"


class TenderFile(Base):
    """Модель для прикрепленных файлов"""

    __tablename__ = "tender_files"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    tender_id = Column(UUID(as_uuid=True), ForeignKey("tenders.id", ondelete="CASCADE"))
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)  # в байтах
    mime_type = Column(String(100))
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    uploaded_by = Column(String(100))

    tender = relationship("Tender", backref="files")


class TenderComment(Base):
    """Модель для комментариев к тендеру"""

    __tablename__ = "tender_comments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    tender_id = Column(UUID(as_uuid=True), ForeignKey("tenders.id", ondelete="CASCADE"))
    author = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    tender = relationship("Tender", backref="comments")
