import httpx

TIMEOUT = 90

URL_BASE = "http://127.0.0.1:8000"
URL_API = URL_BASE + "/query"

async def perguntar(texto: str) -> tuple[str, list[int]]:
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as cliente:
            resposta = await cliente.post(URL_API, json={"query": texto})
    except httpx.ConnectError:
        return "Não consegui conectar ao servidor. O backend está rodando?", []
    except httpx.TimeoutException:
        return "O servidor demorou demais para responder. Tente novamente.", []

    if resposta.status_code == 429:
        return resposta.json()["detail"], []
    if resposta.status_code != 200:
        return f"Erro no servidor (código {resposta.status_code}).", []

    dados = resposta.json()
    ids_os = [fonte["source_id"] for fonte in dados["sources"]]
    return dados["answer"], ids_os

async def iniciar_sincronizacao() -> str:
    try:
        async with httpx.AsyncClient(timeout=10) as cliente:
            resposta = await cliente.post(URL_BASE + "/sincronizacao")
    except httpx.TransportError:
        return "Não foi possível conectar ao servidor."
    if resposta.status_code != 200:
        return "O servidor não conseguiu iniciar a sincronização."
    return resposta.json()["status"]

async def buscar_log() -> tuple[bool, str | None]:
    try:
        async with httpx.AsyncClient(timeout=10) as cliente:
            resposta = await cliente.get(URL_BASE + "/sincronizacao/log")
    except httpx.TransportError:
        return False, "Não foi possível obter o log: servidor indisponível."
    if resposta.status_code != 200:
        return False, "Não foi possível obter o log do servidor."
    dados = resposta.json()
    return dados["em_andamento"], dados["log"]