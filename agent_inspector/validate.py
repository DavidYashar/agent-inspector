"""Cross-object checks for findings and trace evidence."""

from __future__ import annotations

import json

from .models import Finding, RunTrace, TraceEvent


class FindingValidationError(ValueError):
    """A finding cites something that is not in the trace."""


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield str(key)
            yield from _strings(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from _strings(item)
    elif value is not None:
        yield str(value)


def searchable_text(event: TraceEvent) -> str:
    """The text a cited quote may come from, including strings inside structured arguments."""
    parts = [event.text or "", event.reasoning or "", event.result or ""]
    if event.arguments is not None:
        parts.append(json.dumps(event.arguments, ensure_ascii=False, sort_keys=True))
        parts.extend(_strings(event.arguments))
    if event.metadata:
        parts.append(json.dumps(event.metadata, ensure_ascii=False, sort_keys=True))
        parts.extend(_strings(event.metadata))
    return "\n".join(parts)


def validate_finding_evidence(finding: Finding, trace: RunTrace) -> None:
    """Fail if a referenced event is absent or a quoted substring is not in it."""
    index = trace.event_index()
    errors: list[str] = []
    for i, ref in enumerate(finding.evidence):
        event = index.get(ref.event_id)
        if event is None:
            errors.append(f"evidence[{i}] cites missing event {ref.event_id}")
            continue
        if ref.quote is not None and ref.quote not in searchable_text(event):
            errors.append(f"evidence[{i}] quote does not occur in {ref.event_id}")
    if finding.first_divergence_event_id and finding.first_divergence_event_id not in index:
        errors.append(f"first divergence cites missing event {finding.first_divergence_event_id}")
    if errors:
        raise FindingValidationError("; ".join(errors))
