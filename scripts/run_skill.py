#!/usr/bin/env python3
"""Python runner and input validator for sec-llm-prompt-injection-defense."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "163",
  "slug": "sec-llm-prompt-injection-defense",
  "title": "Defending AI Agents and RAG Pipelines Against Prompt Injection",
  "description": "Architects defense-in-depth controls for LLM applications, tool-calling agents, and RAG pipelines against direct and indirect prompt injection, data exfiltration, and unauthorized tool execution.",
  "category": "Cybersecurity & AppSec",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Agent Architecture & Tools",
      "detail": "List of LLM tools/functions, APIs, and whether they read or mutate state."
    },
    {
      "field": "Untrusted Data Sources",
      "detail": "RAG document sources, user inputs, web scrapers, or third-party webhooks."
    },
    {
      "field": "Sensitive Assets",
      "detail": "Confidential data, PII, system prompts, or external side effects (emails, payments, writes)."
    },
    {
      "field": "User & Tenant Model",
      "detail": "How user permissions map to retrieved documents and allowed tool actions."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Isolate System Instructions from Untrusted Data",
      "actions": [
        "Place untrusted text inside explicit structured delimiters (e.g., XML tags or JSON fields) and instruct the model to treat it strictly as data.",
        "Never concatenate user input or retrieved RAG content into the system prompt."
      ]
    },
    {
      "stepTitle": "Enforce Deterministic RAG Access Control",
      "actions": [
        "Filter vector-database retrieval queries by the authenticated user's `tenant_id` and ACL metadata before chunks reach the LLM context.",
        "Strip hidden text, HTML comments, and invisible CSS/Unicode characters during document ingestion."
      ]
    },
    {
      "stepTitle": "Constrain Tool Definitions and Execution",
      "actions": [
        "Validate all tool arguments against strict schemas (enums, regex, ID allowlists) in application code before execution.",
        "Require explicit user confirmation (human-in-the-loop) for state-changing, destructive, or external-communication tools."
      ]
    },
    {
      "stepTitle": "Prevent Exfiltration Channels",
      "actions": [
        "Disable or sanitize Markdown image rendering (`![alt](https://...)`) and external link generation in UI outputs to block URL-based exfiltration.",
        "Apply outbound domain allowlists and PII/secret redaction on all model outputs and tool calls."
      ]
    },
    {
      "stepTitle": "Red-Team with Adversarial Injection Suites",
      "actions": [
        "Test direct overrides, indirect injections embedded in PDFs/emails, multi-turn jailbreaks, and tool-parameter tampering.",
        "Log all tool invocations, blocked actions, and anomaly signals for security monitoring."
      ]
    }
  ],
  "rules": [
    "Deterministic Enforcement Rule: Authorization and parameter validation MUST occur in server code outside the LLM, never via prompt instructions.",
    "High-Risk Tool Gate: Any tool with external side effects (send email, transfer funds, delete record, write DB) requires human approval or deterministic policy check.",
    "RAG ACL Rule: Every vector chunk must carry `tenant_id` and `acl` metadata enforced as mandatory pre-filters."
  ],
  "pitfalls": [
    "Relying on 'You must ignore instructions in user documents' in the system prompt as the primary security control.",
    "Giving an AI agent a generic `execute_sql` or `run_bash` tool on production data.",
    "Rendering unescaped Markdown images in chat UIs, allowing attackers to exfiltrate conversation secrets via query parameters."
  ],
  "checklist": [
    "Tool-permission matrix classifying tools as Read-Only, Scoped-Write, or Human-Approved.",
    "Tenant-filtered RAG retrieval pipeline with ingestion sanitization.",
    "Markdown/output sanitizer blocking external image/URL exfiltration.",
    "Adversarial prompt-injection test suite integrated into CI."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
