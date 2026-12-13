#!/bin/sh
# The pmosh plugin's hook: ring the terminal bell of the tmux pane this Claude Code runs in.
#
# Claude Code runs it on Stop (the turn ended), on PermissionRequest (it is about to ask you something) and on the
# Notification types idle_prompt, elicitation_dialog and elicitation_url_dialog (it waits for you). A hook has no
# terminal of its own, so it prints one JSON object whose "terminalSequence" is a bare BEL, and Claude Code writes
# that byte to its own terminal, which inside tmux is its pane. tmux passes it on in the pane's output; the pmosh app
# turns the tab's number amber when that tab is not the one on screen.
#
# Outside tmux it prints nothing, so nothing rings. It reads and ignores the hook's input, and always exits 0.
cat > /dev/null
[ -n "${TMUX:-}" ] || exit 0
printf '%s\n' '{"terminalSequence":"\u0007"}'
exit 0
