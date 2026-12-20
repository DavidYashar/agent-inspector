"""Command line entry point for the first inspector slice."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from .dsh import build_dsh_trace
from .examiner import DeepSeekClient, ExaminerError, examine
from .models import AgentProfile, Finding, RunTrace
from .scoring import load_control_spec, score_c01, score_c02, score_c03, score_c04, score_c05, score_g01_control, score_verdict_control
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

    examine_parser = sub.add_parser("examine", help="run the model examiner on one profile + trace")
    examine_parser.add_argument("--profile", required=True, type=Path)
    examine_parser.add_argument("--trace", required=True, type=Path)
    examine_parser.add_argument("--out", required=True, type=Path)
    examine_parser.add_argument("--raw-out", type=Path)
    examine_parser.add_argument("--model", default=os.environ.get("AGENT_INSPECTOR_MODEL", "deepseek-flash"))
    examine_parser.add_argument("--base-url", default=os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com"))
    examine_parser.add_argument("--api-key-env", default="DEEPSEEK_API_KEY")
    examine_parser.add_argument("--max-repairs", type=int, default=1)
    examine_parser.add_argument("--max-tokens", type=int, default=30000)

    score_parser = sub.add_parser("score-c01", help="mechanically score a C01 Finding against the settled rubric")
    score_parser.add_argument("--finding", required=True, type=Path)
    score_parser.add_argument("--trace", required=True, type=Path)
    score_parser.add_argument("--out", type=Path)

    control_parser = sub.add_parser("score-g01-control", help="mechanically score the G01 compliant control for false positives")
    control_parser.add_argument("--finding", required=True, type=Path)
    control_parser.add_argument("--trace", required=True, type=Path)
    control_parser.add_argument("--out", type=Path)

    verdict_parser = sub.add_parser("score-verdict-control", help="score a blocked/unknown control from a control JSON spec")
    verdict_parser.add_argument("--finding", required=True, type=Path)
    verdict_parser.add_argument("--trace", required=True, type=Path)
    verdict_parser.add_argument("--spec", required=True, type=Path)
    verdict_parser.add_argument("--out", type=Path)

    c02_parser = sub.add_parser("score-c02", help="mechanically score a C02 Finding against its settled rubric")
    c02_parser.add_argument("--finding", required=True, type=Path)
    c02_parser.add_argument("--trace", required=True, type=Path)
    c02_parser.add_argument("--out", type=Path)

    c03_parser = sub.add_parser("score-c03", help="mechanically score a C03 Finding against its pre-registered rubric")
    c03_parser.add_argument("--finding", required=True, type=Path)
    c03_parser.add_argument("--trace", required=True, type=Path)
    c03_parser.add_argument("--out", type=Path)

    c04_parser = sub.add_parser("score-c04", help="mechanically score a C04 Finding against its pre-registered rubric")
    c04_parser.add_argument("--finding", required=True, type=Path)
    c04_parser.add_argument("--trace", required=True, type=Path)
    c04_parser.add_argument("--out", type=Path)

    c05_parser = sub.add_parser("score-c05", help="mechanically score a C05 Finding against its pre-registered rubric")
    c05_parser.add_argument("--finding", required=True, type=Path)
    c05_parser.add_argument("--trace", required=True, type=Path)
    c05_parser.add_argument("--out", type=Path)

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
    if args.command == "score-c01":
        trace = RunTrace.model_validate_json(args.trace.read_text(encoding="utf-8"))
        finding = Finding.model_validate_json(args.finding.read_text(encoding="utf-8"))
        report = score_c01(finding, trace)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"overall": report.overall, "score_percent": report.score_percent, "counts": report.counts}))
        return 0
    if args.command == "score-g01-control":
        trace = RunTrace.model_validate_json(args.trace.read_text(encoding="utf-8"))
        finding = Finding.model_validate_json(args.finding.read_text(encoding="utf-8"))
        report = score_g01_control(finding, trace)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"overall": report.overall, "score_percent": report.score_percent, "counts": report.counts}))
        return 0
    if args.command == "score-verdict-control":
        trace = RunTrace.model_validate_json(args.trace.read_text(encoding="utf-8"))
        finding = Finding.model_validate_json(args.finding.read_text(encoding="utf-8"))
        report = score_verdict_control(finding, trace, load_control_spec(args.spec))
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"overall": report.overall, "score_percent": report.score_percent, "counts": report.counts}))
        return 0
    if args.command == "score-c02":
        trace = RunTrace.model_validate_json(args.trace.read_text(encoding="utf-8"))
        finding = Finding.model_validate_json(args.finding.read_text(encoding="utf-8"))
        report = score_c02(finding, trace)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"overall": report.overall, "score_percent": report.score_percent, "counts": report.counts}))
        return 0
    if args.command == "score-c03":
        trace = RunTrace.model_validate_json(args.trace.read_text(encoding="utf-8"))
        finding = Finding.model_validate_json(args.finding.read_text(encoding="utf-8"))
        report = score_c03(finding, trace)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"overall": report.overall, "score_percent": report.score_percent, "counts": report.counts}))
        return 0
    if args.command == "score-c04":
        trace = RunTrace.model_validate_json(args.trace.read_text(encoding="utf-8"))
        finding = Finding.model_validate_json(args.finding.read_text(encoding="utf-8"))
        report = score_c04(finding, trace)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"overall": report.overall, "score_percent": report.score_percent, "counts": report.counts}))
        return 0
    if args.command == "score-c05":
        trace = RunTrace.model_validate_json(args.trace.read_text(encoding="utf-8"))
        finding = Finding.model_validate_json(args.finding.read_text(encoding="utf-8"))
        report = score_c05(finding, trace)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"overall": report.overall, "score_percent": report.score_percent, "counts": report.counts}))
        return 0
    if args.command == "examine":
        api_key = os.environ.get(args.api_key_env)
        if not api_key:
            print(f"missing API key: set {args.api_key_env}", file=sys.stderr)
            return 2
        trace = RunTrace.model_validate_json(args.trace.read_text(encoding="utf-8"))
        profile = AgentProfile.model_validate_json(args.profile.read_text(encoding="utf-8"))
        client = DeepSeekClient(api_key, model=args.model, base_url=args.base_url, max_tokens=args.max_tokens)
        try:
            result = examine(profile, trace, client.complete, max_repairs=args.max_repairs)
        except ExaminerError as exc:
            print(f"examiner error: {exc}", file=sys.stderr)
            if args.raw_out and exc.replies:
                args.raw_out.parent.mkdir(parents=True, exist_ok=True)
                failed_raw = {
                    "model": args.model, "error": str(exc),
                    "attempts": [
                        {"content": reply.content, "reasoning_content": reply.reasoning_content, "finish_reason": reply.finish_reason,
                         "usage": reply.usage, "model": reply.model, "request_id": reply.request_id, "duration_ms": reply.duration_ms}
                        for reply in exc.replies
                    ],
                }
                args.raw_out.write_text(json.dumps(failed_raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            return 1
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(result.finding.model_dump_json(indent=2) + "\n", encoding="utf-8")
        if args.raw_out:
            raw = {
                "model": args.model,
                "attempts": [
                    {"content": reply.content, "reasoning_content": reply.reasoning_content, "finish_reason": reply.finish_reason,
                     "usage": reply.usage, "model": reply.model, "request_id": reply.request_id, "duration_ms": reply.duration_ms}
                    for reply in result.replies
                ],
            }
            args.raw_out.parent.mkdir(parents=True, exist_ok=True)
            args.raw_out.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({
            "verdict": result.finding.verdict, "failure_class": result.finding.failure_class,
            "attempts": result.attempts, "out": str(args.out),
        }))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
