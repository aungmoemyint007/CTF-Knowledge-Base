"""Run against an inspected, unpacked stage repository."""
import re
import subprocess
import sys

def git(*args):
    return subprocess.check_output(["git", "-C", sys.argv[1], *args])

report = git("fsck", "--full", "--no-reflogs", "--unreachable")
hits = []
for oid in re.findall(rb"^unreachable commit ([0-9a-f]+)$", report, re.M):
    ref = oid.decode() + ":event_scoreboard.txt"
    if not git("ls-tree", oid.decode(), "--", "event_scoreboard.txt"):
        continue
    data = git("cat-file", "blob", ref)
    digest = subprocess.check_output(["git", "hash-object", "--stdin"], input=data)
    if digest.strip() != git("rev-parse", ref).strip():
        raise ValueError("Blob hash mismatch")
    hits.extend(re.findall(rb"admin note: (HVM\{[0-9a-f]{24}\})", data))
if len(hits) != 1:
    sys.exit("Expected exactly one labeled token")
print(hits[0].decode())
