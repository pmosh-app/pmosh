# Claude Code on an iPad with a keyboard

You run Claude Code on an iPad with a keyboard by reaching the Claude Code that runs on your own computer over SSH. pmosh shows each tmux session on that computer as a tab, and on iPad it uses the whole screen. The iPad needs only the app; the computer needs an SSH server, tmux, and Claude Code.

The agent works on the computer, on the files there, and the iPad shows it and takes your typing.

## What you need on the computer

- An SSH server the iPad can reach, and an account you can sign in to. On a Mac that is Remote Login, in System Settings under General, then Sharing.
- tmux. When it is missing, the app puts it there with one tap, on Linux and on a Mac. To install it yourself: `sudo apt install tmux` on Debian or Ubuntu, `sudo dnf install tmux` on Fedora, `brew install tmux` on a Mac with Homebrew.
- Claude Code, installed for that account as Anthropic's documentation describes, and signed in once from a terminal there.
- python3, which the app uses for its panel of Claude Code chats and its panel of models.

## Set up the app

1. Install [pmosh from the App Store](https://apps.apple.com/app/id6788939205).
2. In the setup form, type the computer's address in Host and your account in Username. The row More holds the Port and tmux session, the name of the first tab's session; it is main when you leave it empty.
3. Type the account's password once, or add the key under More to `~/.ssh/authorized_keys` yourself. pmosh makes an ed25519 key pair on the device and keeps its private key in the iOS Keychain.
4. Tap Connect. The first tab is that tmux session.

## Work with a keyboard

pmosh works with an external hardware keyboard. On iPad the app uses the whole screen, so the session fills the display. Two rows of on-screen keys sit above the keyboard for what terminal work needs but iOS does not have: Esc, Ctrl-C, Enter, arrow keys that repeat while held, Tab and Shift-Tab, and scrollback paging. Both rows are customizable in Settings, including keys that type your own text and macro keys that send several in order, so Ctrl-b and the other tmux presses are a tap away when you use the software keyboard.

To run the agent, hold + and choose the tab that starts Claude Code. In a session pmosh makes, Claude Code uses its classic renderer, so the conversation lands in tmux's history and scrolls under your finger.

- Swipe in from the left edge for the Claude Code chats on the server, and tap one to resume it in a tab.
- Swipe in from the right edge for the models your server's Claude Code offers, and tap one to switch that tab to it.
- The camera and photos keys send a photo to the server, into `~/.pmosh/inbox`, and type its path at the prompt.

When Claude Code in another tab has printed for 2 seconds or more and then stops for 3, that tab's number turns amber, and a tap on the tab count goes to the next amber tab. With the optional plugin, the bell also rings at the end of a turn and at a permission prompt:

```
/plugin install pmosh --marketplace pmosh-app/pmosh
```

## Across your devices

A session keeps running on the computer when the iPad sleeps or loses its connection, and a tab whose connection iOS dropped connects again by itself. You can hand a tab from your iPhone to your iPad with Handoff. With the optional pmosh account, your host, key rows, settings and SSH key follow you to your other iPhones and iPads through your own iCloud.

pmosh is $3.99 a month, $29.99 a year, or $39.99 once. It is not made by, endorsed by or partnered with Anthropic; Claude Code is a product of Anthropic. If you would rather not run a computer for it, a hosted product is the better pick.

More: [Claude Code on your own server, from an iPhone](claude-code-on-iphone.md) · [Claude Code from phone to computer: reach the agent on your own machine](claude-code-from-phone-to-computer.md)
