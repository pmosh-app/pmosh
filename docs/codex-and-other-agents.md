# Codex, or any command-line agent, on your own server, from an iPhone

A pmosh tab is a shell in a tmux session on your server, and you can start a command-line agent such as Codex there. This guide follows the steps of the [Claude Code guide](claude-code-on-iphone.md) and says where they differ.

## 1. On the server

- An SSH server that the phone can reach, an account on it, and tmux ([tmux in five minutes](tmux-in-five-minutes.md)).
- The agent, installed for that account as its maker's documentation describes, and signed in once from a terminal there.

## 2. In the app

Set up the server as in [Signing in](signing-in.md): Host, Username, Port, and the password once or the key by hand. Hold **+** and choose the tab with a plain shell, then start the agent there, for example `codex`.

## 3. Know when a tab waits for you

pmosh marks the number of another tab amber in these cases:

- the program in it has printed for 2 seconds or more and then stopped for 3;
- it rang the terminal bell (a BEL byte on its own);
- it sent a desktop-notification escape: OSC 9, OSC 777 with `notify`, or OSC 99, also inside tmux's passthrough;
- it sent a program-status escape, OSC 7501, that left the `working` state for a state other than `clear`, after at least one second.

So an agent that can ring the bell or send one of these escapes when it finishes gets its tab marked at once. Whether it does, and how to turn that on, is in the agent's own settings and documentation. Without any of them, the 2-second and 3-second rule still marks the tab. [The amber tab number](amber-tab-number.md) has the details.

## 4. Pictures

`show FILE` puts a picture, a video or a sound into the tab it runs in, from any program. Install it for your user with python3:

```
python3 -c 'import urllib.request as u; exec(u.urlopen("https://raw.githubusercontent.com/pmosh-app/pmosh/main/host/install.py").read())'
```

[host/README.md](../host/README.md) describes it.

pmosh is not made by, endorsed by or partnered with OpenAI or any other maker of an agent. Codex is a product of OpenAI.
