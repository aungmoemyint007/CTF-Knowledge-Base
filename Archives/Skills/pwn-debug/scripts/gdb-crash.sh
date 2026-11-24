#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "usage: $0 <binary> [stdin-file|-] [-- program-args...]" >&2
  exit 2
}

[[ $# -ge 1 ]] || usage
binary=$1
shift

stdin_file=/dev/null
if [[ $# -gt 0 && $1 != -- ]]; then
  stdin_file=$1
  shift
fi
if [[ $# -gt 0 && $1 == -- ]]; then
  shift
fi

[[ -f $binary ]] || { echo "binary not found: $binary" >&2; exit 2; }
if [[ $stdin_file != - && ! -f $stdin_file ]]; then
  echo "stdin file not found: $stdin_file" >&2
  exit 2
fi
command -v gdb >/dev/null || { echo "gdb is required" >&2; exit 127; }

gdb_args=(
  -q -nx -batch
  -ex 'set pagination off'
  -ex 'set confirm off'
  -ex 'set disassembly-flavor intel'
  -ex 'handle SIGALRM nostop noprint pass'
  -ex 'run'
  -ex 'printf "\n=== STOP ===\n"'
  -ex 'info program'
  -ex 'printf "\n=== REGISTERS ===\n"'
  -ex 'info registers'
  -ex 'printf "\n=== BACKTRACE ===\n"'
  -ex 'backtrace'
  -ex 'printf "\n=== INSTRUCTIONS ===\n"'
  -ex 'x/16i $pc-16'
  -ex 'printf "\n=== STACK ===\n"'
  -ex 'x/32gx $sp'
  -ex 'printf "\n=== MAPPINGS ===\n"'
  -ex 'info proc mappings'
  --args "$binary" "$@"
)

if [[ $stdin_file == - ]]; then
  exec gdb "${gdb_args[@]}"
else
  exec gdb "${gdb_args[@]}" < "$stdin_file"
fi
