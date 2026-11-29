#!/bin/sh
# Build, check and publish dist/ to gh-pages. Run from this directory.
set -e
python3 build.py && python3 check.py
git add -A && (git commit -qm "Update site" || true) && git push -q origin main
TMP=$(mktemp -d "${TMPDIR:-/Volumes/AI-Storage/临时/claude-work}/lbl-pub.XXXX")
cp -R dist/. "$TMP/" && cd "$TMP" && git init -q -b gh-pages && git add -A && git commit -qm "Publish $(date -u +%FT%TZ)" && git push -qf "$(cd - >/dev/null; git remote get-url origin)" gh-pages
rm -rf "$TMP"
