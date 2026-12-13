# The amber tab number, and how the plugin makes it exact

pmosh draws a row of tab numbers. When a tab that is not on screen wants you, its number turns amber, and a tap on the tab count goes to the next amber tab after the one on screen, in the order of the row, going round from the last tab to the first. The mark stays until that tab comes on screen, the tab is closed, or the marks are turned off. The tab on screen is never marked. Settings › Behavior › **Mark tabs that are waiting** turns the marks off; it is on when you install the app.

## What marks a tab

The app reads each tab's output, and these mark it:

1. **The rule that needs no setup:** the program in the tab has printed for 2 seconds or more and then stopped for 3. An agent redraws while it works and stops when it finishes or asks you something. The seconds are seconds that the app ran, so time iOS kept the app stopped does not count.
2. **The terminal bell:** a BEL byte on its own.
3. **A desktop-notification escape:** OSC 9, OSC 777 with `notify`, or OSC 99, also inside tmux's passthrough.
4. **A program-status escape:** OSC 7501 leaving the `working` state for a state other than `clear`, after at least one second.

While pmosh is in the background or its connection is gone, tmux keeps a bell for it: pmosh adds an entry to each session's `alert-bell` hook that stores the time in the session option `@pmosh_wants`, and reads it back when it attaches again. A bell that rang while you were away marks the tab when you come back.

pmosh shows no alert while the phone is locked, and it sends no push notifications. `pmosh-alert`, a program for your server in this repository, sends one from the server instead: [Alerts on the lock screen](alerts-on-the-lock-screen.md).

## Why the plugin

In a test of Claude Code 2.1.260 under tmux on 2026-12-13, with its notification settings at their defaults, Claude Code wrote no terminal bell at the end of a turn, at a permission prompt, or in the 75 seconds after a turn, so pmosh had only the 2-second and 3-second rule to go by. That rule marks a tab 3 seconds after Claude Code stops printing, and a turn with less than 2 seconds of output is not marked by it.

The plugin rings the bell on these events of Claude Code, so the mark comes when the bell arrives:

| Claude Code's event | When it fires | In the test of 2026-12-13 (Claude Code 2.1.260, tmux 3.4) |
|---|---|---|
| `Stop` | Claude Code has finished responding (not after you interrupt it) | one bell at the end of each of two turns |
| `PermissionRequest` | Claude Code is about to ask you for permission to use a tool | one bell when the permission prompt came up |
| `Notification`, type `idle_prompt` | about 60 seconds after a reply, if you have not typed since | one bell 60 seconds after the turn |
| `Notification`, types `elicitation_dialog` and `elicitation_url_dialog` | an MCP server asks you to fill in a form or to open an address, and you have not typed for about six seconds | not tested |

## How it rings

A hook has no terminal of its own. The plugin's hook prints one line of JSON, `{"terminalSequence":"\u0007"}`, and Claude Code writes that BEL to its own terminal, which inside tmux is its own pane. No other pane gets it. tmux passes the byte to pmosh in that pane's output, and runs the session's `alert-bell` hook. Outside tmux the hook prints nothing, so nothing rings.

Claude Code writes such a sequence only in an interactive session: in the same test, a turn run with `claude -p` ran the hook, and no bell came. Other terminals that are attached to the same tmux session get the bell too, as tmux handles any bell (see `bell-action` and `visual-bell` in `man tmux`).

Install it in a Claude Code session (version 2.1.275 or later):

```
/plugin install pmosh --marketplace pmosh-app/pmosh
```

Turn it off with `claude plugin disable pmosh@pmosh`, or remove it with `claude plugin uninstall pmosh@pmosh`. The hook's own text is [hooks/bell.sh](../hooks/bell.sh), and the events are in [hooks/hooks.json](../hooks/hooks.json).

## Other agents

An agent that rings the bell, or sends one of the escapes above, when it finishes gets its tab marked the same way. [Codex and other agents](codex-and-other-agents.md) has more.
