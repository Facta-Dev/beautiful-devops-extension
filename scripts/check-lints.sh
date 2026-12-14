#!/usr/bin/env bash
# Prove the policy pack fires: every rule in lints/engine.py must report on
# its failing fixture and stay silent on its passing fixture. The same engine
# backs scripts/check-examples.py, which validates the YAML example blocks in
# the README, the skills, and examples/. Every rule maps 1:1 to a play
# section of PLAYBOOK_DEVOPS_CHROME_EXTENSION.md and can be ported to a CI
# gate or the stores' own lint tooling; the Python harness is the gate that
# proves the rules fire.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if ! command -v python3 >/dev/null 2>&1; then
  echo "check-lints: python3 not found on PATH" >&2
  exit 1
fi

exec python3 "$ROOT/lints/engine.py" --selftest
