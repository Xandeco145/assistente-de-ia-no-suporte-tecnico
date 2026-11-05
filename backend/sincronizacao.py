import traceback
from datetime import date, datetime, timedelta

from configuracao import PASTA_LOGS, SINC_MESES
from conexao_banco import buscar_os_encerradas
from rag import atualizar_base_vetorial

from filelock import FileLock, Timeout

from time import sleep

MAX_TENTATIVAS = 5
ESPERA_INICIAL = 30      # segundos
ESPERA_MAXIMA = 1800     # segundos (30 min)

PASTA_LOGS.mkdir(exist_ok=True)
TRAVA = FileLock(str(PASTA_LOGS / "sincronizacao.lock"))

ARQUIVO_TRAVA = PASTA_LOGS / "sincronizacao.lock"
TRAVA = FileLock(str(ARQUIVO_TRAVA))

ARQUIVO_LOG = PASTA_LOGS / "log.txt"
MARCA_SUCESSO = "SINCRONIZAÇÃO CONCLUÍDA COM SUCESSO"


def ultimo_ciclo_concluiu() -> bool:
    if not ARQUIVO_LOG.exists():
        return False
    linhas = ARQUIVO_LOG.read_text(encoding="utf-8").strip().splitlines()
    return bool(linhas) and MARCA_SUCESSO in linhas[-1]


def iniciar_log():
    PASTA_LOGS.mkdir(exist_ok=True)
    if ultimo_ciclo_concluiu():
        ARQUIVO_LOG.write_text("", encoding="utf-8")


def registrar(mensagem: str):
    with ARQUIVO_LOG.open("a", encoding="utf-8") as arquivo:
        arquivo.write(f"[{datetime.now():%d/%m/%Y %H:%M:%S}] {mensagem}\n")


def _tentar() -> bool:
    try:
        data_inicial = date.today() - timedelta(days=SINC_MESES * 30)
        dados = buscar_os_encerradas(data_inicial)
        registrar(f"{len(dados)} OS encerradas encontradas no banco.")

        novas = atualizar_base_vetorial(dados)
        if novas:
            registrar("OS sincronizadas: " + ", ".join(str(id_os) for id_os in novas))
        else:
            registrar("Nenhuma OS nova para sincronizar.")
    except Exception as erro:
        registrar(f"FALHA: {erro}")
        return False
    return True

def sincronizar() -> bool:
    try:
        with TRAVA.acquire(timeout=0):
            iniciar_log()
            for tentativa in range(1, MAX_TENTATIVAS + 1):
                registrar(f"Sincronização iniciada (tentativa {tentativa} de {MAX_TENTATIVAS}).")
                if _tentar():
                    registrar(MARCA_SUCESSO)
                    return True
                if tentativa < MAX_TENTATIVAS:
                    espera = min(ESPERA_INICIAL * 2 ** (tentativa - 1), ESPERA_MAXIMA)
                    registrar(f"Nova tentativa em {espera} segundos.")
                    sleep(espera)

            registrar("Limite de tentativas esgotado. Nova sincronização na próxima execução agendada.")
            return False
    except Timeout:
        registrar("Sincronização já em andamento. Nova solicitação ignorada.")
        return False
    except Exception as erro:
        registrar(f"ERRO INESPERADO: {erro}")
        registrar(traceback.format_exc())
        return False

def em_andamento() -> bool:
    try:
        with FileLock(str(ARQUIVO_TRAVA), timeout=0):
            return False
    except Timeout:
        return True


def ler_log() -> str | None:
    if not ARQUIVO_LOG.exists():
        return None
    return ARQUIVO_LOG.read_text(encoding="utf-8")