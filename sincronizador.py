import time
from contextlib import suppress
from datetime import date, timedelta

import schedule

from configuracao import SINC_HORA, SINC_MESES, SINC_MINUTOS
from conexao_banco import buscar_os_encerradas
from rag import atualizar_base_vetorial


def sincronizar():
    with suppress(Exception):
        data_inicial = date.today() - timedelta(days=SINC_MESES * 30)
        atualizar_base_vetorial(buscar_os_encerradas(data_inicial))


if __name__ == "__main__":
    sincronizar()
    schedule.every().day.at(f"{SINC_HORA:02d}:{SINC_MINUTOS:02d}").do(sincronizar)

    while True:
        schedule.run_pending()
        time.sleep(60)
