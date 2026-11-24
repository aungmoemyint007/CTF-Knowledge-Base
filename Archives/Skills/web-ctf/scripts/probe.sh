#!/usr/bin/env bash
# web-ctf one-shot recon. Usage: probe.sh https://target.chals.io
# Fingerprints the stack and sweeps for free wins (LEAKED class) before you fuzz.
set -u
BASE="${1:?usage: probe.sh <url>}"
BASE="${BASE%/}"
CURL=(curl -sk --max-time 12)

hr(){ printf '\n=== %s ===\n' "$1"; }

hr "Response headers (stack fingerprint)"
"${CURL[@]}" -D - -o /dev/null "$BASE/" | sed 's/\r$//'
echo "hint: Werkzeug->Flask/Python(Jinja2,sqlite)  PHP->wrappers/juggling  Express->NoSQLi/protopollution"

hr "Allowed methods (OPTIONS)"
"${CURL[@]}" -X OPTIONS -D - -o /dev/null "$BASE/" | grep -i '^allow' || echo "(no Allow header)"

hr "robots.txt"
"${CURL[@]}" "$BASE/robots.txt" | head -20

hr "Leak-file sweep (status  path)"
paths=(
  .git/config .git/HEAD .svn/entries .hg/store
  app.py main.py server.py wsgi.py config.py settings.py
  index.php config.php .env .env.local
  source source.zip backup.zip site.tar.gz
  app.js server.js package.json
  index.php.bak app.py.bak index.html~ .index.php.swp
  main.js.map app.js.map bundle.js.map
  flag flag.txt /flag /admin /debug /console
  robots.txt sitemap.xml .well-known/security.txt
)
for p in "${paths[@]}"; do
  code=$("${CURL[@]}" -o /dev/null -w '%{http_code}' "$BASE/${p#/}")
  # only surface interesting (non-404) results
  [ "$code" != "404" ] && printf '  %s  /%s\n' "$code" "${p#/}"
done
echo "(only non-404 shown; 200/301/302/403 on a source/git/backup path = investigate)"

hr "HTML comments & flag-ish strings on /"
"${CURL[@]}" "$BASE/" | grep -aoE '<!--.*-->|(bronco|flag|ctf|[A-Za-z0-9_]+)\{[^}]{2,}\}' | head -20 || true

echo
echo "next: map every input (params/JSON/headers/cookies) and run differential probes -> playbooks/methodology.md"
