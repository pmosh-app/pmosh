# Alerts on the lock screen, sent from your own server

pmosh turns a tab's number amber while the app is open. The App Store version of pmosh shows no alert while the phone is locked, and it sends no push notifications. `pmosh-alert`, a program for your server in this repository, sends an alert from the server instead: when an agent in a tmux session finishes its turn or waits for you, and nobody is at the terminal, it sends one short alert through a notification service that you pick. The alert then comes from that service's app on your phone, not from pmosh. The app is not changed for this, and there is no pmosh service in between.

## What you need

- On your server: python3 3.8 or later and tmux, as for the other programs here.
- One way to send, of these three:
  - **ntfy**: the ntfy app on your phone and a topic on the server https://ntfy.sh (no account is needed there) or on an ntfy server of your own. ntfy.sh is a service of ntfy LLC, not of the makers of pmosh.
  - **Pushover**: a Pushover account with its app on your phone, your user key and the token of an application you register there. Pushover is a service of another maker too.
  - **A command of your own** that sends a message by any other way.

## Setting it up with ntfy

1. Install the program: `python3 host/install.py` from a copy of this repository, or the one-line install in [the programs' README](../host/README.md). Either puts `pmosh-alert` in `~/.local/bin` beside `show`. With the Claude Code plugin on, the plugin's hook starts the plugin's own copy, and the steps below are the same.
2. Run `pmosh-alert --setup ntfy`. It makes a topic name with 128 random bits (`pmosh-` and 32 hex digits), writes it to `~/.pmosh/alert.conf` with mode 600, and prints it.
3. In the ntfy app on your phone, subscribe to that topic. The app's notifications have to be allowed in iOS. (These steps in the ntfy app were not tried for this guide.)
4. Run `pmosh-alert --test`. It sends one alert at once, whatever the rules below say.

ntfy's terms say: "Topic names on ntfy.sh are public. If you use the Service without access controls, your topic name functions as a password." Anyone who knows the topic can read what is sent to it, so keep the topic as you would keep a password. `pmosh-alert --setup ntfy TOPIC` uses a topic you name instead.

For an ntfy server of your own, add its address: `pmosh-alert --setup ntfy TOPIC https://ntfy.example.org`. ntfy's configuration page says that, for alerts to reach an iPhone at once through such a server, the server needs `upstream-base-url: "https://ntfy.sh"`, and that without it "notifications will still eventually get to your device, but delivery can take hours, depending on the state of the phone."

## Setting it up with Pushover

`pmosh-alert --setup pushover USER_KEY APP_TOKEN`, with the user key from your Pushover account and the token of the application you registered there. Pushover's API page says: "Each account is permitted to send 10,000 messages per month for free". The program sends to `https://api.pushover.net/1/messages.json` the token, the user key, the title and the line.

## Setting it up with a command of your own

`pmosh-alert --setup command 'COMMAND LINE'`. The program runs the line with `/bin/sh -c` at each alert, with these four variables in its environment: `PMOSH_ALERT_TITLE`, `PMOSH_ALERT_BODY` (the line), `PMOSH_ALERT_SESSION` (the tmux session's name) and `PMOSH_ALERT_KIND`. An exit status of 0 counts as sent. A command that runs longer than 5 seconds is stopped. For example, to post the line to an address of your own:

```
pmosh-alert --setup command 'curl -fsS -H "Title: $PMOSH_ALERT_TITLE" -d "$PMOSH_ALERT_BODY" https://example.org/alerts'
```

## When an alert is sent

With the Claude Code plugin on, the plugin's hook starts `pmosh-alert` at these events of Claude Code. It starts the program on its own and returns at once, so Claude Code does not wait for the send.

| Claude Code's event | The alert's line |
|---|---|
| `Stop`: Claude Code has finished responding | `<session>: finished its turn` |
| `Notification` of type `idle_prompt`: Claude finished responding about 60 seconds ago and you have not typed since | `<session>: finished its turn` |
| `PermissionRequest`: Claude Code is about to ask you for permission to use a tool | `<session>: asks for permission` |
| `PermissionRequest` for the tool `AskUserQuestion`, with which Claude asks you a question | `<session>: waits for your answer` |
| `Notification` of types `elicitation_dialog` and `elicitation_url_dialog`: an MCP server asks you to fill in a form or to open an address | `<session>: waits for your answer` |

Two rules decide whether an event sends an alert:

1. **Nobody is at the terminal.** It sends only when no client is attached to the pane's tmux server, or when tmux's last activity of every client of that server is at least 60 seconds old. For a client in a terminal, such as `tmux attach` over SSH from a computer, tmux sets that time when you type a key into it. **The keys you type in pmosh do not count.** pmosh attaches as a client in tmux's control mode, and for such a client tmux keeps the time it attached and does not change it when keys arrive through it (measured on tmux 3.4). So the program cannot tell whether you are typing in pmosh: once pmosh has been attached for 60 seconds, an alert can come while pmosh is open in front of you.
2. **One alert per session at a time.** Not more than one alert for one tmux session in 120 seconds, unless the kind changed. So the `idle_prompt` that comes about 60 seconds after a turn's end does not send a second "finished its turn" for that turn. When the alert at a turn's end was held because a key had reached a client less than 60 seconds before, the `idle_prompt` about 60 seconds later sends it, under the same first rule.

To change the two numbers, add the lines `idle-seconds N` and `repeat-seconds M` to `~/.pmosh/alert.conf`.

- `pmosh-alert --off` stops the alerts at events, and `pmosh-alert --on` starts them again.
- With no `~/.pmosh/alert.conf` nothing is sent, and the plugin's hook starts nothing.
- Outside tmux nothing is sent.

## Other agents and scripts

Any agent hook or script that runs in the tmux pane can call it: `pmosh-alert --event finished`, `pmosh-alert --event permission`, `pmosh-alert --event waits`, or `pmosh-alert "your own line"`, which sends `<session>: your own line` under the same two rules. The send gets 5 seconds at most, and the program always exits with status 0. [Codex and other agents](codex-and-other-agents.md) describes the amber number for such agents.

## What the alert holds, and who gets it

The alert has a title, `pmosh · <your server's short host name>`, and one line, `<tmux session name>: <kind>`. It holds nothing of the terminal's content, no path and no prompt text.

- The title and the line go to the service you picked, and from there to your phone. With ntfy.sh that is ntfy LLC's service; its privacy page, <https://docs.ntfy.sh/privacy/>, says that "Messages you publish are temporarily cached on our servers (default: 12 hours)" and that "The iOS app uses Firebase Cloud Messaging (via Apple Push Notification service) to deliver notifications." With Pushover it is Pushover's service; its privacy page is <https://pushover.net/privacy>. With a command of your own, it goes where your command sends it.
- Like any web request, the send reaches the service from your server's internet address.
- Nothing goes to the makers of pmosh.

## A tap on the alert

The App Store version of pmosh registers no address of its own (a URL scheme) that another app could open, so the alerts carry no such address, and a tap on an alert cannot open pmosh. What a tap does is the notification app's own: the ntfy app or the Pushover app. Not tried for this guide: an alert standing on a phone's lock screen, and a tap on it.

## The log

Each send or failure is one line in `~/.pmosh/alert.log`: the time, the session, the kind, and "sent" or why not, for example `not sent: tmux's last activity of a client of this server was 5 s ago (under idle-seconds 60)` or `not sent: no answer from ntfy in 5 s`. The log never holds the topic, a key, a token or your command line.

## What was checked

On 2026-12-13, on a Linux server with tmux 3.4 and Claude Code 2.1.260:

- The program's tests (`python3 -m pytest host/tests/test_alert.py`): the two rules with a terminal client and a control-mode client, the three kinds, the three ways to send and the file's mode, `--off` and `--on`, a send that fails and one that hangs, and the requests to ntfy and to Pushover exactly as sent, against a server on 127.0.0.1.
- One alert through ntfy.sh to a topic made for it, read back from `https://ntfy.sh/<topic>/json?poll=1` with the title and the line as sent.
- Four Claude Code sessions with the plugin, each in a tmux server of its own, the alert going to a command that wrote it to a file. With no client attached, a turn's end sent one alert, `finished its turn`, and the `idle_prompt` 60 seconds later sent none, by the second rule. With a terminal client attached and the prompt typed into it 7 seconds before the turn's end, the turn's end sent none, by the first rule, and the `idle_prompt` 60 seconds later sent `finished its turn`. A permission prompt sent `asks for permission`; answering it with Escape ended the turn with no `Stop` event, so no second alert came.
- Not tried in a Claude Code session: a question through the tool `AskUserQuestion` (that tool was turned off on the server used) and the `elicitation` notifications. The hook's tests give it made-up input for them.

## Turning it off

`pmosh-alert --off` stops it; deleting `~/.pmosh/alert.conf` stops it too. `python3 host/install.py --remove` removes the program with `show` and `show-in-reply`. For ntfy, unsubscribe from the topic in the app.
