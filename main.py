from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from scalar_fastapi import get_scalar_api_reference

import api.database.models  # noqa: F401 — garante que todo Model é registrado
from api.core.deps import get_current_user
from api.database.base import Base
from api.database.session import engine
from api.modules.base.auth.router import auth_router
from api.modules.base.usuarios.router import usuario_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Em dev (SQLite) criamos as tabelas no startup. Em produção use Alembic e
    # remova/condicione este create_all.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Agendei API",
    docs_url=None,
    redoc_url=None,
    lifespan=lifespan,
)

# CORS: libera o front local (Next/React em http://localhost:3000) a consumir a API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Gate de autenticação reaproveitável: rotas que exigem apenas um usuário logado.
# Novos gates (ex.: require_plano, require_admin_global) podem ser empilhados aqui
# e aplicados por router conforme a necessidade de cada um.
_require_auth = [Depends(get_current_user)]

# auth é público (login/registro — pré-autenticação).
app.include_router(auth_router)
# usuario exige apenas autenticação.
app.include_router(usuario_router, dependencies=_require_auth)


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(title=app.title, version="1.0.0", routes=app.routes)
    schema["x-tagGroups"] = [
        {"name": "SISTEMA", "tags": ["Health"]},
        {"name": "BASE", "tags": ["Auth", "Usuário"]},
    ]
    app.openapi_schema = schema
    return app.openapi_schema


app.openapi = custom_openapi


@app.api_route("/health", methods=["GET", "HEAD"], tags=["Health"], summary="Health check")
async def health():
    return {"status": "ok"}


@app.get("/reference", include_in_schema=False)
async def scalar_reference():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title="Agendei API",
    )
