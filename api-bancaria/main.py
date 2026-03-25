from fastapi import FastAPI
from fastapi.openapi.docs import get_swagger_ui_html
from app.routers import auth, contas, transacoes

from fastapi import Depends
from fastapi.security import HTTPBearer

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

app = FastAPI(
    title="🏦 API Bancária Assíncrona",
    version="1.0.0",
    docs_url=None,
)

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description="API com autenticação JWT",
        routes=app.routes,
    )

    if "components" not in openapi_schema:
        openapi_schema["components"] = {}

    if "securitySchemes" not in openapi_schema["components"]:
        openapi_schema["components"]["securitySchemes"] = {}

    openapi_schema["components"]["securitySchemes"]["BearerAuth"] = {
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "JWT",
    }

    openapi_schema["security"] = [{"BearerAuth": []}]

    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

app.include_router(auth.router, prefix="/auth", tags=["🔐 Autenticação"])
app.include_router(contas.router, prefix="/contas", tags=["🏦 Contas"])
app.include_router(transacoes.router, prefix="/transacoes", tags=["💸 Transações"])


@app.get("/")
async def root():
    return {"mensagem": "API Bancária online!", "docs": "/docs"}


@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui():
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="API Bancária - Docs",
        swagger_js_url="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js",
        swagger_css_url="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css",
    )

security = HTTPBearer()

@app.get("/rota-protegida")
def rota(token=Depends(security)):
    return {"ok": True}