# pmosh

pmosh is an app for iPhone and iPad that shows each tmux session on your own server as a tab. It connects to the server with plain SSH and attaches to each session with tmux's control mode, so the terminal on the phone is the session that runs on the server. When the program in another tab has printed for 2 seconds or more and then stops for 3, or rings the terminal bell, that tab's number turns amber, and a tap on the tab count goes to it. It needs an SSH server and tmux on your server, and there is no pmosh service in between.

This repository holds the guides, three programs for your server (two that put a picture, a video or a sound into a tab, and `pmosh-alert`, which sends an alert to your phone through a notification service you pick when an agent needs you and nobody is at the terminal), and a plugin for Claude Code that rings the terminal bell when Claude Code ends a turn or is about to ask you something.

<p>
<img src="docs/store-01-waiting.png" width="240" alt="The App Store picture &quot;See which agent is waiting&quot;: a row of tab numbers, two of them amber.">
<img src="docs/store-03-resume.png" width="240" alt="The App Store picture &quot;Resume a chat from your host&quot;: a panel that lists chats.">
<img src="docs/store-07-password.png" width="240" alt="The App Store picture &quot;Sign in with your password once&quot;: the setup form.">
</p>

These three pictures are the App Store's own. They show a made-up server and a made-up agent.

- **App Store:** <https://apps.apple.com/app/id6788939205> (iPhone and iPad with iOS 17 or later).
- **Price:** two tabs are free. pmosh Pro, for more tabs, costs $3.99 a month or $29.99 a year in the US App Store, and starts with a 7-day free trial.
- **How it connects:** the app opens an SSH connection to the server you type in, and what you see and type in a tab goes over that connection. There is no pmosh service in between.
- **What your server needs:** an SSH server you can sign in to, and tmux. The app also uses python3 on the server for its panels of Claude Code chats and models.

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

To remove it, run `claude plugin uninstall pmosh@pmosh` in your shell.

## The programs for your server

`show` and `show-in-reply` put a picture, a video or a sound into the pmosh tab they run in. While the plugin is on, Claude Code puts the plugin's `bin/` folder, which holds both, on the PATH of its Bash tool; in the test of Claude Code 2.1.260 on 2026-12-13 that folder came last on the PATH, so a program of the same name earlier on the PATH runs in its place. `pmosh-alert` sends an alert to your phone through a notification service you pick (ntfy, Pushover or a command of your own) when an agent needs you and nobody is at the terminal. For a shell, a script or another agent, install the three for your user with nothing but python3:

```
python3 -c 'import urllib.request as u; exec(u.urlopen("https://raw.githubusercontent.com/pmosh-app/pmosh/main/host/install.py").read())'
```

What each one does, how to try it and how to remove it: [host/README.md](host/README.md).

## Guides

- [Claude Code on your own server, from an iPhone](docs/claude-code-on-iphone.md)
- [Codex, or any command-line agent, on your own server, from an iPhone](docs/codex-and-other-agents.md)
- [tmux in five minutes](docs/tmux-in-five-minutes.md)
- [Signing in: the password once, then the key](docs/signing-in.md)
- [The amber tab number, and how the plugin makes it exact](docs/amber-tab-number.md)
- [Alerts on the lock screen, sent from your own server](docs/alerts-on-the-lock-screen.md)
- [Privacy: what the app sends, and to whom](docs/privacy.md)
- [pmosh and the other ways to reach a coding agent from an iPhone](docs/compared.md)

## Licence

The programs, the plugin and the guides in this repository are under the MIT licence ([LICENSE](LICENSE)). The pmosh app itself is not open source.

pmosh is not made by, endorsed by or partnered with Anthropic or OpenAI. Claude Code is a product of Anthropic, and Codex is a product of OpenAI.
