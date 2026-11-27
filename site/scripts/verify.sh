#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tests/validate_content.py
python3 tests/check_fonts.py
for f in static/js/*.js; do node --check "$f"; done
hugo version
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
hugo --environment production --destination "$work/production" --cleanDestinationDir
python3 tests/check_output.py "$work/production"
python3 tests/release_checks.py "$work/production" production
if [[ "${W02_BROWSER:-0}" == 1 ]]; then python3 tests/browser_http.py "$work/production" production; fi
python3 tests/integration.py
