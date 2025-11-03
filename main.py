from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from typing import List

from repository import DatabaseRepository
from conta_service import ContaService
from transacao_service import TransacaoService
from fatura_service import FaturaService
from credito_service import CreditoService

from schemas import (
    ContaCreate, ContaResponse,
    TransferenciaRequest, DepositoRequest, SaqueRequest,
    TransacaoResponse, PagamentoFaturaRequest, FaturaResponse,
    AnaliseCredito, AnaliseCreditoResponse
)


# Dependency Injection Container
class ServiceContainer:
    def __init__(self):
        self.repository = DatabaseRepository()
        self.conta_service = ContaService(self.repository)
        self.transacao_service = TransacaoService(self.repository)
        self.fatura_service = FaturaService(self.repository)
        self.credito_service = CreditoService(self.repository)


# Instância global dos serviços
services = ServiceContainer()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Inicializa o banco de dados na inicialização
    await services.repository.initialize_database()
    print("✓ Banco de dados inicializado")
    yield
    # Cleanup (se necessário)


# Criação da aplicação FastAPI
app = FastAPI(
    title="API Bancária",
    description="Sistema bancário com operações de conta, transferências e crédito",
    version="1.0.0",
    lifespan=lifespan
)


# ==================== ENDPOINTS DE CONTAS ====================

@app.post(
    "/contas",
    response_model=ContaResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Criar nova conta",
    tags=["Contas"]
)
async def criar_conta(conta_data: ContaCreate):
    """
    Cria uma nova conta bancária.

    - **cpf_titular**: CPF do titular (11 dígitos)
    - **nome_titular**: Nome completo do titular
    - **tipo_conta**: Tipo da conta (corrente ou poupanca)
    - **saldo_inicial**: Saldo inicial da conta
    """
    try:
        conta = await services.conta_service.criar_conta(
            cpf=conta_data.cpf_titular,
            nome=conta_data.nome_titular,
            tipo=conta_data.tipo_conta,
            saldo_inicial=conta_data.saldo_inicial
        )
        return conta
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.get(
    "/contas/{numero_conta}",
    response_model=ContaResponse,
    summary="Buscar conta",
    tags=["Contas"]
)
async def buscar_conta(numero_conta: str):
    """
    Busca uma conta pelo número.
    """
    try:
        conta = await services.conta_service.buscar_conta(numero_conta)
        return conta
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@app.get(
    "/contas",
    response_model=List[ContaResponse],
    summary="Listar todas as contas",
    tags=["Contas"]
)
async def listar_contas():
    """
    Lista todas as contas cadastradas.
    """
    contas = await services.conta_service.listar_todas_contas()
    return contas


# ==================== ENDPOINTS DE TRANSAÇÕES ====================

@app.post(
    "/transacoes/transferencia",
    response_model=TransacaoResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Realizar transferência",
    tags=["Transações"]
)
async def realizar_transferencia(transferencia: TransferenciaRequest):
    """
    Realiza uma transferência entre contas.

    - **conta_origem**: Número da conta de origem
    - **conta_destino**: Número da conta de destino
    - **valor**: Valor a ser transferido
    - **descricao**: Descrição da transferência
    """
    try:
        transacao = await services.transacao_service.realizar_transferencia(
            numero_conta_origem=transferencia.conta_origem,
            numero_conta_destino=transferencia.conta_destino,
            valor=transferencia.valor,
            descricao=transferencia.descricao
        )
        return transacao
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.post(
    "/transacoes/deposito",
    response_model=TransacaoResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Realizar depósito",
    tags=["Transações"]
)
async def realizar_deposito(deposito: DepositoRequest):
    """
    Realiza um depósito em uma conta.

    - **numero_conta**: Número da conta
    - **valor**: Valor a ser depositado
    - **descricao**: Descrição do depósito
    """
    try:
        transacao = await services.transacao_service.realizar_deposito(
            numero_conta=deposito.numero_conta,
            valor=deposito.valor,
            descricao=deposito.descricao
        )
        return transacao
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.post(
    "/transacoes/saque",
    response_model=TransacaoResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Realizar saque",
    tags=["Transações"]
)
async def realizar_saque(saque: SaqueRequest):
    """
    Realiza um saque de uma conta.

    - **numero_conta**: Número da conta
    - **valor**: Valor a ser sacado
    - **descricao**: Descrição do saque
    """
    try:
        transacao = await services.transacao_service.realizar_saque(
            numero_conta=saque.numero_conta,
            valor=saque.valor,
            descricao=saque.descricao
        )
        return transacao
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.get(
    "/transacoes/{numero_conta}",
    response_model=List[TransacaoResponse],
    summary="Listar transações da conta",
    tags=["Transações"]
)
async def listar_transacoes(numero_conta: str):
    """
    Lista todas as transações de uma conta.
    """
    try:
        transacoes = await services.transacao_service.listar_transacoes(numero_conta)
        return transacoes
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


# ==================== ENDPOINTS DE FATURAS ====================

@app.get(
    "/faturas/conta/{conta_id}",
    response_model=List[FaturaResponse],
    summary="Listar faturas da conta",
    tags=["Faturas"]
)
async def listar_faturas(conta_id: int):
    """
    Lista todas as faturas de uma conta.
    """
    try:
        faturas = await services.fatura_service.listar_faturas(conta_id)
        return faturas
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@app.post(
    "/faturas/pagamento",
    response_model=FaturaResponse,
    summary="Pagar fatura",
    tags=["Faturas"]
)
async def pagar_fatura(pagamento: PagamentoFaturaRequest):
    """
    Realiza o pagamento de uma fatura.

    - **conta_id**: ID da conta
    - **fatura_id**: ID da fatura
    - **valor**: Valor a ser pago
    """
    try:
        fatura = await services.fatura_service.pagar_fatura(
            conta_id=pagamento.conta_id,
            fatura_id=pagamento.fatura_id,
            valor_pagamento=pagamento.valor
        )
        return fatura
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


# ==================== ENDPOINTS DE CRÉDITO ====================

@app.post(
    "/credito/analisar",
    response_model=AnaliseCreditoResponse,
    summary="Analisar solicitação de crédito",
    tags=["Crédito"]
)
async def analisar_credito(analise: AnaliseCredito):
    """
    Analisa uma solicitação de crédito.

    Este endpoint utiliza uma lógica simplificada e deve ser
    expandido com integrações reais de análise de crédito.

    - **conta_id**: ID da conta
    - **valor_solicitado**: Valor de crédito solicitado
    - **renda_mensal**: Renda mensal do cliente
    - **tempo_cliente_meses**: Tempo de relacionamento com o banco
    """
    try:
        resultado = await services.credito_service.analisar_credito(
            conta_id=analise.conta_id,
            valor_solicitado=analise.valor_solicitado,
            renda_mensal=analise.renda_mensal,
            tempo_cliente_meses=analise.tempo_cliente_meses
        )
        return AnaliseCreditoResponse(**resultado)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.get(
    "/credito/consultar-score/{cpf}",
    summary="Consultar score de crédito",
    tags=["Crédito"]
)
async def consultar_score(cpf: str):
    """
    Endpoint placeholder para consulta de score de crédito.

    Este endpoint deve ser implementado com integração a bureaus de crédito.
    """
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Este endpoint ainda não foi implementado. Integração com bureau de crédito necessária."
    )


# ==================== ENDPOINT DE HEALTH CHECK ====================

@app.get(
    "/health",
    summary="Health check",
    tags=["Sistema"]
)
async def health_check():
    """
    Verifica o status da API.
    """
    return {
        "status": "healthy",
        "service": "API Bancária",
        "version": "1.0.0"
    }


# ==================== TRATAMENTO DE ERROS ====================

@app.exception_handler(Exception)
async def generic_exception_handler(request, exc):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Erro interno do servidor",
            "error": str(exc)
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
