#!/usr/bin/env bash
# Project-local install for the trading brain. Safe to re-run.
#
# What it does:
#   1. creates trader/ and trader/state/ if missing
#   2. links the 11 trader-* skill folders from the repository root into
#      .claude/skills/ (symlinks; copies if the filesystem refuses links)
#   3. copies config/trader.config.template.json to trader/config.json ONLY if
#      that file does not exist (never overwrites your config or data)
#
# What it never does: delete anything, overwrite an existing file, touch a
# broker, read or write credentials, or place an order.
set -eu

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"          # trading-system/
REPO="$(cd "$ROOT/.." && pwd)"          # the day-trader-skill repository root

SKILLS="trader-scanner trader-news trader-entry trader-exit trader-timemachine trader-risk trader-budget trader-broker trader-alerts trader-analyst trader-pelosi"

command -v python3 >/dev/null 2>&1 || { echo "python3 is required (3.8 or newer)"; exit 1; }
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' || { echo "Python 3.8 or newer is required"; exit 1; }

mkdir -p "$ROOT/trader/state" "$ROOT/.claude/skills"

for s in $SKILLS; do
  if [ ! -f "$REPO/$s/SKILL.md" ]; then
    echo "missing skill folder: $REPO/$s (is this inside the day-trader-skill repository?)"; exit 1
  fi
  dest="$ROOT/.claude/skills/$s"
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    echo "kept   .claude/skills/$s (already there)"
    continue
  fi
  if ln -s "../../../$s" "$dest" 2>/dev/null; then
    echo "linked .claude/skills/$s"
  else
    cp -R "$REPO/$s" "$dest"
    echo "copied .claude/skills/$s (links not available; to refresh after updating the repository, move that folder away and re-run)"
  fi
done

if [ -e "$ROOT/trader/config.json" ]; then
  echo "kept   trader/config.json (your file is never overwritten)"
else
  cp "$ROOT/config/trader.config.template.json" "$ROOT/trader/config.json"
  echo "created trader/config.json from the template: fill in every <<SET: ...>> with the user"
fi

echo
echo "Next: run  cd '$ROOT' && python3 scripts/preflight.py"
echo "Existing configuration is left unchanged; a new template defaults to paper trading. Setup placed no order and contacted no broker."
