# pmosh guide

pmosh guide is a plugin for Claude Code with four skills.
They explain how Claude Code, or another command-line agent, that runs on your own server is used from the pmosh app on an iPhone or iPad.

## The skills

- **setup**: explains what a computer needs so that its tmux sessions open as tabs in pmosh: tmux, an SSH server, what to type in the app, the two ways of signing in, and a tab that runs an agent.
- **connection-problems**: goes through the reasons a tab does not connect or loses its connection, in the order to check them.
- **waiting-agents**: explains how pmosh marks a tab whose agent waits, and what makes the mark exact.
- **phone-replies**: has Claude write replies that read well in a narrow terminal on a phone.

This plugin is text only: it has no hook, no program and no server, and it sends nothing.
Its skills explain and do nothing else. For them Claude runs no command, installs nothing, changes no file or setting and opens no web address.
The commands that two of the skills show only print something, such as a version number, and you type them yourself.
The web addresses in the skills are pages for you to read.

## pmosh

pmosh is an app for iPhone and iPad that shows each tmux session on your own server as a tab. It connects to the server with plain SSH and attaches to each session with tmux's control mode, so the terminal on the phone is the session that runs on the server. When the program in another tab has printed for 2 seconds or more and then stops for 3, or rings the terminal bell, that tab's number turns amber, and a tap on the tab count goes to it. It needs an SSH server and tmux on your server, and there is no pmosh service in between.

![The App Store picture "See which agent is waiting": a row of tab numbers, two of them amber.](store-01-waiting.png)

This picture is the App Store's own. It shows a made-up server and a made-up agent.

- **App Store:** https://apps.apple.com/app/id6788939205 (iPhone and iPad with iOS 17 or later)
- **Price:** your first connection is free, and then 7 days of everything. After that pmosh Pro costs $3.99 a month or $29.99 a year in the US App Store, or $39.99 once, with no renewal. If you first downloaded pmosh before version 1.5.68, two tabs stay free.
- **Guides:** https://pmosh-app.github.io/pmosh/

## Licence

MIT: [LICENSE](LICENSE).

pmosh is not made by, endorsed by or partnered with Anthropic or OpenAI. Claude Code is a product of Anthropic, and Codex is a product of OpenAI.
