"""Agregador de models.

Todo `models.py` de domínio precisa ser importado em UM lugar para que o
SQLAlchemy registre as tabelas na MetaData antes de qualquer `create_all`/Alembic.
Este arquivo é só uma lista de imports, sem lógica. É importado uma vez em
`main.py` e em `seed.py`.

Ao criar um novo domínio, adicione o import do seu `models.py` aqui.
"""

from api.modules.base.usuarios.models import Usuario  # noqa: F401
