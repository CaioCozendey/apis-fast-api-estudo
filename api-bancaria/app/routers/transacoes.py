from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app import models, schemas
from app.auth import get_usuario_atual

router = APIRouter()


async def _get_conta_do_usuario(conta_id: int, usuario_id: int, db: AsyncSession) -> models.Conta:
    result = await db.execute(
        select(models.Conta).where(
            models.Conta.id == conta_id,
            models.Conta.usuario_id == usuario_id,
        )
    )
    conta = result.scalar_one_or_none()
    if not conta:
        raise HTTPException(status_code=404, detail="Conta não encontrada")
    return conta


@router.post(
    "/{conta_id}",
    response_model=schemas.TransacaoResposta,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar depósito ou saque",
    description="""
Registra uma transação (depósito ou saque) em uma conta corrente.

**Regras de validação:**
- O valor deve ser positivo
- Para saques: o saldo da conta deve ser suficiente
    """,
)
async def criar_transacao(
    conta_id: int,
    dados: schemas.TransacaoCriar,
    db: AsyncSession = Depends(get_db),
    usuario: models.Usuario = Depends(get_usuario_atual),
):
    conta = await _get_conta_do_usuario(conta_id, usuario.id, db)

    if dados.tipo == models.TipoTransacao.saque:
        if conta.saldo < dados.valor:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Saldo insuficiente. Saldo atual: R$ {conta.saldo:.2f}",
            )
        conta.saldo -= dados.valor
    else:
        conta.saldo += dados.valor

    transacao = models.Transacao(
        tipo=dados.tipo,
        valor=dados.valor,
        descricao=dados.descricao,
        conta_id=conta.id,
    )
    db.add(transacao)
    await db.commit()
    await db.refresh(transacao)
    return transacao


@router.get(
    "/{conta_id}/extrato",
    response_model=schemas.Extrato,
    summary="Obter extrato da conta",
    description="Retorna o extrato completo da conta com todas as transações, totais de depósitos e saques.",
)
async def obter_extrato(
    conta_id: int,
    db: AsyncSession = Depends(get_db),
    usuario: models.Usuario = Depends(get_usuario_atual),
):
    conta = await _get_conta_do_usuario(conta_id, usuario.id, db)

    result = await db.execute(
        select(models.Transacao)
        .where(models.Transacao.conta_id == conta.id)
        .order_by(models.Transacao.criado_em.desc())
    )
    transacoes = result.scalars().all()

    total_depositos = sum(t.valor for t in transacoes if t.tipo == models.TipoTransacao.deposito)
    total_saques = sum(t.valor for t in transacoes if t.tipo == models.TipoTransacao.saque)

    return schemas.Extrato(
        conta=conta,
        transacoes=transacoes,
        total_depositos=total_depositos,
        total_saques=total_saques,
    )