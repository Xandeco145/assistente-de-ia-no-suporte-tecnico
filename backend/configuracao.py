import os
import sys
from pathlib import Path

from dotenv import load_dotenv

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent.parent

os.chdir(BASE_DIR)

load_dotenv(BASE_DIR / ".env")

DSN = os.getenv("DSN")

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

PASTA_FAISS = Path("banco_faiss")
PASTA_LOGS = Path("logs")

SINC_MESES = int(os.getenv("SINC_MESES", "6"))

COOLDOWN_SEGUNDOS = float(os.getenv("COOLDOWN_SEGUNDOS", "5"))
