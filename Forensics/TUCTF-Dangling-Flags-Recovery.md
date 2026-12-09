# TUCTF 2026 — Dangling Flags (recovered notes)
Source: prior-session notes; original challenge materials unavailable during this audit. Two conflicting descriptions exist under this challenge name; do not conflate them.

- Git recovery note: inspect `git log --all --oneline`, `git fsck --full --no-reflogs`, and `git show 80fe9e7` in an isolated challenge repository. The note reports a flag in a dangling commit message; exact flag and original commit not recovered in this audit. Platform acceptance unknown.
- Separate prior recollection describes a PNG disguised as JPEG, repaired by restoring the eight-byte PNG signature (89 50 4E 47 0D 0A 1A 0A), checking IHDR/IDAT/IEND, and reports a flag. Attribution to this challenge is uncertain. Do not promote it to a confirmed entry without original artifact or challenge ID.

Reusable techniques: distinguish filesystem and Git object reachability; --no-reflogs can expose commits not reachable from refs; inspect object content without checkout. For damaged images, compare signatures and chunk structure, repair only a working copy and validate format. Neither method independently reproduced here.
