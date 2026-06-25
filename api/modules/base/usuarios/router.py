from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.core.deps import get_current_user
from api.database.session import get_db
from api.modules.base.usuarios.models import Usuario
from api.modules.base.usuarios.schemas import (
    AtualizarSenhaRequest,
    AtualizarUsuarioRequest,
    UsuarioPublico,
)
from api.modules.base.usuarios.service import UsuarioService

usuario_router = APIRouter(prefix="/usuario", tags=["Usuário"])


@usuario_router.get(
    "/eu",
    response_model=UsuarioPublico,
    summary="Dados do usuário logado",
    description="Retorna as informações do próprio usuário autenticado.",
)
async def obter_self(
    usuario_logado: Usuario = Depends(get_current_user),
) -> Usuario:
    return usuario_logado


@usuario_router.get(
    "/listar",
    response_model=list[UsuarioPublico],
    summary="Listar usuários",
    description=(
        "Lista usuários. admin_global vê todos os usuários ativos; demais "
        "usuários veem apenas o próprio cadastro."
    ),
)
async def listar(
    db: Session = Depends(get_db),
    usuario_logado: Usuario = Depends(get_current_user),
) -> list[Usuario]:
    return UsuarioService(db).listar(usuario_logado)


@usuario_router.patch(
    "/atualizar",
    response_model=UsuarioPublico,
    summary="Atualizar perfil",
    description="Atualiza os dados do próprio usuário autenticado.",
)
async def atualizar(
    payload: AtualizarUsuarioRequest,
    db: Session = Depends(get_db),
    usuario_logado: Usuario = Depends(get_current_user),
) -> Usuario:
    return UsuarioService(db).atualizar_usuario(payload, usuario_logado)


@usuario_router.patch(
    "/atualizar-senha",
    response_model=UsuarioPublico,
    summary="Atualizar senha",
    description="Define uma nova senha para o próprio usuário autenticado.",
)
async def atualizar_senha(
    payload: AtualizarSenhaRequest,
    db: Session = Depends(get_db),
    usuario_logado: Usuario = Depends(get_current_user),
) -> Usuario:
    return UsuarioService(db).atualizar_senha(payload, usuario_logado)
