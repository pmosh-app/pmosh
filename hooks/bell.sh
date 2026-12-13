#!/bin/sh
# The pmosh plugin's hook: ring the terminal bell of the tmux pane this Claude Code runs in, and start pmosh-alert.
#
# Claude Code runs it on Stop (the turn ended), on PermissionRequest (it is about to ask you something) and on the
# Notification types idle_prompt, elicitation_dialog and elicitation_url_dialog (it waits for you). A hook has no
# terminal of its own, so it prints one JSON object whose "terminalSequence" is a bare BEL, and Claude Code writes
# that byte to its own terminal, which inside tmux is its pane. tmux passes it on in the pane's output; the pmosh app
# turns the tab's number amber when that tab is not the one on screen.
#
# Its argument is the event's kind for pmosh-alert, as hooks.json gives it: finished, permission or waits. A
# permission request for the tool AskUserQuestion is a question for you, so it goes as waits. When
# ~/.pmosh/alert.conf exists (pmosh-alert --setup writes it), the hook starts ../host/pmosh-alert --event KIND on its
# own, with none of its output, and returns at once; whether an alert goes to the phone is that program's rule
# (host/README.md). With no alert.conf nothing is started.
#
# Outside tmux it prints nothing, so nothing rings and nothing is started. It reads the hook's input only for the
# tool's name, and always exits 0.
input=$(cat)
[ -n "${TMUX:-}" ] || exit 0
printf '%s\n' '{"terminalSequence":"\u0007"}'
kind=${1:-}
case "$input" in
  *'"tool_name":"AskUserQuestion"'*|*'"tool_name": "AskUserQuestion"'*)
    if [ "$kind" = permission ]; then kind=waits; fi ;;
esac
if [ -n "$kind" ] && [ -f "${PMOSH_ALERT_DIR:-$HOME/.pmosh}/alert.conf" ]; then
  ( python3 "$(dirname "$0")/../host/pmosh-alert" --event "$kind" < /dev/null > /dev/null 2>&1 & )
fi
exit 0
