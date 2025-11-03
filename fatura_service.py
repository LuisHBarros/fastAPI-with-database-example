from datetime import datetime
from decimal import Decimal
from typing import List
from domain_models import Fatura, StatusFatura, TipoTransacao, Transacao
from repository import DatabaseRepository


class FaturaService:
    def __init__(self, repository: DatabaseRepository):
        self.repository = repository

    async def criar_fatura(
        self,
        conta_id: int,
        valor_total: Decimal,
        data_vencimento: datetime
    ) -> Fatura:
        conta = await self.repository.buscar_conta_por_id(conta_id)

        if not conta:
            raise ValueError(f"Conta {conta_id} não encontrada")

        fatura = Fatura(
            id=None,
            conta_id=conta_id,
            valor_total=valor_total,
            valor_pago=Decimal("0.00"),
            data_vencimento=data_vencimento,
            data_pagamento=None,
            status=StatusFatura.ABERTA,
            data_criacao=datetime.now()
        )

        return await self.repository.criar_fatura(fatura)

    async def pagar_fatura(
        self,
        conta_id: int,
        fatura_id: int,
        valor_pagamento: Decimal
    ) -> Fatura:
        # Busca a fatura
        fatura = await self.repository.buscar_fatura_por_id(fatura_id)

        if not fatura:
            raise ValueError(f"Fatura {fatura_id} não encontrada")

        if fatura.conta_id != conta_id:
            raise ValueError("Fatura não pertence à conta informada")

        if fatura.status == StatusFatura.PAGA:
            raise ValueError("Fatura já está paga")

        # Busca a conta
        conta = await self.repository.buscar_conta_por_id(conta_id)

        if not conta:
            raise ValueError(f"Conta {conta_id} não encontrada")

        # Verifica se há saldo suficiente
        if conta.saldo < valor_pagamento:
            raise ValueError("Saldo insuficiente para pagar a fatura")

        # Calcula o novo valor pago
        novo_valor_pago = fatura.valor_pago + valor_pagamento

        if novo_valor_pago > fatura.valor_total:
            raise ValueError("Valor do pagamento excede o valor total da fatura")

        # Atualiza o saldo da conta
        novo_saldo = conta.saldo - valor_pagamento
        await self.repository.atualizar_saldo(conta_id, novo_saldo)

        # Atualiza a fatura
        fatura.valor_pago = novo_valor_pago

        if fatura.valor_pago >= fatura.valor_total:
            fatura.status = StatusFatura.PAGA
            fatura.data_pagamento = datetime.now()

        await self.repository.atualizar_fatura(fatura)

        # Registra a transação
        transacao = Transacao(
            id=None,
            conta_origem_id=conta_id,
            conta_destino_id=None,
            valor=valor_pagamento,
            tipo=TipoTransacao.PAGAMENTO_FATURA,
            descricao=f"Pagamento de fatura #{fatura_id}",
            data_transacao=datetime.now()
        )

        await self.repository.criar_transacao(transacao)

        return fatura

    async def listar_faturas(self, conta_id: int) -> List[Fatura]:
        conta = await self.repository.buscar_conta_por_id(conta_id)

        if not conta:
            raise ValueError(f"Conta {conta_id} não encontrada")

        return await self.repository.listar_faturas_conta(conta_id)

    async def verificar_faturas_vencidas(self):
        # Este método pode ser chamado periodicamente para atualizar
        # o status das faturas vencidas
        # Implementação futura com scheduler
        pass
