from sqlalchemy import select
from sqlalchemy.orm import Session

from api.modules.base.usuarios.models import Usuario


class UsuarioRepository:
    def __init__(self, db: Session):
        self.db = db

    def obter_por_uid(self, uid: str) -> Usuario | None:
        return self.db.scalar(select(Usuario).where(Usuario.uid == uid))

    def obter_por_email(self, email: str) -> Usuario | None:
        return self.db.scalar(
            select(Usuario).where(Usuario.email == email, Usuario.ativo == True)
        )

    def listar(self, incluir_inativos: bool = False) -> list[Usuario]:
        stmt = select(Usuario)
        if not incluir_inativos:
            stmt = stmt.where(Usuario.ativo == True)
        return list(self.db.scalars(stmt).all())

    def salvar(self, usuario: Usuario) -> Usuario:
        self.db.add(usuario)
        self.db.commit()
        self.db.refresh(usuario)
        return usuario

    def atualizar(self, usuario: Usuario) -> Usuario:
        self.db.commit()
        self.db.refresh(usuario)
        return usuario

    def rollback(self) -> None:
        self.db.rollback()
