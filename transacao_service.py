from datetime import datetime
from decimal import Decimal
from typing import List
from domain_models import Transacao, TipoTransacao, StatusConta
from repository import DatabaseRepository


class TransacaoService:
    def __init__(self, repository: DatabaseRepository):
        self.repository = repository

    async def realizar_transferencia(
        self,
        numero_conta_origem: str,
        numero_conta_destino: str,
        valor: Decimal,
        descricao: str
    ) -> Transacao:
        # Busca as contas
        conta_origem = await self.repository.buscar_conta_por_numero(numero_conta_origem)
        conta_destino = await self.repository.buscar_conta_por_numero(numero_conta_destino)

        if not conta_origem:
            raise ValueError(f"Conta de origem {numero_conta_origem} não encontrada")
        if not conta_destino:
            raise ValueError(f"Conta de destino {numero_conta_destino} não encontrada")

        # Validações
        if conta_origem.status != StatusConta.ATIVA:
            raise ValueError("Conta de origem não está ativa")
        if conta_destino.status != StatusConta.ATIVA:
            raise ValueError("Conta de destino não está ativa")

        if conta_origem.saldo < valor:
            raise ValueError("Saldo insuficiente para realizar a transferência")

        # Realiza a transferência
        novo_saldo_origem = conta_origem.saldo - valor
        novo_saldo_destino = conta_destino.saldo + valor

        await self.repository.atualizar_saldo(conta_origem.id, novo_saldo_origem)
        await self.repository.atualizar_saldo(conta_destino.id, novo_saldo_destino)

        # Registra a transação
        transacao = Transacao(
            id=None,
            conta_origem_id=conta_origem.id,
            conta_destino_id=conta_destino.id,
            valor=valor,
            tipo=TipoTransacao.TRANSFERENCIA,
            descricao=descricao,
            data_transacao=datetime.now()
        )

        return await self.repository.criar_transacao(transacao)

    async def realizar_deposito(
        self,
        numero_conta: str,
        valor: Decimal,
        descricao: str
    ) -> Transacao:
        conta = await self.repository.buscar_conta_por_numero(numero_conta)

        if not conta:
            raise ValueError(f"Conta {numero_conta} não encontrada")

        if conta.status != StatusConta.ATIVA:
            raise ValueError("Conta não está ativa")

        # Realiza o depósito
        novo_saldo = conta.saldo + valor
        await self.repository.atualizar_saldo(conta.id, novo_saldo)

        # Registra a transação
        transacao = Transacao(
            id=None,
            conta_origem_id=None,
            conta_destino_id=conta.id,
            valor=valor,
            tipo=TipoTransacao.DEPOSITO,
            descricao=descricao,
            data_transacao=datetime.now()
        )

        return await self.repository.criar_transacao(transacao)

    async def realizar_saque(
        self,
        numero_conta: str,
        valor: Decimal,
        descricao: str
    ) -> Transacao:
        conta = await self.repository.buscar_conta_por_numero(numero_conta)

        if not conta:
            raise ValueError(f"Conta {numero_conta} não encontrada")

        if conta.status != StatusConta.ATIVA:
            raise ValueError("Conta não está ativa")

        if conta.saldo < valor:
            raise ValueError("Saldo insuficiente para realizar o saque")

        # Realiza o saque
        novo_saldo = conta.saldo - valor
        await self.repository.atualizar_saldo(conta.id, novo_saldo)

        # Registra a transação
        transacao = Transacao(
            id=None,
            conta_origem_id=conta.id,
            conta_destino_id=None,
            valor=valor,
            tipo=TipoTransacao.SAQUE,
            descricao=descricao,
            data_transacao=datetime.now()
        )

        return await self.repository.criar_transacao(transacao)

    async def listar_transacoes(self, numero_conta: str) -> List[Transacao]:
        conta = await self.repository.buscar_conta_por_numero(numero_conta)

        if not conta:
            raise ValueError(f"Conta {numero_conta} não encontrada")

        return await self.repository.listar_transacoes_conta(conta.id)
