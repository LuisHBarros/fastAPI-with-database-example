from pydantic import BaseModel, Field, validator
from datetime import datetime
from decimal import Decimal
from typing import Optional
from domain_models import TipoConta, StatusConta, TipoTransacao, StatusFatura


class ContaCreate(BaseModel):
    cpf_titular: str = Field(..., min_length=11, max_length=11)
    nome_titular: str = Field(..., min_length=3, max_length=200)
    tipo_conta: TipoConta
    saldo_inicial: Decimal = Field(default=Decimal("0.00"), ge=0)

    @validator('cpf_titular')
    def validar_cpf(cls, v):
        if not v.isdigit():
            raise ValueError('CPF deve conter apenas números')
        return v


class ContaResponse(BaseModel):
    id: int
    numero_conta: str
    cpf_titular: str
    nome_titular: str
    tipo_conta: TipoConta
    saldo: Decimal
    limite_credito: Decimal
    status: StatusConta
    data_criacao: datetime

    class Config:
        from_attributes = True


class TransferenciaRequest(BaseModel):
    conta_origem: str
    conta_destino: str
    valor: Decimal = Field(..., gt=0)
    descricao: Optional[str] = "Transferência"


class DepositoRequest(BaseModel):
    numero_conta: str
    valor: Decimal = Field(..., gt=0)
    descricao: Optional[str] = "Depósito"


class SaqueRequest(BaseModel):
    numero_conta: str
    valor: Decimal = Field(..., gt=0)
    descricao: Optional[str] = "Saque"


class TransacaoResponse(BaseModel):
    id: int
    conta_origem_id: Optional[int]
    conta_destino_id: Optional[int]
    valor: Decimal
    tipo: TipoTransacao
    descricao: str
    data_transacao: datetime

    class Config:
        from_attributes = True


class PagamentoFaturaRequest(BaseModel):
    conta_id: int
    fatura_id: int
    valor: Decimal = Field(..., gt=0)


class FaturaResponse(BaseModel):
    id: int
    conta_id: int
    valor_total: Decimal
    valor_pago: Decimal
    data_vencimento: datetime
    data_pagamento: Optional[datetime]
    status: StatusFatura
    data_criacao: datetime

    class Config:
        from_attributes = True


class AnaliseCredito(BaseModel):
    conta_id: int
    valor_solicitado: Decimal = Field(..., gt=0)
    renda_mensal: Decimal = Field(..., gt=0)
    tempo_cliente_meses: int = Field(..., ge=0)


class AnaliseCreditoResponse(BaseModel):
    aprovado: bool
    limite_aprovado: Decimal
    mensagem: str
