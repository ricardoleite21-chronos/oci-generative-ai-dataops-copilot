"""API FastAPI + interface web local; nenhum endpoint de mutação."""
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .service import ROOT, Copilot


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=700)
    top_k: int = Field(default=3, ge=1, le=8)


def build_app(service=None):
    if service is None:
        mode = os.getenv("COPILOT_MODE", "local")
        trace_path = Path(os.getenv("TRACE_FILE", "output/traces.jsonl"))
        if mode == "oci":
            from .cloud import make_cloud
            service = make_cloud(trace_path=trace_path)
        elif mode == "local":
            service = Copilot.local(trace_path=trace_path)
        else:
            raise ValueError("COPILOT_MODE inválido")
    app = FastAPI(title="DataOps Copilot", version="1.0.0")
    app.mount("/static", StaticFiles(directory=ROOT / "web"), name="static")

    @app.get("/", include_in_schema=False)
    def home():
        return FileResponse(ROOT / "web/index.html")

    @app.get("/health")
    def health():
        # Prontidão do processo, não saúde do serviço OCI ou banco.
        return {"status": "ok", "mode": service.generator.name,
                "corpus_version": service.index.digest,
                "chunks": len(service.index.chunks)}

    @app.post("/ask")
    def ask(payload: Question):
        try:
            return service.ask(payload.question, payload.top_k)
        except Exception:
            # Não expor configuração, prompt, SQL, credenciais ou stack trace.
            raise HTTPException(status_code=503, detail="Falha no processamento; verifique o ambiente autorizado.") from None

    return app
