# tmux on an iPhone: one terminal screen, or one tab per session

tmux on an iPhone works two ways. In the first you open one SSH terminal and run tmux inside it, moving between sessions with key presses. In the second, pmosh, every tmux session on your server is a tab, and you swipe between them. The second way needs a server with SSH and tmux; the app puts tmux there with one tap when it is missing.

## What tmux does first

tmux runs terminal sessions on a server that keep running when you disconnect. From a terminal on the server:

```
tmux new -s work
```

starts a session named `work` and shows it. Run anything in it. Then press Ctrl-b, let go, and press d: you are out of the session, and everything in it keeps running.

```
tmux ls
```

lists the sessions on the server, and

```
tmux attach -t work
```

shows `work` again. Inside a session, Ctrl-b then c makes another window, Ctrl-b then n goes to the next one, and Ctrl-b then p to the one before.

## One terminal screen

This is how tmux is usually reached from a phone. An SSH app connects to the server, you run `tmux attach`, and the whole session fills the one screen. To get to another session you press Ctrl-b then s, which lists the sessions and lets you choose. To open another window inside the session you press Ctrl-b then c.

This works with any SSH app. Termius's own guide for AI agents on mobile says to run the agent inside tmux, because the session keeps running on the server side, independent of the SSH connection, and after reconnecting you run `tmux attach` to restore the terminal state. The cost is that every move between sessions is a key press inside one screen, and the phone's keyboard has to stand in for Ctrl-b.

## One tab per session

pmosh attaches to each tmux session over SSH with tmux's control mode, `tmux -CC`, so the app gets each session's output and draws it itself. Each session is a tab. You swipe from tab to tab; the next tab slides in under your finger, and swiping past the last tab wraps around to the first. Hold + to open a tab that starts Claude Code, a tab with a plain shell, or a tab for every session on the server. A session you started yourself with `tmux new -s work` is one of them.

The difference is where the sessions live. In the one-screen way, sessions are something you navigate to inside a program. In pmosh they are the tabs themselves, each with its own number, and a session that keeps running on the server is the tab you come back to. When the phone sleeps or loses its connection, the session keeps running, and a tab whose connection iOS dropped connects again by itself.

A tab that waits for you marks itself. When the program in another tab has printed for 2 seconds or more and then stops for 3, or rings the terminal bell, that tab's number turns amber, and a tap on the tab count goes to the next amber tab. With the optional pmosh plugin for Claude Code, the bell rings at the end of a turn and at a permission prompt, so the mark comes when Claude Code actually needs you.

## Which to pick

Use one screen if you only ever have one session, or if you like the SSH app you have. Use the tab-per-session way if you keep several sessions running and want each one a tap away, with a mark when one waits for you.

To set pmosh up: install [pmosh from the App Store](https://apps.apple.com/app/id6788939205), type the server's address in Host and your account in Username, type the password once or add the key under More to `~/.ssh/authorized_keys`, and tap Connect. The first tab is the tmux session named in the form; it is `main` when you leave that empty. pmosh is $3.99 a month, $29.99 a year, or $39.99 once.

More: [tmux in five minutes](tmux-in-five-minutes.md) · [tmux scroll: how to scroll back with a mouse, a keyboard, and on a phone](tmux-scroll.md)
