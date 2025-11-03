import pytest
from decimal import Decimal
from datetime import datetime
from domain_models import Conta, TipoConta, StatusConta


class TestContaModel:
    """
    Exemplos de testes unitários para o modelo Conta.

    Para executar os testes, instale pytest:
    pip install pytest pytest-asyncio

    Execute com:
    pytest test_example.py -v
    """

    def test_criar_conta(self):
        conta = Conta(
            id=1,
            numero_conta="00123-4",
            cpf_titular="12345678901",
            nome_titular="João da Silva",
            tipo_conta=TipoConta.CORRENTE,
            saldo=Decimal("1000.00"),
            limite_credito=Decimal("500.00"),
            status=StatusConta.ATIVA,
            data_criacao=datetime.now()
        )

        assert conta.numero_conta == "00123-4"
        assert conta.saldo == Decimal("1000.00")
        assert conta.tipo_conta == TipoConta.CORRENTE

    def test_saldo_disponivel(self):
        conta = Conta(
            id=1,
            numero_conta="00123-4",
            cpf_titular="12345678901",
            nome_titular="João da Silva",
            tipo_conta=TipoConta.CORRENTE,
            saldo=Decimal("1000.00"),
            limite_credito=Decimal("500.00"),
            status=StatusConta.ATIVA,
            data_criacao=datetime.now()
        )

        saldo_total = conta.saldo_disponivel()
        assert saldo_total == Decimal("1500.00")

    def test_pode_realizar_transacao(self):
        conta_ativa = Conta(
            id=1,
            numero_conta="00123-4",
            cpf_titular="12345678901",
            nome_titular="João da Silva",
            tipo_conta=TipoConta.CORRENTE,
            saldo=Decimal("1000.00"),
            limite_credito=Decimal("500.00"),
            status=StatusConta.ATIVA,
            data_criacao=datetime.now()
        )

        conta_bloqueada = Conta(
            id=2,
            numero_conta="00456-7",
            cpf_titular="98765432109",
            nome_titular="Maria Santos",
            tipo_conta=TipoConta.CORRENTE,
            saldo=Decimal("1000.00"),
            limite_credito=Decimal("500.00"),
            status=StatusConta.BLOQUEADA,
            data_criacao=datetime.now()
        )

        assert conta_ativa.pode_realizar_transacao(Decimal("100.00")) is True
        assert conta_bloqueada.pode_realizar_transacao(Decimal("100.00")) is False


# Exemplo de teste de integração assíncrono
@pytest.mark.asyncio
async def test_criar_conta_integration():
    """
    Exemplo de teste de integração.

    Este teste deve ser expandido para testar fluxos completos.
    """
    # TODO: Implementar testes de integração completos
    pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
