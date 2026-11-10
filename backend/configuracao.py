import os
import sys
from pathlib import Path

from dotenv import load_dotenv

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

DSN = os.getenv("DSN")
if DSN and ":" not in DSN:
    DSN = str(BASE_DIR / DSN)

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

PASTA_FAISS = BASE_DIR / "banco_faiss"
PASTA_LOGS = BASE_DIR / "logs"

SINC_MESES = int(os.getenv("SINC_MESES", "6"))

COOLDOWN_SEGUNDOS = float(os.getenv("COOLDOWN_SEGUNDOS", "5"))
