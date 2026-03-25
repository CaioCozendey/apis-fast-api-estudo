import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app import models, schemas
from app.auth import get_usuario_atual

router = APIRouter()


@router.post(
    "/",
    response_model=schemas.ContaResposta,
    status_code=status.HTTP_201_CREATED,
    summary="Criar conta corrente",
    description="Cria uma nova conta corrente vinculada ao usuário autenticado. O número da conta é gerado automaticamente.",
)
async def criar_conta(
    db: AsyncSession = Depends(get_db),
    usuario: models.Usuario = Depends(get_usuario_atual),
):
    numero = str(uuid.uuid4())[:8].upper()
    conta = models.Conta(numero=numero, usuario_id=usuario.id)
    db.add(conta)
    await db.commit()
    await db.refresh(conta)
    return conta


@router.get(
    "/",
    response_model=list[schemas.ContaResposta],
    summary="Listar minhas contas",
    description="Retorna todas as contas correntes do usuário autenticado.",
)
async def listar_contas(
    db: AsyncSession = Depends(get_db),
    usuario: models.Usuario = Depends(get_usuario_atual),
):
    result = await db.execute(
        select(models.Conta).where(models.Conta.usuario_id == usuario.id)
    )
    return result.scalars().all()


@router.get(
    "/{conta_id}",
    response_model=schemas.ContaResposta,
    summary="Consultar conta por ID",
    description="Retorna os dados de uma conta específica do usuário autenticado.",
)
async def obter_conta(
    conta_id: int,
    db: AsyncSession = Depends(get_db),
    usuario: models.Usuario = Depends(get_usuario_atual),
):
    result = await db.execute(
        select(models.Conta).where(
            models.Conta.id == conta_id,
            models.Conta.usuario_id == usuario.id,
        )
    )
    conta = result.scalar_one_or_none()
    if not conta:
        raise HTTPException(status_code=404, detail="Conta não encontrada")
    return conta