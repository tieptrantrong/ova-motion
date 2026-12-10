#!/usr/bin/env bash
# Ova Motion Stop hook: "not done without proof". When the agent is about to finish, run
# `egg lint` on the .eggproj projects changed in the last hour under the project folder. Errors
# (broken structure, illegible text...) send the agent back to fix them, at most three times a
# session; warnings and notes never block (they are matters of taste the agent reports).
set -u
input=$(cat)
command -v egg >/dev/null 2>&1 || exit 0
root=${CLAUDE_PROJECT_DIR:-$PWD}
session=$(printf '%s' "$input" | sed -n 's/.*"session_id"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n 1)
count_file="${TMPDIR:-/tmp}/ova-motion-stop-${session:-none}"
count=$(cat "$count_file" 2>/dev/null || echo 0)
if [ "$count" -ge 3 ]; then
  exit 0
fi
files=$(find "$root" -name '*.eggproj' -mmin -60 -not -path '*/target/*' -not -path '*/node_modules/*' -not -path '*/.git/*' 2>/dev/null | head -n 5)
[ -n "$files" ] || exit 0
report=""
while IFS= read -r f; do
  out=$(egg lint "$f" 2>&1)
  if [ $? -ne 0 ]; then
    report="$report
== $f
$(printf '%s\n' "$out" | grep -E "error|ERROR|Error" | head -n 15)"
  fi
done <<< "$files"
if [ -z "$report" ]; then
  rm -f "$count_file"
  exit 0
fi
echo $((count + 1)) > "$count_file"
{
  echo "Ova Motion: these projects still have errors. Fix them (egg_lint_drawing, egg_lint_motion, egg_validate), render again, then finish; or say why an error stays."
  printf '%s\n' "$report"
} >&2
exit 2
