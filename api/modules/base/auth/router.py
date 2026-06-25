from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from api.database.session import get_db
from api.modules.base.usuarios.schemas import (
    CriarUsuarioResponse,
    LoginRequest,
    RegistrarUsuarioRequest,
    TokenResponse,
)
from api.modules.base.usuarios.service import UsuarioService

auth_router = APIRouter(prefix="/auth", tags=["Auth"])


@auth_router.post(
    "/register",
    response_model=CriarUsuarioResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar usuário",
    description="Registra um novo usuário comum (sem privilégios de admin).",
)
async def register(
    payload: RegistrarUsuarioRequest,
    db: Session = Depends(get_db),
) -> CriarUsuarioResponse:
    return UsuarioService(db).registrar_usuario(payload)


@auth_router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login",
    description="Autentica um usuário e retorna um token de acesso (JWT).",
)
async def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    service = UsuarioService(db)
    usuario = service.autenticar(payload.email, payload.senha)
    return service.gerar_token(usuario)
