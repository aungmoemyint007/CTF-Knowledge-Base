# Resurrection Bug

[OpenPandora HVM handout](https://ctf.openpandora.tech/hvm/handout/resurrection-bug) · Forensics · 150 points. Private notes omit the token and handout.

ZIP SHA-256 `2c46f57adc9362cbf77fbf23bce9dc7d84d5d27f532a28d89d47c02e9a0e3737`

## Reproduce

In an isolated directory unpack both archives. Preserve hidden files and inspect Git configuration before running Git on supplied repositories.

```sh
unzip resurrection-bug.zip
unzip stage-golden.zip
git -C stage fsck --full --no-reflogs --unreachable
git -C stage ls-tree 172c73a
git -C stage grep HVM 172c73a
python /path/to/hvm_resurrection.py stage
```

## Evidence

The denial on main is a dead end. The event and postmortem commits share a parent. The event commit 172c73a is unreachable when reflogs are excluded. Its tree 6bdb1e5 links event_scoreboard.txt to blob 60b336a. Git grep and direct blob extraction agree on the admin note. Rehashing the bytes reproduces the linked object ID. Platform acceptance is unknown.

## Reuse

Deleting a branch removes a reference. Objects may survive until pruning. Preserve the original object database because a fresh clone may omit unreachable history. Avoid garbage collection. Inspect each candidate tree because unrelated abandoned commits can also appear. Substitute the discovered ID, filename and token pattern for other handouts.
