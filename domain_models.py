from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Optional


class TipoConta(str, Enum):
    CORRENTE = "corrente"
    POUPANCA = "poupanca"


class StatusConta(str, Enum):
    ATIVA = "ativa"
    BLOQUEADA = "bloqueada"
    ENCERRADA = "encerrada"


class TipoTransacao(str, Enum):
    DEPOSITO = "deposito"
    SAQUE = "saque"
    TRANSFERENCIA = "transferencia"
    PAGAMENTO_FATURA = "pagamento_fatura"


class StatusFatura(str, Enum):
    ABERTA = "aberta"
    PAGA = "paga"
    VENCIDA = "vencida"


@dataclass
class Conta:
    id: Optional[int]
    numero_conta: str
    cpf_titular: str
    nome_titular: str
    tipo_conta: TipoConta
    saldo: Decimal
    limite_credito: Decimal
    status: StatusConta
    data_criacao: datetime

    def pode_realizar_transacao(self, valor: Decimal) -> bool:
        return self.status == StatusConta.ATIVA

    def saldo_disponivel(self) -> Decimal:
        return self.saldo + self.limite_credito


@dataclass
class Transacao:
    id: Optional[int]
    conta_origem_id: Optional[int]
    conta_destino_id: Optional[int]
    valor: Decimal
    tipo: TipoTransacao
    descricao: str
    data_transacao: datetime


@dataclass
class Fatura:
    id: Optional[int]
    conta_id: int
    valor_total: Decimal
    valor_pago: Decimal
    data_vencimento: datetime
    data_pagamento: Optional[datetime]
    status: StatusFatura
    data_criacao: datetime
