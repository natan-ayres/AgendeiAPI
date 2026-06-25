import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from api.database.base import Base


class Usuario(Base):
    __tablename__ = "usuarios"

    uid: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
        index=True,
    )
    nome: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(
        String, unique=True, nullable=False, index=True
    )
    numero_telefone: Mapped[str | None] = mapped_column(
        String, unique=True, nullable=True
    )
    senha_hash: Mapped[str] = mapped_column(String, nullable=False)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    admin_global: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    criado_em: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
