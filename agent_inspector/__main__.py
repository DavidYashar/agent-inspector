"""Command line entry point for the first inspector slice."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .dsh import build_dsh_trace
from .models import Finding, RunTrace
from .validate import validate_finding_evidence


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m agent_inspector")
    sub = parser.add_subparsers(dest="command", required=True)

    slice_parser = sub.add_parser("slice-dsh", help="normalize a DeepSeek Harness v4 session seq range")
    slice_parser.add_argument("--session", required=True, type=Path)
    slice_parser.add_argument("--from-seq", required=True, type=int)
    slice_parser.add_argument("--to-seq", required=True, type=int)
    slice_parser.add_argument("--out", required=True, type=Path)
    slice_parser.add_argument("--trace-id")
    slice_parser.add_argument("--include-reasoning", action="store_true")
    slice_parser.add_argument("--max-tool-result-chars", type=int)

    validate_parser = sub.add_parser("validate-finding", help="check all citations against a normalized trace")
    validate_parser.add_argument("--trace", required=True, type=Path)
    validate_parser.add_argument("--finding", required=True, type=Path)

    args = parser.parse_args(argv)
    if args.command == "slice-dsh":
        trace = build_dsh_trace(
            args.session, args.from_seq, args.to_seq,
            trace_id=args.trace_id, include_reasoning=args.include_reasoning,
            max_tool_result_chars=args.max_tool_result_chars,
        )
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(trace.model_dump_json(), encoding="utf-8")
        print(json.dumps({
            "trace_id": trace.id, "events": len(trace.events),
            "raw_events_in_range": trace.coverage.raw_events_in_range,
            "out": str(args.out),
        }))
        return 0
    if args.command == "validate-finding":
        trace = RunTrace.model_validate_json(args.trace.read_text(encoding="utf-8"))
        finding = Finding.model_validate_json(args.finding.read_text(encoding="utf-8"))
        validate_finding_evidence(finding, trace)
        print(json.dumps({"valid": True, "evidence_refs": len(finding.evidence)}))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
