import socket
import sys
import threading
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "backend"))
sys.path.insert(0, str(RAIZ / "frontend"))

import flet as ft
import uvicorn

import app_gui

HOST = "127.0.0.1"
PORTA = 8000


def subir_backend():
    from main import app

    servidor = uvicorn.Server(
        uvicorn.Config(app, host=HOST, port=PORTA, log_config=None)
    )
    servidor.run()


def aguardar_backend(limite_segundos: int = 30) -> bool:
    fim = time.monotonic() + limite_segundos
    while time.monotonic() < fim:
        try:
            with socket.create_connection((HOST, PORTA), timeout=1):
                return True
        except OSError:
            time.sleep(0.5)
    return False


if __name__ == "__main__":
    if "--sincronizar" in sys.argv:
        from sincronizacao import sincronizar

        sys.exit(0 if sincronizar() else 1)

    threading.Thread(target=subir_backend, daemon=True).start()
    aguardar_backend()
    ft.run(app_gui.main)