from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from api.core.security import decode_access_token
from api.database.session import get_db
from api.modules.base.usuarios.models import Usuario
from api.modules.base.usuarios.repository import UsuarioRepository


bearer_scheme = HTTPBearer(
    scheme_name="BearerAuth",
    bearerFormat="JWT",
)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Usuario:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Credenciais inválidas.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(credentials.credentials)
    except ValueError:
        raise credentials_exception

    uid = payload.get("sub")
    if not uid:
        raise credentials_exception

    usuario = UsuarioRepository(db).obter_por_uid(uid)
    if usuario is None or not usuario.ativo:
        raise credentials_exception

    return usuario


def require_admin_global(
    current_user: Usuario = Depends(get_current_user),
) -> Usuario:
    """Gate de autorização: barra quem não é admin global. Cada gate é uma função
    `Depends` independente que recebe o resultado da anterior, então novos gates
    (ex.: require_plano, require_termos) podem ser empilhados na mesma cadeia."""
    if not current_user.admin_global:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não é admin global.",
        )
    return current_user
