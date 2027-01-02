---
name: waiting-agents
description: Explain how the pmosh app on an iPhone or iPad marks a tab whose agent waits for the person, by the amber tab number, the rule of 2 seconds of output and 3 of quiet, and the terminal bell, and what makes the mark exact.
---

# How pmosh marks a tab whose agent waits

This skill is for explaining how the pmosh app marks a tab whose agent waits, and what makes the mark exact, and it runs nothing by itself.
Claude runs no command for it, installs nothing, changes no file or setting, sends nothing and opens no web address.
Each web address below is a page for the person to read.

## The amber number

pmosh draws a row of tab numbers.
When a tab that is not on screen wants the person, its number turns amber.
A tap on the tab count goes to the next amber tab after the one on screen, in the order of the row, going round from the last tab to the first.
The mark stays until that tab comes on screen, the tab is closed, or the marks are turned off.
The tab on screen is never marked.
The app's own switch for the marks is Settings › Behavior › Mark tabs that are waiting, and it starts on.

## What marks a tab

The app reads each tab's output, and these mark it:

1. The program in the tab has printed for 2 seconds or more and then stopped for 3. This rule needs no setup. The seconds are seconds that the app ran, so time when iOS kept the app stopped does not count.
2. The terminal bell: a BEL byte on its own.
3. A desktop-notification escape: OSC 9, OSC 777 with notify, or OSC 99, also inside tmux's passthrough.
4. A program-status escape: OSC 7501 leaving the working state for a state other than clear, after at least one second.

While pmosh is in the background or its connection is gone, tmux keeps a bell for it.
A bell that rang while the person was away marks the tab when they come back.

pmosh shows no alert while the phone is locked, and it sends no push notifications.

## Why a bell makes the mark exact

The first rule marks a tab 3 seconds after the agent stops printing, and a turn with less than 2 seconds of output is not marked by it.
A bell marks the tab when the bell arrives.

In a test of Claude Code 2.1.260 under tmux on 2026-12-13, Claude Code with its notification settings at their defaults wrote no terminal bell at the end of a turn, at a permission prompt, or in the 75 seconds after a turn.
So pmosh had only the first rule to go by.

## Claude Code's own setting for the bell

Claude Code has a setting for the terminal bell.
Its settings reference (https://code.claude.com/docs/en/settings-reference) says that this setting "Appears in `/config` as **Local notifications**", and says of its value `"terminal_bell"`:

> Claude Code rings the bell character in any terminal

Its page Configure your terminal for Claude Code (https://code.claude.com/docs/en/terminal-config) says when Claude Code notifies:

> When Claude finishes a task or pauses for a permission prompt, and you appear to be away from the terminal, it fires a notification event.

Whether to choose that value is the person's own decision, and they make it themselves in /config.
Inside tmux, a bell that Claude Code writes goes into its pane's output, and pmosh marks the tab when the bell arrives.

## Other agents

An agent that rings the bell, or sends one of the escapes above, when it finishes gets its tab marked the same way.
Whether it does is in the agent's own documentation.
