# Claude Code from phone to computer: reach the agent on your own machine

You reach the Claude Code that runs on your own Mac or Linux computer from your phone with pmosh, an SSH app that shows every tmux session on that computer as a tab. The phone needs only the app. The computer needs an SSH server, tmux, and Claude Code installed for the account you sign in with.

This is not a hosted Claude Code. The agent runs on the machine you already own, and the phone shows it over SSH. pmosh opens connections only to servers you configure, and there is no service in between.

## On the computer

- An SSH server the phone can reach, and an account on it you can sign in to. On a Mac that is Remote Login, in System Settings under General, then Sharing. [SSH into a Mac from an iPhone](ssh-into-mac-from-iphone.md) has the steps, and how to reach it away from home.
- tmux. When it is missing, the app puts it there with one tap, on Linux and on a Mac, as one file under your home folder, with no root. To install it yourself: `sudo apt install tmux` on Debian or Ubuntu, `sudo dnf install tmux` on Fedora, `brew install tmux` on a Mac with Homebrew.
- Claude Code, installed for that account as Anthropic's documentation describes, and signed in once from a terminal there.
- python3. The app uses it for its panel of Claude Code chats and its panel of models; it runs its own small programs with it each time and installs nothing.

If tmux is new to you, the short version: `tmux new -s work` starts a session named work, Ctrl-b then d detaches it and leaves everything running, and `tmux attach -t work` shows it again.

## In the app

1. Install [pmosh from the App Store](https://apps.apple.com/app/id6788939205).
2. In the setup form, type the computer's address in Host and your account in Username. The row More holds the Port, for a computer that does not use 22, and tmux session, the name of the first tab's session; it is main when you leave it empty.
3. Type the account's password in Password once, or add the key that stands under More to `~/.ssh/authorized_keys` yourself. pmosh makes an ed25519 key pair on the phone and keeps its private key in the iOS Keychain; the password is used once to add the device's key and is never saved.
4. Tap Connect. The first tab is that tmux session.

## A tab that runs Claude Code

Hold + and choose the tab that starts Claude Code. In a session pmosh makes, Claude Code uses its classic renderer, so the conversation lands in tmux's history and scrolls under your finger.

- Swipe in from the left edge for the Claude Code chats on the server, and tap one to resume it in a tab.
- Swipe in from the right edge for the models your server's Claude Code offers, and tap one to switch that tab to it.
- Swipe from tab to tab to move between sessions.
- The camera and photos keys send a photo to the server, into `~/.pmosh/inbox`, and type its path at the prompt, so Claude Code can open it.

## Knowing when a tab waits for you

When Claude Code in another tab has printed for 2 seconds or more and then stops for 3, that tab's number turns amber, and a tap on the tab count goes to the next amber tab. With the optional plugin, the bell also rings at the end of a turn and when a permission prompt comes up, so the mark comes when Claude Code actually needs you. In a Claude Code session:

```
/plugin install pmosh --marketplace pmosh-app/pmosh
```

A session keeps running on the computer when the phone sleeps or loses its connection. When you come back to pmosh, a tab whose connection iOS dropped connects again by itself.

pmosh is $3.99 a month, $29.99 a year, or $39.99 once. It is not made by, endorsed by or partnered with Anthropic; Claude Code is a product of Anthropic. If you would rather not run a computer for it, a hosted product is the better pick.

More: [Claude Code on your own server, from an iPhone](claude-code-on-iphone.md) · [Keep Claude Code running after you close the terminal: tmux in five commands, then the phone](keep-claude-code-running-after-closing-the-terminal.md)
