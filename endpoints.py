import time
from threading import Lock

from fastapi import APIRouter, HTTPException

from configuracao import COOLDOWN_SEGUNDOS
from rag import consultar_ia
from schemas.query import QueryRequest, QueryResponse, QuerySource

router = APIRouter()

_ultimo_uso ={"tempo": 0.0}
_trava = Lock()


@router.post("/query", response_model=QueryResponse)
def query_endpoint(payload: QueryRequest):
    with _trava:
        decorrido = time.monotonic() - _ultimo_uso["tempo"]
        if decorrido < COOLDOWN_SEGUNDOS:
            espera = COOLDOWN_SEGUNDOS - decorrido
            raise HTTPException(
                status_code=429,
                detail=f"Aguarde {espera:.0f}s antes de enviar outra pergunta.",
            )
        _ultimo_uso["tempo"] = time.monotonic()

    resposta, ids_usados = consultar_ia(payload.query)

    return QueryResponse(
        answer=resposta,
        sources=[QuerySource(source_id=id_os) for id_os in ids_usados],
    )
