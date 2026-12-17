"""CLI local por padrão, sem conexão externa."""
import argparse
import json
from pathlib import Path
from .service import Copilot, ROOT
from .evaluation import evaluate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    ask = subs.add_parser("ask")
    ask.add_argument("question")
    ask.add_argument("--mode", choices=["local", "oci"], default="local")
    ask.add_argument("--top-k", type=int, default=3)
    ask.add_argument("--trace", type=Path, default=Path("output/traces.jsonl"))
    ev = subs.add_parser("evaluate")
    ev.add_argument("--output", type=Path, default=Path("output/evaluation.json"))
    ev.add_argument("--questions", type=Path, default=ROOT / "data/eval/questions.json")
    cloud = subs.add_parser("ingest-cloud")
    cloud.add_argument("--confirm", action="store_true", help="Confirma custo e escrita no schema de teste")
    args = parser.parse_args()
    if args.command == "ingest-cloud":
        if not args.confirm:
            parser.error("Ingestão cloud altera o schema de laboratório. Use --confirm após revisar o runbook.")
        from .cloud import make_cloud
        print(f"Chunks inseridos/atualizados: {make_cloud().index.ingest()}")
    elif args.command == "evaluate":
        result = evaluate(path=args.questions)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n",
                               encoding="utf-8")
        print(json.dumps({k: v for k, v in result.items() if k != "rows"}, ensure_ascii=False, indent=2))
    else:
        if args.mode == "oci":
            from .cloud import make_cloud
            service = make_cloud(trace_path=args.trace)
        else:
            service = Copilot.local(trace_path=args.trace)
        print(json.dumps(service.ask(args.question, args.top_k), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
