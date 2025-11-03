import aiosqlite
from typing import List, Optional
from datetime import datetime
from decimal import Decimal
from domain_models import (
    Conta, Transacao, Fatura, 
    TipoConta, StatusConta, TipoTransacao, StatusFatura
)


class DatabaseRepository:
    def __init__(self, db_path: str = "banco.db"):
        self.db_path = db_path

    async def initialize_database(self):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute('''
                CREATE TABLE IF NOT EXISTS contas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    numero_conta TEXT UNIQUE NOT NULL,
                    cpf_titular TEXT NOT NULL,
                    nome_titular TEXT NOT NULL,
                    tipo_conta TEXT NOT NULL,
                    saldo REAL NOT NULL DEFAULT 0.0,
                    limite_credito REAL NOT NULL DEFAULT 0.0,
                    status TEXT NOT NULL DEFAULT 'ativa',
                    data_criacao TEXT NOT NULL
                )
            ''')

            await db.execute('''
                CREATE TABLE IF NOT EXISTS transacoes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conta_origem_id INTEGER,
                    conta_destino_id INTEGER,
                    valor REAL NOT NULL,
                    tipo TEXT NOT NULL,
                    descricao TEXT,
                    data_transacao TEXT NOT NULL,
                    FOREIGN KEY (conta_origem_id) REFERENCES contas(id),
                    FOREIGN KEY (conta_destino_id) REFERENCES contas(id)
                )
            ''')

            await db.execute('''
                CREATE TABLE IF NOT EXISTS faturas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conta_id INTEGER NOT NULL,
                    valor_total REAL NOT NULL,
                    valor_pago REAL NOT NULL DEFAULT 0.0,
                    data_vencimento TEXT NOT NULL,
                    data_pagamento TEXT,
                    status TEXT NOT NULL DEFAULT 'aberta',
                    data_criacao TEXT NOT NULL,
                    FOREIGN KEY (conta_id) REFERENCES contas(id)
                )
            ''')

            await db.commit()

    async def criar_conta(self, conta: Conta) -> Conta:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                '''INSERT INTO contas 
                (numero_conta, cpf_titular, nome_titular, tipo_conta, saldo, 
                 limite_credito, status, data_criacao)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                (
                    conta.numero_conta,
                    conta.cpf_titular,
                    conta.nome_titular,
                    conta.tipo_conta.value,
                    float(conta.saldo),
                    float(conta.limite_credito),
                    conta.status.value,
                    conta.data_criacao.isoformat()
                )
            )
            await db.commit()
            conta.id = cursor.lastrowid
            return conta

    async def buscar_conta_por_numero(self, numero_conta: str) -> Optional[Conta]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                'SELECT * FROM contas WHERE numero_conta = ?',
                (numero_conta,)
            )
            row = await cursor.fetchone()

            if row:
                return Conta(
                    id=row['id'],
                    numero_conta=row['numero_conta'],
                    cpf_titular=row['cpf_titular'],
                    nome_titular=row['nome_titular'],
                    tipo_conta=TipoConta(row['tipo_conta']),
                    saldo=Decimal(str(row['saldo'])),
                    limite_credito=Decimal(str(row['limite_credito'])),
                    status=StatusConta(row['status']),
                    data_criacao=datetime.fromisoformat(row['data_criacao'])
                )
            return None

    async def buscar_conta_por_id(self, conta_id: int) -> Optional[Conta]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                'SELECT * FROM contas WHERE id = ?',
                (conta_id,)
            )
            row = await cursor.fetchone()

            if row:
                return Conta(
                    id=row['id'],
                    numero_conta=row['numero_conta'],
                    cpf_titular=row['cpf_titular'],
                    nome_titular=row['nome_titular'],
                    tipo_conta=TipoConta(row['tipo_conta']),
                    saldo=Decimal(str(row['saldo'])),
                    limite_credito=Decimal(str(row['limite_credito'])),
                    status=StatusConta(row['status']),
                    data_criacao=datetime.fromisoformat(row['data_criacao'])
                )
            return None

    async def listar_contas(self) -> List[Conta]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute('SELECT * FROM contas ORDER BY data_criacao DESC')
            rows = await cursor.fetchall()

            return [
                Conta(
                    id=row['id'],
                    numero_conta=row['numero_conta'],
                    cpf_titular=row['cpf_titular'],
                    nome_titular=row['nome_titular'],
                    tipo_conta=TipoConta(row['tipo_conta']),
                    saldo=Decimal(str(row['saldo'])),
                    limite_credito=Decimal(str(row['limite_credito'])),
                    status=StatusConta(row['status']),
                    data_criacao=datetime.fromisoformat(row['data_criacao'])
                )
                for row in rows
            ]

    async def atualizar_saldo(self, conta_id: int, novo_saldo: Decimal):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                'UPDATE contas SET saldo = ? WHERE id = ?',
                (float(novo_saldo), conta_id)
            )
            await db.commit()

    async def atualizar_limite_credito(self, conta_id: int, novo_limite: Decimal):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                'UPDATE contas SET limite_credito = ? WHERE id = ?',
                (float(novo_limite), conta_id)
            )
            await db.commit()

    async def criar_transacao(self, transacao: Transacao) -> Transacao:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                '''INSERT INTO transacoes 
                (conta_origem_id, conta_destino_id, valor, tipo, descricao, data_transacao)
                VALUES (?, ?, ?, ?, ?, ?)''',
                (
                    transacao.conta_origem_id,
                    transacao.conta_destino_id,
                    float(transacao.valor),
                    transacao.tipo.value,
                    transacao.descricao,
                    transacao.data_transacao.isoformat()
                )
            )
            await db.commit()
            transacao.id = cursor.lastrowid
            return transacao

    async def listar_transacoes_conta(self, conta_id: int) -> List[Transacao]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                '''SELECT * FROM transacoes 
                WHERE conta_origem_id = ? OR conta_destino_id = ?
                ORDER BY data_transacao DESC''',
                (conta_id, conta_id)
            )
            rows = await cursor.fetchall()

            return [
                Transacao(
                    id=row['id'],
                    conta_origem_id=row['conta_origem_id'],
                    conta_destino_id=row['conta_destino_id'],
                    valor=Decimal(str(row['valor'])),
                    tipo=TipoTransacao(row['tipo']),
                    descricao=row['descricao'],
                    data_transacao=datetime.fromisoformat(row['data_transacao'])
                )
                for row in rows
            ]

    async def criar_fatura(self, fatura: Fatura) -> Fatura:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                '''INSERT INTO faturas 
                (conta_id, valor_total, valor_pago, data_vencimento, 
                 data_pagamento, status, data_criacao)
                VALUES (?, ?, ?, ?, ?, ?, ?)''',
                (
                    fatura.conta_id,
                    float(fatura.valor_total),
                    float(fatura.valor_pago),
                    fatura.data_vencimento.isoformat(),
                    fatura.data_pagamento.isoformat() if fatura.data_pagamento else None,
                    fatura.status.value,
                    fatura.data_criacao.isoformat()
                )
            )
            await db.commit()
            fatura.id = cursor.lastrowid
            return fatura

    async def buscar_fatura_por_id(self, fatura_id: int) -> Optional[Fatura]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                'SELECT * FROM faturas WHERE id = ?',
                (fatura_id,)
            )
            row = await cursor.fetchone()

            if row:
                return Fatura(
                    id=row['id'],
                    conta_id=row['conta_id'],
                    valor_total=Decimal(str(row['valor_total'])),
                    valor_pago=Decimal(str(row['valor_pago'])),
                    data_vencimento=datetime.fromisoformat(row['data_vencimento']),
                    data_pagamento=datetime.fromisoformat(row['data_pagamento']) if row['data_pagamento'] else None,
                    status=StatusFatura(row['status']),
                    data_criacao=datetime.fromisoformat(row['data_criacao'])
                )
            return None

    async def atualizar_fatura(self, fatura: Fatura):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                '''UPDATE faturas 
                SET valor_pago = ?, data_pagamento = ?, status = ?
                WHERE id = ?''',
                (
                    float(fatura.valor_pago),
                    fatura.data_pagamento.isoformat() if fatura.data_pagamento else None,
                    fatura.status.value,
                    fatura.id
                )
            )
            await db.commit()

    async def listar_faturas_conta(self, conta_id: int) -> List[Fatura]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                'SELECT * FROM faturas WHERE conta_id = ? ORDER BY data_vencimento DESC',
                (conta_id,)
            )
            rows = await cursor.fetchall()

            return [
                Fatura(
                    id=row['id'],
                    conta_id=row['conta_id'],
                    valor_total=Decimal(str(row['valor_total'])),
                    valor_pago=Decimal(str(row['valor_pago'])),
                    data_vencimento=datetime.fromisoformat(row['data_vencimento']),
                    data_pagamento=datetime.fromisoformat(row['data_pagamento']) if row['data_pagamento'] else None,
                    status=StatusFatura(row['status']),
                    data_criacao=datetime.fromisoformat(row['data_criacao'])
                )
                for row in rows
            ]
