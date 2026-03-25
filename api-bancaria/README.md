# 🏦 API Bancária Assíncrona com FastAPI

## 🚀 Como executar

### 1. Instalar dependências
```bash
cd banco_api
pip install -r requirements.txt
```

### 2. Iniciar o servidor
```bash
uvicorn main:app --reload
```

### 3. Acessar a documentação interativa
Abra no navegador: **http://localhost:8000/docs**

---

## 📋 Fluxo de uso

1. **POST /auth/registro** → Registre um usuário
2. **POST /auth/login** → Faça login e copie o `access_token`
3. Clique em **Authorize 🔒** no Swagger e cole: `Bearer SEU_TOKEN`
4. **POST /contas/** → Crie uma conta corrente
5. **POST /transacoes/{conta_id}** → Faça depósitos e saques
6. **GET /transacoes/{conta_id}/extrato** → Veja o extrato

---

## 🗂️ Estrutura do projeto

```
banco_api/
├── main.py                  # Entrada da aplicação
├── requirements.txt
└── app/
    ├── database.py          # Configuração do banco (SQLite async)
    ├── models.py            # Tabelas do banco (SQLAlchemy)
    ├── schemas.py           # Validação de dados (Pydantic)
    ├── auth.py              # JWT e segurança
    └── routers/
        ├── auth.py          # Endpoints de autenticação
        ├── contas.py        # Endpoints de contas
        └── transacoes.py    # Endpoints de transações
```
