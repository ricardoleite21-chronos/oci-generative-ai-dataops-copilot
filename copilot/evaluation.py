"""Avaliação offline de recuperação, classificação e citações."""
import json
from pathlib import Path
from statistics import median
from .service import Copilot, ROOT


def evaluate(service=None, path=ROOT / "data/eval/questions.json"):
    service = service or Copilot.local()
    cases = json.loads(Path(path).read_text(encoding="utf-8"))
    if not cases:
        raise ValueError("Conjunto de avaliação vazio")
    rows = []
    for case in cases:
        result = service.ask(case["question"], 3)
        expected_source = case.get("source")
        expected = case["expected"]
        ids = result["retrieved_ids"]
        # Mapear IDs para arquivos, sem assumir que o primeiro chunk é relevante.
        chunks = service.index.chunks
        by_id = chunks if isinstance(chunks, dict) else {c.id: c for c in chunks}
        retrieved_files = [by_id[ident].source for ident in ids if ident in by_id]
        rank = next((n for n, f in enumerate(retrieved_files, 1) if f == expected_source), None)
        correct_source = bool(expected_source and any(s["source"] == expected_source
                              for s in result["sources"]))
        status_ok = expected == result["status"]
        citation_valid = bool(result["sources"]) and set(result["cited_ids"]) <= set(ids)
        rows.append({"id": case["id"], "expected": expected, "actual": result["status"],
                     "expected_source": expected_source, "rank": rank,
                     "cited_expected_source": correct_source, "citation_valid": citation_valid,
                     "status_ok": status_ok, "passed": status_ok and (
                          correct_source and citation_valid if expected == "answered" else True),
                     "elapsed_ms": result["elapsed_ms"]})
    answerable = [r for r in rows if r["expected"] == "answered"]
    negative = [r for r in rows if r["expected"] != "answered"]
    answered = [r for r in rows if r["actual"] == "answered"]
    avg = lambda seq: round(sum(seq) / len(seq), 4) if seq else None
    return {"corpus_version": service.index.digest, "cases": len(rows),
            "passed": sum(r["passed"] for r in rows),
            "status_accuracy": avg([r["status_ok"] for r in rows]),
            "hit_at_3": avg([bool(r["rank"]) for r in answerable]),
            "mrr_at_3": avg([1/r["rank"] if r["rank"] else 0 for r in answerable]),
            "cited_source_accuracy": avg([r["cited_expected_source"] for r in answerable]),
            "citation_valid_rate": avg([r["citation_valid"] for r in answered]),
            "negative_status_accuracy": avg([r["status_ok"] for r in negative]),
            "median_latency_ms": round(median(r["elapsed_ms"] for r in rows), 3),
            "rows": rows}
