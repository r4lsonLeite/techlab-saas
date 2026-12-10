import os
import urllib.parse
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env, se existir
load_dotenv()

# 1. Tenta pegar a URL configurada no painel do Render (Neon)
DATABASE_URL = os.getenv("DATABASE_URL")

# 2. Se não achar e houver credenciais de Postgres no .env, monta a URL
#    (modo local "avançado", com um Postgres de verdade rodando no PC).
if not DATABASE_URL:
    senha = os.getenv("DB_PASSWORD")
    if senha:
        usuario = os.getenv("DB_USER", "postgres")
        host = os.getenv("DB_HOST", "localhost")
        porta = os.getenv("DB_PORT", "5432")
        banco = os.getenv("DB_NAME", "projeto_finall")
        senha_segura = urllib.parse.quote_plus(senha)
        DATABASE_URL = f"postgresql://{usuario}:{senha_segura}@{host}:{porta}/{banco}"

# 3. Modo local padrão: sem Postgres nenhum, usa um arquivo SQLite único
#    guardado em /data na raiz do projeto. Zero instalação, zero serviço
#    para manter rodando — é só ligar o app.
if not DATABASE_URL:
    DATA_DIR = Path(__file__).resolve().parents[2] / "data"
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    DATABASE_URL = f"sqlite:///{DATA_DIR / 'techlab.db'}"

# 4. Correção obrigatória do SQLAlchemy para o Render/Neon
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

# 5. Inicializa a conexão
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
