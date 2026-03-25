from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db, criar_tabelas
from app import models, schemas
from app.auth import hash_senha, verificar_senha, criar_token

router = APIRouter()


@router.on_event("startup")
async def startup():
    await criar_tabelas()


@router.post(
    "/registro",
    response_model=schemas.Token,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar novo usuário",
    description="Cria um novo usuário e retorna um token JWT para autenticação imediata.",
)
async def registrar(dados: schemas.UsuarioRegistro, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Usuario).where(models.Usuario.email == dados.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="E-mail já cadastrado")

    usuario = models.Usuario(
        nome=dados.nome,
        email=dados.email,
        senha_hash=hash_senha(dados.senha),
    )
    db.add(usuario)
    await db.commit()
    await db.refresh(usuario)

    token = criar_token({"sub": usuario.email})
    return {"access_token": token, "token_type": "bearer"}


@router.post(
    "/login",
    response_model=schemas.Token,
    summary="Login do usuário",
    description="Autentica o usuário com e-mail e senha, retornando um token JWT.",
)
async def login(dados: schemas.UsuarioLogin, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Usuario).where(models.Usuario.email == dados.email))
    usuario = result.scalar_one_or_none()

    if not usuario or not verificar_senha(dados.senha, usuario.senha_hash):
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos")

    token = criar_token({"sub": usuario.email})
    return {"access_token": token, "token_type": "bearer"}