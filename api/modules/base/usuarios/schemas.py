from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr


class RegistrarUsuarioRequest(BaseModel):
    nome: str
    email: EmailStr
    senha: str
    numero_telefone: str | None = None


class AtualizarUsuarioRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nome: str | None = None
    email: EmailStr | None = None
    numero_telefone: str | None = None


class AtualizarSenhaRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    senha: str


class LoginRequest(BaseModel):
    email: EmailStr
    senha: str


class UsuarioPublico(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uid: str
    nome: str
    email: str
    numero_telefone: str | None
    ativo: bool
    admin_global: bool
    criado_em: datetime


class CriarUsuarioResponse(BaseModel):
    mensagem: str
    usuario: UsuarioPublico | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
