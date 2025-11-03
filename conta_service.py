from datetime import datetime
from decimal import Decimal
from typing import List
import secrets
from domain_models import Conta, TipoConta, StatusConta
from repository import DatabaseRepository


class ContaService:
    def __init__(self, repository: DatabaseRepository):
        self.repository = repository

    def _gerar_numero_conta(self) -> str:
        # Gera um número de conta único (formato: 00000-0)
        numero = secrets.randbelow(100000)
        digito = self._calcular_digito_verificador(numero)
        return f"{numero:05d}-{digito}"

    def _calcular_digito_verificador(self, numero: int) -> int:
        # Algoritmo simples de dígito verificador
        soma = sum(int(d) * (i + 1) for i, d in enumerate(str(numero)))
        return soma % 10

    async def criar_conta(
        self, 
        cpf: str, 
        nome: str, 
        tipo: TipoConta, 
        saldo_inicial: Decimal
    ) -> Conta:
        numero_conta = self._gerar_numero_conta()

        # Verifica se o número já existe (improvável, mas possível)
        while await self.repository.buscar_conta_por_numero(numero_conta):
            numero_conta = self._gerar_numero_conta()

        conta = Conta(
            id=None,
            numero_conta=numero_conta,
            cpf_titular=cpf,
            nome_titular=nome,
            tipo_conta=tipo,
            saldo=saldo_inicial,
            limite_credito=Decimal("0.00"),
            status=StatusConta.ATIVA,
            data_criacao=datetime.now()
        )

        return await self.repository.criar_conta(conta)

    async def buscar_conta(self, numero_conta: str) -> Conta:
        conta = await self.repository.buscar_conta_por_numero(numero_conta)
        if not conta:
            raise ValueError(f"Conta {numero_conta} não encontrada")
        return conta

    async def listar_todas_contas(self) -> List[Conta]:
        return await self.repository.listar_contas()

    async def atualizar_limite_credito(self, conta_id: int, novo_limite: Decimal):
        conta = await self.repository.buscar_conta_por_id(conta_id)
        if not conta:
            raise ValueError(f"Conta {conta_id} não encontrada")

        await self.repository.atualizar_limite_credito(conta_id, novo_limite)
