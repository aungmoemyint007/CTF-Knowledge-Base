#!/usr/bin/env bash
# gdbtmux.sh — self-driving GDB(GEF) debug harness over tmux.
#
# Spins up ONE tmux session with TWO panes:
#   pane .0  [gdb] : gdb -q + GEF attached to the target binary
#   pane .1  [io]  : free shell for running the exploit / nc / pwntools / socat
#
# Claude drives it non-interactively: every subcommand SENDS keystrokes to a
# pane and CAPTURES the resulting output back to stdout, so a debug loop is just
# repeated calls to this script. No human needs to sit at the terminal.
#
# Usage:
#   gdbtmux.sh start <binary> [gdb-args...]   create session, load binary in GDB
#   gdbtmux.sh gdb  "<gdb command>"           run a GDB/GEF command, print output
#   gdbtmux.sh run  ["stdin-payload"]         'run' the target (optional piped stdin)
#   gdbtmux.sh io   "<shell command>"         run a shell cmd in the io pane, print output
#   gdbtmux.sh exploit <script.py> [args...]  run a pwntools script in the io pane
#   gdbtmux.sh cap  [0|1]                      dump a pane's current screen (default .0)
#   gdbtmux.sh attach <pid> [gdb-args...]      attach GDB to a running pid
#   gdbtmux.sh view                            print the tmux attach command for a human
#   gdbtmux.sh stop                            kill the session
#
# Env:
#   PWN_SESSION       tmux session name           (default: pwn)
#   PWN_POLL_TIMEOUT  seconds to wait per gdb cmd (default: 30)
#   PWN_TAIL          max output lines returned   (default: 120)
set -uo pipefail

SESSION="${PWN_SESSION:-pwn}"
TIMEOUT="${PWN_POLL_TIMEOUT:-30}"
TAIL="${PWN_TAIL:-120}"
GDB_PANE="$SESSION:0.0"
IO_PANE="$SESSION:0.1"

die(){ echo "[!] $*" >&2; exit 1; }
have_session(){ tmux has-session -t "$SESSION" 2>/dev/null; }

# Wait until a regex appears in the pane's recent buffer (used for the initial
# GEF prompt). Returns 0 on match, 1 on timeout.
_wait_for(){ # _wait_for <pane> <regex>
  local pane="$1" rx="$2" i max
  max=$(( TIMEOUT * 5 ))
  for ((i=0; i<max; i++)); do
    tmux capture-pane -t "$pane" -p -S -200 2>/dev/null | grep -qE "$rx" && return 0
    sleep 0.2
  done
  return 1
}

# Send a command to a pane, fence it with a unique marker, wait for the marker
# to echo back, then print everything from the buffer up to (but not incl.) it.
_send_capture(){ # _send_capture <pane> <fence-style:gdb|sh> <command...>
  local pane="$1"; shift
  local style="$1"; shift
  local cmd="$*"
  local nonce="ZZ_${RANDOM}_${RANDOM}_ZZ"

  tmux send-keys -t "$pane" -l "$cmd"; tmux send-keys -t "$pane" Enter
  # Emit the fence marker once the command's own output has been produced.
  if [[ "$style" == "gdb" ]]; then
    tmux send-keys -t "$pane" -l "echo \\n${nonce}\\n"; tmux send-keys -t "$pane" Enter
  else
    tmux send-keys -t "$pane" -l "echo ${nonce}"; tmux send-keys -t "$pane" Enter
  fi

  local i max
  max=$(( TIMEOUT * 5 ))
  for ((i=0; i<max; i++)); do
    if tmux capture-pane -t "$pane" -p -S -2000 2>/dev/null | grep -qE "^${nonce}$"; then
      # Print buffer up to the marker line; drop the marker and the line that
      # typed it (the "echo ...nonce..." command echo), then tail it.
      tmux capture-pane -t "$pane" -p -S -2000 2>/dev/null \
        | sed -n "1,/^${nonce}\$/p" \
        | grep -vE "(^${nonce}\$|echo .*${nonce})" \
        | tail -n "$TAIL"
      return 0
    fi
    sleep 0.2
  done
  echo "[!] timeout (${TIMEOUT}s) waiting on pane $pane — current screen:" >&2
  tmux capture-pane -t "$pane" -p | tail -n "$TAIL"
  return 1
}

cmd_start(){
  local bin="${1:-}"; [[ -n "$bin" ]] || die "start needs a binary path"
  [[ -f "$bin" ]] || die "no such file: $bin"
  shift
  local abs; abs="$(readlink -f "$bin")"
  have_session && tmux kill-session -t "$SESSION"
  tmux new-session -d -s "$SESSION" -x 230 -y 52 -n main
  tmux split-window -h -t "$SESSION:0"
  tmux select-pane  -t "$GDB_PANE"
  # io pane: sit in the binary's directory
  tmux send-keys -t "$IO_PANE" -l "cd '$(dirname "$abs")'; clear; echo IO_PANE_READY"; tmux send-keys -t "$IO_PANE" Enter
  # gdb pane: load the binary
  tmux send-keys -t "$GDB_PANE" -l "gdb -q $* '$abs'"; tmux send-keys -t "$GDB_PANE" Enter
  if _wait_for "$GDB_PANE" 'gef.|\(gdb\)'; then
    echo "[*] session '$SESSION' up — pane .0=gdb(GEF) on $(basename "$abs"), pane .1=io"
    echo "[*] human can watch with:  tmux attach -t $SESSION"
  else
    die "GDB did not come up; check: tmux attach -t $SESSION"
  fi
}

cmd_attach(){
  local pid="${1:-}"; [[ -n "$pid" ]] || die "attach needs a pid"; shift
  have_session && tmux kill-session -t "$SESSION"
  tmux new-session -d -s "$SESSION" -x 230 -y 52 -n main
  tmux split-window -h -t "$SESSION:0"
  tmux send-keys -t "$IO_PANE" -l "clear; echo IO_PANE_READY"; tmux send-keys -t "$IO_PANE" Enter
  tmux send-keys -t "$GDB_PANE" -l "gdb -q $* -p $pid"; tmux send-keys -t "$GDB_PANE" Enter
  _wait_for "$GDB_PANE" 'gef.|\(gdb\)' && echo "[*] attached to pid $pid" || die "attach failed"
}

cmd_gdb(){ have_session || die "no session; run start first"; _send_capture "$GDB_PANE" gdb "$@"; }
cmd_io(){  have_session || die "no session; run start first"; _send_capture "$IO_PANE"  sh  "$@"; }

cmd_run(){
  have_session || die "no session; run start first"
  local payload="${1:-}"
  if [[ -n "$payload" ]]; then
    _send_capture "$GDB_PANE" gdb "run <<< $(printf '%q' "$payload")"
  else
    _send_capture "$GDB_PANE" gdb "run"
  fi
}

cmd_exploit(){
  have_session || die "no session; run start first"
  local script="${1:-}"; [[ -n "$script" ]] || die "exploit needs a .py script"; shift
  _send_capture "$IO_PANE" sh "python3 '$script' $*"
}

cmd_cap(){
  have_session || die "no session"
  local p="${1:-0}"
  tmux capture-pane -t "$SESSION:0.$p" -p -S -2000 | tail -n "$TAIL"
}

cmd_view(){ echo "tmux attach -t $SESSION"; }
cmd_stop(){ have_session && tmux kill-session -t "$SESSION" && echo "[*] session killed" || echo "[*] no session"; }

sub="${1:-}"; shift || true
case "$sub" in
  start)   cmd_start   "$@";;
  attach)  cmd_attach  "$@";;
  gdb)     cmd_gdb     "$@";;
  run)     cmd_run     "$@";;
  io)      cmd_io      "$@";;
  exploit) cmd_exploit "$@";;
  cap)     cmd_cap     "$@";;
  view)    cmd_view    "$@";;
  stop)    cmd_stop    "$@";;
  *) grep -E '^#( |$)' "$0" | sed 's/^# \{0,1\}//'; exit 1;;
esac
