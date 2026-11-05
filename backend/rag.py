import time
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

from configuracao import PASTA_FAISS

SEM_RESPOSTA = "Não encontrei resultados relevantes. Solicite ajuda a um técnico de nível superior."
LOTE = 90
PAUSA = 60

PROMPT = """Você é um assistente técnico especialista. Use EXCLUSIVAMENTE o contexto de OS antigas abaixo para responder à pergunta.
Se a resposta não estiver no contexto, diga: "{sem_resposta}"
NUNCA invente soluções.
NUNCA pesquise na web.

Contexto de OS Antigas:
{contexto}

Pergunta: {pergunta}
Resposta:"""

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
gemini_31 = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    temperature=0.0,
    thinking_budget=0,
    max_retries=0,
    timeout=12,
)

gemini_35l = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    thinking_level="low",
    # temperature=0.0,
    # thinking_budget=0,
    max_retries=0,
    timeout=12,
)

gemini_35 = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    temperature=0.0,
    thinking_budget=0,
    max_retries=0,
    timeout=12,
)

gemini_36 = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    temperature=0.0,
    thinking_budget=0,
    max_retries=0,
    timeout=12,
)

gemini_37 = ChatGoogleGenerativeAI(
    model="gemini-3.7-flash",
    temperature=0.0,
    thinking_budget=0,
    max_retries=0,
    timeout=12,
)

gemini_38 = ChatGoogleGenerativeAI(
    model="gemini-3.8-flash",
    temperature=0.0,
    thinking_budget=0,
    max_retries=0,
    timeout=12,
)

cadeia = gemini_35l.with_fallbacks([gemini_36, gemini_35, gemini_37, gemini_31, gemini_38]) | StrOutputParser()


_cache = {"mtime": None, "store": None}


def carregar_indice():
    arquivo = PASTA_FAISS / "index.faiss"
    if not arquivo.exists():
        return None

    mtime = arquivo.stat().st_mtime
    if _cache["mtime"] != mtime:
        _cache["store"] = FAISS.load_local(
            str(PASTA_FAISS), embeddings, allow_dangerous_deserialization=True
        )
        _cache["mtime"] = mtime
    return _cache["store"]


def atualizar_base_vetorial(dados_os):
    vector_store = carregar_indice()
    existentes = set(vector_store.index_to_docstore_id.values()) if vector_store else set()

    documentos = [
        Document(
            page_content=f"Problema: {os_item['servico_solicitado']}\nSolução: {os_item['servico_realizado']}",
            metadata={"id": os_item["id"]},
        )
        for os_item in dados_os
        if str(os_item["id"]) not in existentes
        and (os_item["servico_solicitado"].strip() or os_item["servico_realizado"].strip())
    ]

    for inicio in range(0, len(documentos), LOTE):
        lote = documentos[inicio:inicio + LOTE]
        ids = [str(doc.metadata["id"]) for doc in lote]

        if vector_store is None:
            vector_store = FAISS.from_documents(lote, embeddings, ids=ids)
        else:
            vector_store.add_documents(lote, ids=ids)

        vector_store.save_local(str(PASTA_FAISS))

        if inicio + LOTE < len(documentos):
            time.sleep(PAUSA)

        return [doc.metadata["id"] for doc in documentos]


def consultar_ia(pergunta):
    vector_store = carregar_indice()
    if vector_store is None:
        return SEM_RESPOSTA, []

    docs = vector_store.similarity_search(pergunta, k=3)
    contexto = "\n\n---\n\n".join(doc.page_content for doc in docs)

    resposta = cadeia.invoke(
        PROMPT.format(sem_resposta=SEM_RESPOSTA, contexto=contexto, pergunta=pergunta)
    )

    if resposta.strip().startswith(SEM_RESPOSTA):
        return resposta, []

    return resposta, [doc.metadata["id"] for doc in docs]
