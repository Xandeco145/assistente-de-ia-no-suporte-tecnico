import httpx

URL_API = "http://127.0.0.1:8000/query"
TIMEOUT = 90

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
