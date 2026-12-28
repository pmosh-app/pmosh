# tmux in five minutes

tmux runs terminal sessions on a server that keep running when you disconnect. pmosh shows each tmux session on your server as a tab, so this page is what you need to know of tmux to use pmosh.

## Install it on the server

At the first connect to a server without tmux, pmosh puts it there with one tap (one file, `~/.pmosh/bin/tmux`, no root). To install it yourself:

- Debian or Ubuntu: `sudo apt install tmux`
- Fedora: `sudo dnf install tmux`
- A Mac with Homebrew: `brew install tmux`

`tmux -V` prints the version you have.

## A session

From a terminal on the server (or over SSH from another computer):

```
tmux new -s work
```

starts a session named `work` and shows it. Run anything in it. Then press **Ctrl-b**, let go, and press **d**: you are out of the session ("detached"), and everything in it keeps running.

```
tmux ls
```

lists the sessions on the server, and

```
tmux attach -t work
```

shows `work` again. Typing `exit` in its last shell ends the session; `tmux kill-session -t work` ends it from outside.

## Windows in a session

Inside a session, **Ctrl-b** then **c** makes another window, **Ctrl-b** then **n** goes to the next one, and **Ctrl-b** then **p** to the one before. pmosh's tabs are sessions, so with pmosh you can keep one program to a session and swipe between tabs.

## What pmosh does with it

- **tmux session**, under **More** in the setup form, names the session of your first tab; it is `main` when you leave it empty.
- Hold **+** to open a tab that starts Claude Code, a tab with a plain shell, or a tab for every session on the server. A session you started yourself with `tmux new -s work` is one of them.
- A session keeps running on the server when the phone sleeps or loses its connection. When you come back to pmosh, a tab whose connection iOS dropped connects again by itself.
- pmosh attaches with tmux's control mode (`tmux -CC`), so the app gets each session's output and draws it itself.

The rest of tmux (panes, copy mode, its configuration file) is in its own manual: `man tmux` on the server.
