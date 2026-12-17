"""Adaptadores OCI/LangChain e Oracle Vector Search; opt-in explícito."""
import math
import os
import hashlib
from array import array
from pathlib import Path
import re
from .retrieval import Hit, corpus_digest, load_chunks
from .service import Copilot, PROMPT, ROOT


def env(name):
    result = os.environ.get(name, "").strip()
    if not result:
        raise ValueError(f"Variável obrigatória não definida: {name}")
    return result


def cloud_settings():
    if os.getenv("COPILOT_ALLOW_CLOUD") != "1":
        raise ValueError("Modo cloud bloqueado; revise custo e dados, defina COPILOT_ALLOW_CLOUD=1")
    region = env("OCI_REGION")
    if not re.fullmatch(r"[a-z]+-[a-z0-9]+-[0-9]+", region):
        raise ValueError("Região OCI inválida")
    endpoint = f"https://inference.generativeai.{region}.oci.oraclecloud.com"
    return {
        "service_endpoint": endpoint,
        "compartment_id": env("OCI_COMPARTMENT_ID"),
        "auth_profile": os.getenv("OCI_PROFILE", "DEFAULT"),
        "auth_file_location": str(Path(os.getenv("OCI_CONFIG_FILE", "~/.oci/config")).expanduser()),
    }


def vector(value):
    if not value or any(not math.isfinite(float(v)) for v in value):
        raise ValueError("Embedding inválido")
    result = array("f", value)
    if not any(result):
        raise ValueError("Embedding nulo")
    return result


class OracleIndex:
    def __init__(self, chunks, embeddings, connect, model_id):
        self.chunks = {c.id: c for c in chunks}
        self.embeddings = embeddings
        self.connect = connect
        self.digest = corpus_digest(list(self.chunks.values()))
        self.namespace = hashlib.sha256(f"{self.digest}:{model_id}".encode()).hexdigest()

    def ingest(self):
        chunks = list(self.chunks.values())
        # A base é pequena. Para cargas maiores, adotar batching e rate limits.
        embedded = [vector(v) for v in self.embeddings.embed_documents(
            [c.title + "\n" + c.text for c in chunks])]
        if len(embedded) != len(chunks) or len({len(v) for v in embedded}) != 1:
            raise ValueError("Quantidade ou dimensão dos embeddings inconsistente")
        with self.connect() as conn:
            try:
                with conn.cursor() as cur:
                    cur.executemany(
                        """MERGE INTO lab_rag_vectors t
                           USING (SELECT :ns ns, :chunk_id chunk_id FROM dual) s
                           ON (t.namespace=s.ns AND t.chunk_id=s.chunk_id)
                           WHEN MATCHED THEN UPDATE SET t.embedding=:embedding
                           WHEN NOT MATCHED THEN INSERT (namespace, chunk_id, embedding)
                           VALUES (:ns, :chunk_id, :embedding)""",
                        [{"ns": self.namespace, "chunk_id": c.id, "embedding": v}
                         for c, v in zip(chunks, embedded)],
                    )
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        return len(chunks)

    def search(self, question, top_k=3):
        if not isinstance(top_k, int) or not 1 <= top_k <= 8:
            raise ValueError("top_k inválido")
        query = vector(self.embeddings.embed_query(question))
        with self.connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    f"""SELECT chunk_id, VECTOR_DISTANCE(embedding, :embedding, COSINE) AS distance
                        FROM lab_rag_vectors WHERE namespace=:ns
                        ORDER BY distance, chunk_id FETCH FIRST {top_k} ROWS ONLY""",
                    embedding=query, ns=self.namespace)
                rows = list(cur)
        if not rows:
            raise RuntimeError("Índice OCI/Oracle vazio; execute ingest-cloud primeiro")
        return [Hit(self.chunks[ident], 1.0 - float(distance)) for ident, distance in rows
                if ident in self.chunks and distance is not None and math.isfinite(float(distance))]


class LangChainGenerator:
    name = "oci-langchain"

    def __init__(self, chat):
        self.chat = chat

    def generate(self, question, hits):
        # Dados delimitados e nenhum plugin/ferramenta de execução.
        context = "\n\n".join(f"[{h.chunk.id}] {h.chunk.title}\n{h.chunk.text}" for h in hits)
        reply = self.chat.invoke([
            ("system", PROMPT),
            ("human", f"PERGUNTA:\n{question}\n\nTRECHOS:\n{context}"),
        ])
        if not isinstance(reply.content, str):
            return "SEM_EVIDENCIA"
        return reply.content


def make_cloud(root=ROOT / "data/runbooks", trace_path=None):
    settings = cloud_settings()
    from langchain_oci import ChatOCIGenAI, OCIGenAIEmbeddings
    import oracledb
    embed_model = env("OCI_EMBED_MODEL")
    embeddings = OCIGenAIEmbeddings(model_id=embed_model, **settings)
    chat = ChatOCIGenAI(model_id=env("OCI_CHAT_MODEL"), model_kwargs={
        "temperature": 0, "max_tokens": 500}, **settings)
    user, password, dsn = env("ORACLE_USER"), env("ORACLE_PASSWORD"), env("ORACLE_DSN")
    def connect():
        return oracledb.connect(user=user, password=password, dsn=dsn)
    threshold = float(os.getenv("OCI_MIN_SIMILARITY", "0.5"))
    if not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("OCI_MIN_SIMILARITY inválido")
    return Copilot(OracleIndex(load_chunks(root), embeddings, connect, embed_model),
                   LangChainGenerator(chat), threshold, trace_path)
