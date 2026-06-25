from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from api.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from api.modules.base.usuarios.models import Usuario
from api.modules.base.usuarios.repository import UsuarioRepository
from api.modules.base.usuarios.schemas import (
    AtualizarSenhaRequest,
    AtualizarUsuarioRequest,
    RegistrarUsuarioRequest,
    TokenResponse,
)


class UsuarioService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = UsuarioRepository(db)

    # ── registro ──────────────────────────────────────────────────────────

    def registrar_usuario(self, payload: RegistrarUsuarioRequest) -> dict:
        return self._registrar(payload, admin_global=False)

    def registrar_admin(self, payload: RegistrarUsuarioRequest) -> dict:
        return self._registrar(payload, admin_global=True)

    def _registrar(
        self, payload: RegistrarUsuarioRequest, admin_global: bool
    ) -> dict:
        if self.repository.obter_por_email(payload.email) is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Já existe um usuário com este e-mail.",
            )

        usuario = Usuario(
            nome=payload.nome,
            email=payload.email,
            numero_telefone=payload.numero_telefone,
            senha_hash=hash_password(payload.senha),
            admin_global=admin_global,
        )

        try:
            self.repository.salvar(usuario)
        except IntegrityError:
            self.repository.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="E-mail ou telefone já cadastrado.",
            )

        return {"mensagem": "Usuário criado com sucesso.", "usuario": usuario}

    # ── autenticação ──────────────────────────────────────────────────────

    def autenticar(self, email: str, senha: str) -> Usuario:
        usuario = self.repository.obter_por_email(email)
        if usuario is None or not verify_password(senha, usuario.senha_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="E-mail ou senha inválidos.",
            )
        return usuario

    def gerar_token(self, usuario: Usuario) -> TokenResponse:
        token = create_access_token(subject=usuario.uid)
        return TokenResponse(access_token=token)

    # ── perfil ────────────────────────────────────────────────────────────

    def atualizar_usuario(
        self, payload: AtualizarUsuarioRequest, usuario_logado: Usuario
    ) -> Usuario:
        dados = payload.model_dump(exclude_unset=True)
        for campo, valor in dados.items():
            setattr(usuario_logado, campo, valor)

        try:
            return self.repository.atualizar(usuario_logado)
        except IntegrityError:
            self.repository.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="E-mail ou telefone já cadastrado.",
            )

    def atualizar_senha(
        self, payload: AtualizarSenhaRequest, usuario_logado: Usuario
    ) -> Usuario:
        usuario_logado.senha_hash = hash_password(payload.senha)
        return self.repository.atualizar(usuario_logado)

    def listar(self, usuario_logado: Usuario) -> list[Usuario]:
        """admin_global vê todos os usuários; demais veem apenas a si mesmos."""
        if usuario_logado.admin_global:
            return self.repository.listar()
        return [usuario_logado]
