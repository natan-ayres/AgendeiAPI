from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from api.core.config import settings

DATABASE_URL = settings.DATABASE_URL

# Provedores gerenciados (Render/Postgres) derrubam conexões ociosas. Sem checar
# antes de usar, o pool reaproveita uma conexão já morta e a query estoura com
# "SSL connection has been closed unexpectedly". `pool_pre_ping` faz um ping leve
# antes de entregar a conexão (reabrindo se estiver morta) e `pool_recycle`
# descarta conexões antigas. Ambos só fazem sentido com Postgres; no SQLite local
# o pool não mantém conexões de rede, então só aplicamos fora do SQLite.
_opcoes_engine: dict = {"echo": False}
if not DATABASE_URL.startswith("sqlite"):
    _opcoes_engine["pool_pre_ping"] = True
    _opcoes_engine["pool_recycle"] = 300

engine = create_engine(DATABASE_URL, **_opcoes_engine)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


def get_db() -> Generator[Session, None, None]:
    db_session = SessionLocal()
    try:
        yield db_session
    finally:
        db_session.close()
