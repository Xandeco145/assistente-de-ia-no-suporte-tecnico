from fastapi import APIRouter

from rag import consultar_ia
from schemas.query import QueryRequest, QueryResponse, QuerySource

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
def query_endpoint(payload: QueryRequest):
    resposta, ids_usados = consultar_ia(payload.query)

    return QueryResponse(
        answer=resposta,
        sources=[QuerySource(source_id=id_os) for id_os in ids_usados],
    )
