from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr, field_validator
from app.models import TipoTransacao


# ── Autenticação ────────────────────────────────────────────
class UsuarioRegistro(BaseModel):
    nome: str
    email: EmailStr
    senha: str

    model_config = {"json_schema_extra": {"example": {
        "nome": "João Silva",
        "email": "joao@email.com",
        "senha": "senha123"
    }}}


class UsuarioLogin(BaseModel):
    email: EmailStr
    senha: str

    model_config = {"json_schema_extra": {"example": {
        "email": "joao@email.com",
        "senha": "senha123"
    }}}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ── Contas ──────────────────────────────────────────────────
class ContaCriar(BaseModel):
    model_config = {"json_schema_extra": {"example": {}}}


class ContaResposta(BaseModel):
    id: int
    numero: str
    saldo: float
    criado_em: datetime
    usuario_id: int

    model_config = {"from_attributes": True}


# ── Transações ──────────────────────────────────────────────
class TransacaoCriar(BaseModel):
    tipo: TipoTransacao
    valor: float
    descricao: Optional[str] = None

    @field_validator("valor")
    @classmethod
    def valor_positivo(cls, v):
        if v <= 0:
            raise ValueError("O valor da transação deve ser positivo")
        return v

    model_config = {"json_schema_extra": {"example": {
        "tipo": "deposito",
        "valor": 500.00,
        "descricao": "Salário do mês"
    }}}


class TransacaoResposta(BaseModel):
    id: int
    tipo: TipoTransacao
    valor: float
    descricao: Optional[str]
    criado_em: datetime
    conta_id: int

    model_config = {"from_attributes": True}


class Extrato(BaseModel):
    conta: ContaResposta
    transacoes: List[TransacaoResposta]
    total_depositos: float
    total_saques: float