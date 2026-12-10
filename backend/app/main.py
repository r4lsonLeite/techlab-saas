from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
import os
import logging
from pathlib import Path
from core.database import engine, SessionLocal
from core.rate_limit import limiter
from core import security
from models import models

from routers import auth, usuarios, clientes, estoque, os as router_os, vendas, dashboard, configuracoes, financeiro

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="TechLab API - Tech Ninja SaaS", version="1.0.0")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

os.makedirs("uploads/evidencias", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# ==============================
# BANCO DE DADOS: CRIA AS TABELAS E SEMEIA UM ADMIN PADRÃO
# ==============================
# Em produção (Postgres/Render) o schema já existe via Alembic, então isto
# não faz nada. No modo local (SQLite, primeira execução) cria tudo sozinho,
# sem exigir nenhum comando manual de migração.
models.Base.metadata.create_all(bind=engine)

def seed_dados_iniciais():
    db = SessionLocal()
    try:
        if db.query(models.Usuario).first():
            return

        loja = db.query(models.Loja).first()
        if not loja:
            loja = models.Loja(nome="Minha Loja", cnpj="00000000000000")
            db.add(loja)
            db.commit()
            db.refresh(loja)

        admin = models.Usuario(
            nome="Administrador",
            email="admin@techlab.local",
            senha_hash=security.get_password_hash("admin123"),
            cargo="admin",
            loja_id=loja.id,
            ativo=True,
        )
        db.add(admin)
        db.commit()
        logger.info(
            "Usuário administrador padrão criado -> e-mail: admin@techlab.local | senha: admin123 "
            "(troque a senha pelo painel assim que entrar)."
        )
    finally:
        db.close()

seed_dados_iniciais()

allowed_origins = [
    "http://localhost:5173",
    "https://techlab-saas.vercel.app",
    "https://techlab-saas-git-main-railson1.vercel.app",
    "https://techlab-saas-n46xpcxf9-railson1.vercel.app"
]

env_origins = os.getenv("ALLOWED_ORIGINS", "")
if env_origins:
    allowed_origins.extend(
        [origin.strip() for origin in env_origins.split(",")]
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(set(allowed_origins)),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==============================
# REGISTRO DAS ROTAS MODULARES
# ==============================
app.include_router(auth.router)
app.include_router(usuarios.router)
app.include_router(clientes.router)
app.include_router(estoque.router)
app.include_router(router_os.router)
app.include_router(vendas.router)
app.include_router(dashboard.router)
app.include_router(configuracoes.router)
app.include_router(financeiro.router)

@app.get("/healthz")
def health_check():
    return {"status": "ok", "mensagem": "Motor Tech Ninja a rodar 100%!"}

# ==============================
# INTERFACE (FRONTEND) SERVIDA JUNTO COM A API
# ==============================
# Depois de compilado ('npm run build' dentro de frontend/), o app vira um
# único processo: a mesma porta serve a API e a tela. Qualquer PC da rede
# acessa o sistema completo abrindo http://<ip-deste-pc>:8000 no navegador.
# Precisa ficar por último: assim as rotas da API acima são sempre
# resolvidas primeiro, e só o que sobrar cai para os arquivos estáticos.
FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if FRONTEND_DIST.is_dir():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIST), html=True), name="frontend")
else:
    logger.warning(
        "Frontend ainda não foi compilado (pasta %s não encontrada). "
        "Rode 'npm run build' dentro da pasta frontend para servir a interface "
        "junto com a API.", FRONTEND_DIST
    )

