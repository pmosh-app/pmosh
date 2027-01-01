# pmosh

pmosh is an app for iPhone and iPad that shows each tmux session on your own server as a tab. It connects to the server with plain SSH and attaches to each session with tmux's control mode, so the terminal on the phone is the session that runs on the server. When the program in another tab has printed for 2 seconds or more and then stops for 3, or rings the terminal bell, that tab's number turns amber, and a tap on the tab count goes to it. It needs an SSH server on your server, and it puts tmux there with one tap when that is missing; there is no pmosh service in between.

This repository holds the guides, three programs for your server (two that put a picture, a video or a sound into a tab, and `pmosh-alert`, which sends an alert to your phone through a notification service you pick when an agent needs you and nobody is at the terminal), and a plugin for Claude Code that rings the terminal bell when Claude Code ends a turn or is about to ask you something.

<p>
<img src="docs/store-01-waiting.png" width="240" alt="The App Store picture &quot;See which agent is waiting&quot;: a row of tab numbers, two of them amber.">
<img src="docs/store-03-resume.png" width="240" alt="The App Store picture &quot;Resume a chat from your host&quot;: a panel that lists chats.">
<img src="docs/store-07-password.png" width="240" alt="The App Store picture &quot;Sign in with your password once&quot;: the setup form.">
</p>

These three pictures are the App Store's own. They show a made-up server and a made-up agent.

- **App Store:** <https://apps.apple.com/app/id6788939205> (iPhone and iPad with iOS 17 or later).
- **Price:** your first connection is free, and then 7 days of everything. After that pmosh Pro costs $3.99 a month or $29.99 a year in the US App Store, or $39.99 once, with no renewal. If you first downloaded pmosh before version 1.5.68, two tabs stay free.
- **How it connects:** the app opens an SSH connection to the server you type in, and what you see and type in a tab goes over that connection. There is no pmosh service in between.
- **What your server needs:** an SSH server you can sign in to. pmosh uses tmux there, and puts it there with one tap when it is missing, on Linux and on a Mac. The app also uses python3 on the server for its panels of Claude Code chats and models.

## The Claude Code plugin

In a Claude Code session, version 2.1.275 or later:

```
/plugin install pmosh --marketplace pmosh-app/pmosh
```

On an older version, the same in two lines:

```
/plugin marketplace add pmosh-app/pmosh
/plugin install pmosh@pmosh
```

When Claude Code runs inside tmux, the plugin has it ring the terminal bell of its own pane. In a test of Claude Code 2.1.260 under tmux on 2026-12-13, the plugin gave one bell at the end of each turn, one when a permission prompt came up, and one 60 seconds after a turn when nothing had been typed; the same test without the plugin gave none, and a turn run with `claude -p` gave none with the plugin or without it. pmosh turns the number of that tab amber when the bell arrives, if you are looking at another tab, without waiting for the 2-second and 3-second rule. In the same test, `/pmosh:show FILE` had Claude Code run `show-in-reply FILE` with no permission prompt and write the row it printed into its reply; pmosh draws the picture under that row. The details are in [The amber tab number](docs/amber-tab-number.md). Once `pmosh-alert` is set up, the same events also start it, and it sends an alert to your phone when nobody is at the terminal: [Alerts on the lock screen](docs/alerts-on-the-lock-screen.md).

The plugin also holds a skill, `phone-screen`, from which Claude knows how to put a status line with buttons, a notice at the top of the screen or a page of its own on your phone, so you can ask for one in your own words: [What your agent can put on your phone](docs/what-your-agent-can-put-on-the-phone.md).

To remove it, run `claude plugin uninstall pmosh@pmosh` in your shell.

## What the plugin runs, sends and fetches

This list is read from the files in this repository. None of these programs sends anything to the pmosh authors.

- **The hook.** At the events in `hooks/hooks.json`, Claude Code runs `sh hooks/bell.sh KIND`: at `Stop` (KIND `finished`), at `PermissionRequest` (`permission`), and at the `Notification` types `idle_prompt` (`finished`), `elicitation_dialog` and `elicitation_url_dialog` (`waits`). The script reads the event's JSON from stdin for one thing only: whether it names the tool `AskUserQuestion`, which turns `permission` into `waits`. It keeps nothing of that input and sends nothing of it. When the environment has no `TMUX` variable, it prints nothing. Inside tmux it prints `{"terminalSequence":"\u0007"}`, and Claude Code writes that one BEL byte to its own terminal. That output holds no decision, so the hook never allows or denies a permission request. If the file `~/.pmosh/alert.conf` exists, the script also starts `python3 host/pmosh-alert --event KIND` in the background and discards its output; without that file it starts nothing. It always exits with status 0.
- **`pmosh-alert`, only after you set it up.** `~/.pmosh/alert.conf` exists only after you run `pmosh-alert --setup`. When the hook starts it, the program runs `tmux display-message` for the session's name and `tmux list-clients` for the time of each client's last activity. It sends one alert when no client is attached to the tmux server, or when the last activity of every client is 60 seconds old or more (`idle-seconds` in `alert.conf` changes the 60), and not more than one alert of the same kind for one session in 120 seconds. The alert is a title, `pmosh · ` and the server's short host name, and one line, the tmux session's name and the kind: "finished its turn", "asks for permission" or "waits for your answer". Nothing of the terminal's content is in it. It goes only where `alert.conf` says: a POST of the line to `https://ntfy.sh/<your topic>`, or to the ntfy server you named, with the title in a header; a POST of your Pushover user key, your app token, the title and the line to `https://api.pushover.net/1/messages.json`; or your own command, run with `/bin/sh -c` with `PMOSH_ALERT_TITLE`, `PMOSH_ALERT_BODY`, `PMOSH_ALERT_SESSION` and `PMOSH_ALERT_KIND` in its environment. Both POSTs carry the user agent `pmosh-alert/1`. It writes `~/.pmosh/alert.log` (one line for each alert sent or not sent, never the topic, a key or your command), `~/.pmosh/alert-state.json` and `~/.pmosh/alert.lock`. The environment variables `PMOSH_ALERT_DIR` and `PMOSH_ALERT_PUSHOVER_URL`, which the tests set, move those files to another folder and the Pushover request to another address.
- **`/pmosh:show FILE`.** It runs only when you type it: the skill has `disable-model-invocation: true`. It has Claude Code run `show-in-reply FILE` with its Bash tool, and the skill's `allowed-tools: Bash(show-in-reply *)` lets that command run without a permission prompt. `show-in-reply` copies each file into a temporary folder and hands it to `show`, which puts it, sized for a phone, in `~/.pmosh/outbox/<id>/` on your server, and then prints a row for Claude Code to write in its reply. pmosh, on the phone, fetches the entry over its own SSH connection to your server. `show-in-reply` also starts a watcher that runs for 15 and a half minutes at most: once a second it reads its tmux pane's visible rows and the 200 rows above them (`tmux capture-pane`) to find that row, and 8 seconds after the row is there, for each picture that pmosh has not marked as placed, it runs `show --again`, which writes the escape described below to the pane. The watcher's log, `/tmp/reply-pics-watch.log`, holds the pane's id, the pictures' ids and what happened, and nothing of the pane's text.
- **The skill `phone-screen`.** Text only. Claude Code reads it when you ask for something on the phone; it names the tmux options and the files under `~/.pmosh` that the app reads, and Claude writes them with its own tools and your usual permission prompts. A button or a row on the phone runs only the program that was written for it on your server, and only when you press it.
- **`show` and `show-in-reply` on Claude Code's PATH.** While the plugin is on, Claude Code's Bash tool can run both from the plugin's `bin/` folder; they start `host/pmosh-show` and `host/pmosh-show-in-reply`. `show FILE` puts the file in `~/.pmosh/outbox/<id>/`, writes one escape sequence to the pane's terminal, `ESC ] 1337 ; pmosh-show=<id>:<width>x<height>:<count>:<letter>` (with the other pictures' sizes and the caption's length when they fit) ended by BEL, which tells pmosh that the entry is there, and waits up to 4 seconds for pmosh to set the tmux option `@pmosh_pic_ack` on the pane. Given a web address (`http://` or `https://`) in place of a file, it fetches that address first, with the user agent `pmosh-show/1 (pictures for a terminal app)`. It reads tmux's own records of the session (`list-sessions`, `display-message`, `show-options`, `show-environment`), and under Claude Code it reads back what the same Bash call printed before it, to tell whether its line will be shown. It deletes outbox entries older than 14 days, and the oldest ones while the outbox holds more than 1 GiB. For a video or a sound it runs `ffprobe` and `ffmpeg`; for an SVG or a PDF, the first of `rsvg-convert`, `inkscape`, `magick`, `convert`, `pdftoppm` and `sips` that is installed.
- **The network.** The programs make two kinds of request themselves: `pmosh-alert`'s send, and the fetch of a web address given to `show`. The plugin never runs `host/install.py`; a person does. Run as the one-line install below, it fetches the three programs from `https://raw.githubusercontent.com/pmosh-app/pmosh/main/host/` (this repository, the only address of the pmosh authors that a program here requests; the variable `PMOSH_RAW`, which the tests set, names another) and writes them into `~/.local/bin`.

## The programs for your server

`show` and `show-in-reply` put a picture, a video or a sound into the pmosh tab they run in. While the plugin is on, Claude Code puts the plugin's `bin/` folder, which holds both, on the PATH of its Bash tool; in the test of Claude Code 2.1.260 on 2026-12-13 that folder came last on the PATH, so a program of the same name earlier on the PATH runs in its place. `pmosh-alert` sends an alert to your phone through a notification service you pick (ntfy, Pushover or a command of your own) when an agent needs you and nobody is at the terminal. For a shell, a script or another agent, install the three for your user with nothing but python3:

```
python3 -c 'import urllib.request as u; exec(u.urlopen("https://raw.githubusercontent.com/pmosh-app/pmosh/main/host/install.py").read())'
```

What each one does, how to try it and how to remove it: [host/README.md](host/README.md).

## Guides

- [Claude Code on your own server, from an iPhone](docs/claude-code-on-iphone.md)
- [Codex, or any command-line agent, on your own server, from an iPhone](docs/codex-and-other-agents.md)
- [What your agent can put on your phone: a status line with buttons, notices, pictures, pages](docs/what-your-agent-can-put-on-the-phone.md)
- [tmux in five minutes](docs/tmux-in-five-minutes.md)
- [Signing in: the password once, then the key](docs/signing-in.md)
- [The amber tab number, and how the plugin makes it exact](docs/amber-tab-number.md)
- [Alerts on the lock screen, sent from your own server](docs/alerts-on-the-lock-screen.md)
- [Privacy: what the app sends, and to whom](docs/privacy.md)
- [pmosh and the other ways to reach a coding agent from an iPhone](docs/compared.md)
- [A Termius alternative for iOS: sessions as tabs, one tap to close](docs/termius-alternative-ios.md)
- [Termius vs Moshi, and a third: pmosh](docs/termius-vs-moshi.md)
- [SSH client for iOS, free: what Termius, Moshi, Blink Shell and pmosh give you without paying](docs/ssh-client-ios-free.md)
- [tmux on an iPhone: one terminal screen, or one tab per session](docs/termius-ios-tmux.md)
- [Termux on iPhone: there is no Termux, and what to use instead](docs/termux-iphone.md)
- [SSH into a Mac from an iPhone: turn on Remote Login, find the address, and reach it away from home](docs/ssh-into-mac-from-iphone.md)
- [Claude Code from phone to computer: reach the agent on your own machine](docs/claude-code-from-phone-to-computer.md)
- [Claude Code on an iPad with a keyboard](docs/claude-code-ipad.md)
- [Keep Claude Code running after you close the terminal: tmux in five commands, then the phone](docs/keep-claude-code-running-after-closing-the-terminal.md)
- [tmux scroll: how to scroll back with a mouse, a keyboard, and on a phone](docs/tmux-scroll.md)

## Licence

The programs, the plugin and the guides in this repository are under the MIT licence ([LICENSE](LICENSE)). The pmosh app itself is not open source.

pmosh is not made by, endorsed by or partnered with Anthropic or OpenAI. Claude Code is a product of Anthropic, and Codex is a product of OpenAI.
