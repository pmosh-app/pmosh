# Termius vs Moshi, and a third: pmosh

Termius and Moshi are both SSH clients for iPhone, and both reach a coding agent on your own computer. Termius is a general SSH client with SFTP, Mosh and desktop apps; Moshi is a terminal built around AI agents, with a free tier and Mosh in its paid tier. pmosh is the third: it shows every tmux session on your server as a tab, and marks the one that waits for you.

All three need a server you run. Termius and Moshi connect over SSH, and Moshi and Termius also speak Mosh. pmosh connects over plain SSH only, and needs tmux on the server; when tmux is missing it puts it there with one tap, on Linux and on a Mac.

## Termius

Termius calls itself "a modern SSH client designed for productivity and collaboration," and it runs on phones and desktops. Its free Starter plan connects from mobile and desktop with SSH, SFTP, Mosh, Telnet, port forwarding, serial and jump servers, and gives a multi-tab interface with split-view. Its Pro plan, US$10 a month when paid annually, adds an encrypted cloud vault, sync across devices, session logs and integrations with AWS, DigitalOcean and Azure.

Pick Termius when you want one client for many kinds of server, when you move files with SFTP, when you need Mosh, or when you also want the same client on a desktop. It is the broadest of the three. Since version 8.2.0 it also shows whether a program that reports its status is working, waiting or done.

## Moshi

Moshi calls itself "a mobile terminal designed for AI coding agents," for iOS and Android. Its free download is "a complete SSH terminal with agent notifications, usage tracking and on-device dictation," with "no account, no card and no trial timer." The free tier includes SSH with key, password and jump-host auth, unlimited active sessions, push notifications, agent usage tracking and biometric key protection. Pro adds Mosh, automatic tmux and Herdr reattach, Chat View, image paste, the diff viewer and browser preview, and lifts the free limits; it is $14.99 a month or $89.99 a year, with a lifetime option for $199 once.

Moshi "connects directly to your own Mac, Linux machine, WSL box, or VPS over SSH, Mosh, or ET," with "no session relay." Pick Moshi when you want a free, complete terminal for agent work, when you want push notifications, or when you want Mosh and automatic reattach in a paid tier.

## pmosh

pmosh attaches to a tmux session over SSH with tmux's control mode, so the terminal on your phone is the same session running on your machine. Each tmux session is a tab. You swipe from tab to tab. When the program in another tab has printed for 2 seconds or more and then stops for 3, or rings the terminal bell, that tab's number turns amber, and a tap on the tab count goes to the next amber tab. Swipe in from the left edge for the Claude Code chats on the server, and from the right edge for its models.

pmosh is $3.99 a month, $29.99 a year, or $39.99 once. It has no Mosh, no SFTP, no desktop app and no Android app, and the app is not open source. Pick [pmosh](https://apps.apple.com/app/id6788939205) when the work you care about already lives in tmux sessions on a server you run, and you want each one a swipe away with a mark when it waits for you.

## Who should pick which

- You want one SSH client for many servers, with SFTP, Mosh and a desktop app: Termius.
- You want a free, complete terminal for coding agents, with push notifications: Moshi's free tier.
- You want Mosh and automatic tmux reattach in a paid tier: Moshi Pro.
- You live in tmux and want each session a tab, with an amber number when one waits: pmosh.

None of the three is made by or partnered with the others. Each name is its owner's.

More: [pmosh and the other ways to reach a coding agent from an iPhone](compared.md) · [A Termius alternative for iOS: sessions as tabs, one tap to close](termius-alternative-ios.md)
