from datetime import date
from typing import Any

import firebird.driver as fb
from firebird.driver import driver_config

from configuracao import DB_PASSWORD, DB_USER, DSN, BASE_DIR

for pasta in (BASE_DIR / "firebird", BASE_DIR, BASE_DIR.parent / "firebird"):
    caminho_dll = pasta / "fbclient.dll"
    if caminho_dll.exists():
        driver_config.fb_client_library.value = str(caminho_dll)
        break

SQL_OS_ENCERRADAS = """
    SELECT OS_CODI,
           OS_SERV_SOLICITADO,
           OS_SERV_REALIZADO
    FROM OS_INFO
    WHERE DATA_FECHAMENTO >= ?
      AND OS_ENCERRADA = 'S'
"""

def ler_texto(valor: Any) -> str:
    if valor is None:
        return ""

    if hasattr(valor, "read"):
        valor = valor.read()

    if isinstance(valor, bytes):
        return valor.decode("utf-8", errors="replace")

    return str(valor)

def buscar_os_encerradas(data_inicial: date) -> list[dict[str, Any]]:
    with fb.connect(DSN, user=DB_USER, password=DB_PASSWORD) as conexao:
        with conexao.cursor() as cursor:
            cursor.execute(SQL_OS_ENCERRADAS, (data_inicial,))
            return [
                {
                    "id": linha[0],
                    "servico_solicitado": ler_texto(linha[1]),
                    "servico_realizado": ler_texto(linha[2]),
                }
                for linha in cursor.fetchall()
            ]
