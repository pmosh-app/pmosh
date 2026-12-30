# Keep Claude Code running after you close the terminal: tmux in five commands, then the phone

A terminal closing kills the program in it, and Claude Code dies with it. tmux keeps the program running on the server after the terminal is gone, so you can close the window, lose the connection, or put the phone away, and come back to the same session. Five tmux commands do it. Then a phone reaches the session with pmosh.

This works on any Linux machine or Mac you can SSH into. The work stays on that computer, and the phone shows it.

## The five commands

On the server, in a terminal:

```
tmux new -s work
```

starts a session named `work` and shows it. This is where you run Claude Code.

```
claude
```

starts Claude Code inside the session.

Press Ctrl-b, let go, then press d. You are out of the session, "detached", and everything in it keeps running. You can close the terminal now. Claude Code is still there.

```
tmux ls
```

lists the sessions on the server, with `work` among them.

```
tmux attach -t work
```

shows `work` again, exactly as you left it. The conversation is still running, or still waiting for an answer.

That is all of it. The session lives on the server, and your terminal only shows it.

## When tmux is missing

If `tmux` is not found, install it. On Debian or Ubuntu, `sudo apt install tmux`; on Fedora, `sudo dnf install tmux`; on a Mac with Homebrew, `brew install tmux`. `tmux -V` prints the version you have.

## Then the phone

With the session running on the server, pmosh puts it on your phone as a tab. pmosh is an SSH app for iPhone and iPad where each tmux session is a tab, attached with tmux's control mode, so the terminal on the phone is the same session running on the computer.

1. Install [pmosh from the App Store](https://apps.apple.com/app/id6788939205).
2. In the setup form, type the server's address in Host and your account in Username. The row More holds the Port and tmux session: type `work` there to open the session you just made.
3. Type the account's password once, or add the key under More to `~/.ssh/authorized_keys`. pmosh makes an ed25519 key pair on the phone and keeps its private key in the iOS Keychain.
4. Tap Connect. The first tab is that tmux session, with Claude Code still running in it.

Hold + to open a tab that starts Claude Code, a tab with a plain shell, or a tab for every session on the server. Swipe from tab to tab to move between them. When the phone sleeps or loses its connection, the session keeps running on the server, and a tab whose connection iOS dropped connects again by itself.

## Knowing it is waiting for you

When Claude Code in a tab has printed for 2 seconds or more and then stops for 3, or rings the terminal bell, that tab's number turns amber, and a tap on the tab count goes to the next amber tab. With the optional plugin, the bell also rings at the end of a turn and when a permission prompt comes up, so the mark comes when Claude Code actually needs you. In a Claude Code session:

```
/plugin install pmosh --marketplace pmosh-app/pmosh
```

pmosh needs a server with SSH and tmux, and is $3.99 a month, $29.99 a year, or $39.99 once. You can close the terminal whenever you like and open the same session on the phone.

More: [tmux in five minutes](tmux-in-five-minutes.md) · [Claude Code from phone to computer: reach the agent on your own machine](claude-code-from-phone-to-computer.md)
