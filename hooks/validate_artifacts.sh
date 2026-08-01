#!/usr/bin/env bash
# Gate: every .drawio touched in this change must pass the validator.
set -euo pipefail
fail=0
for f in "$@"; do
  case "$f" in
    *.drawio)
      python3 "$(dirname "$0")/../skills/drawio-architect/scripts/validate_drawio.py" "$f" || fail=1 ;;
  esac
done
exit $fail
