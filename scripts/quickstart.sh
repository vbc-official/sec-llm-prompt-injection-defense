#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="163"
SKILL_SLUG="sec-llm-prompt-injection-defense"
REPO_URL="https://github.com/vbc-official/sec-llm-prompt-injection-defense.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Agent Architecture & Tools" "List of LLM tools/functions, APIs, and whether they read or mutate state."
  printf '  - %s: %s\n' "Untrusted Data Sources" "RAG document sources, user inputs, web scrapers, or third-party webhooks."
  printf '  - %s: %s\n' "Sensitive Assets" "Confidential data, PII, system prompts, or external side effects (emails, payments, writes)."
  printf '  - %s: %s\n' "User & Tenant Model" "How user permissions map to retrieved documents and allowed tool actions."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Tool-permission matrix classifying tools as Read-Only, Scoped-Write, or Human-Approved."
  printf '%s\n' "2. [ ] Tenant-filtered RAG retrieval pipeline with ingestion sanitization."
  printf '%s\n' "3. [ ] Markdown/output sanitizer blocking external image/URL exfiltration."
  printf '%s\n' "4. [ ] Adversarial prompt-injection test suite integrated into CI."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
