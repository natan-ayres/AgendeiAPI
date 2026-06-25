from pydantic import BaseModel


class MensagemResponse(BaseModel):
    """Resposta padronizada para operações sem corpo de retorno específico."""

    mensagem: str
