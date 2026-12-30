# A Termius alternative for iOS: sessions as tabs, one tap to close

Termius 8.3.0, out on December 17, 2026, moved your open sessions on iPhone into a panel that you swipe in from the left edge. An App Store review of December 28 says closing a session now takes a swipe and a tap, where one tap did it before. In pmosh every tmux session on your server is a tab, and one tap on the × beside the + closes the tab you are on.

pmosh is an SSH app for iPhone and iPad where each tab is a tmux session running on a server you already own. It needs a server with SSH and tmux. When tmux is missing, the app puts it there with one tap, on Linux and on a Mac.

## The three things people leave Termius for

**Closing a session.** In Termius you swipe from the left edge of the terminal to reach the panel, and its Active section lists your open sessions. Closing one takes a swipe and a tap, by that review. In pmosh the × sits next to the + on the tab bar, and one tap closes the tab you are on. After you close a tab, a note at the top says which tab closed, with an Undo button for 8 seconds. The last tab can be closed too; the app then offers a new tab, or a tab for every session on the server.

**Getting between open tabs.** In Termius you swipe left or right across the terminal, and an indicator at the top shows where you are; the first mark stands for the sidebar and each mark after it for an open session. In pmosh you swipe from tab to tab. The next tab slides in under your finger, and swiping past the last tab wraps around to the first. Hold + and slide onto a row to open a tab that starts Claude Code, a tab with a plain shell, or a tab for every session on the server.

**The keyboard that stays.** Termius shows a keyboard add-on bar with the first three groups of hotkeys from its Keypad, and you hide the keyboard by swiping down anywhere on that bar. pmosh keeps two rows of on-screen keys above the keyboard: Esc, Ctrl-C, Enter, arrow keys that repeat while held, Tab and Shift-Tab, and scrollback paging. Both rows are customizable in Settings, including keys that type your own text and macro keys that send several in order.

## Moving a server over

1. Install [pmosh from the App Store](https://apps.apple.com/app/id6788939205).
2. In the setup form, type the server's address in Host and your account in Username. The row More holds the Port, for a server that does not use 22, and tmux session, the name of the first tab's session; it is main when you leave it empty.
3. Type the account's password in Password once, or add the key that stands under More to `~/.ssh/authorized_keys` yourself. pmosh makes an ed25519 key pair on the phone and keeps its private key in the iOS Keychain. The password is used once to add the device's key to the server and is never saved.
4. Tap Connect. The first tab is that tmux session.

A session you already started on the server with `tmux new -s work` is one of the sessions a tab can show. When the phone sleeps or loses its connection, the session keeps running on the server, and a tab whose connection iOS dropped connects again by itself.

## What Termius has that pmosh does not

- Mosh, for a connection that survives a changing network. pmosh connects over plain SSH only.
- SFTP, for moving files from the phone. pmosh has no file browser.
- Desktop apps for Mac, Windows and Linux. pmosh is for iPhone and iPad.
- Sync of your hosts and credentials across devices. pmosh has an optional account, and your host, key rows, settings and SSH key follow you to your other iPhones and iPads through your own iCloud.

Termius's free Starter plan includes SSH, SFTP, Mosh, Telnet, port forwarding, serial and jump servers on mobile and desktop. Its Pro plan, US$10 a month when paid annually, adds an encrypted cloud vault, sync across devices, session logs and integrations with AWS, DigitalOcean and Azure.

pmosh is $3.99 a month, $29.99 a year, or $39.99 once. It is not made by, endorsed by or partnered with the makers of Termius. If you want Mosh, SFTP or a desktop client, Termius is still the pick. If you want your server's sessions as tabs on a phone, with the number of a tab that waits for you turning amber, that is what pmosh is for.

More: [Termius vs Moshi, and a third: pmosh](termius-vs-moshi.md) · [tmux on an iPhone: one terminal screen, or one tab per session](termius-ios-tmux.md)
