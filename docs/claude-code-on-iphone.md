# Claude Code on your own server, from an iPhone

This guide is for using Claude Code that runs on a server of yours (a Linux machine, a Mac, a rented server) from the pmosh app on an iPhone or iPad. The phone needs only the app. The server needs what step 1 lists; the plugin of step 4 is optional.

## 1. On the server

- An SSH server that the phone can reach, and an account on it that you can sign in to.
- tmux. When it is missing, the app puts it there with one tap, on Linux and on a Mac (one file, `~/.pmosh/bin/tmux`, no root). To install it yourself: `sudo apt install tmux` on Debian or Ubuntu, `sudo dnf install tmux` on Fedora, `brew install tmux` on a Mac with Homebrew.
- Claude Code, installed for that account as Anthropic's documentation describes, and signed in once from a terminal there.
- python3. The app uses it for its panel of Claude Code chats and its panel of models; it runs its own small programs with it each time and installs nothing.

If tmux is new to you, [tmux in five minutes](tmux-in-five-minutes.md) has what pmosh needs from it.

## 2. In the app

1. Install pmosh from the App Store: <https://apps.apple.com/app/id6788939205>
2. In the setup form, type the server's address in **Host** and your account in **Username**; the row **Where do I find these?** says where they stand. The row **More** holds the **Port**, for a server that does not use 22, and **tmux session**, the name of the first tab's session; it is `main` when you leave it empty.
3. Type the account's password in **Password** once, or add the key that stands under **More** to `~/.ssh/authorized_keys` yourself. [Signing in](signing-in.md) says what each way does.
4. Tap **Connect**. The first tab is that tmux session.

## 3. A tab that runs Claude Code

Hold **+** and choose the tab that starts Claude Code. In a session that pmosh makes, Claude Code uses its classic renderer, so the conversation lands in tmux's history and scrolls under your finger.

- Swipe in from the left edge for the Claude Code chats on the server, and tap one to resume it in a tab.
- Swipe in from the right edge for the models your server's Claude Code offers, and tap one to switch that tab to it.
- Swipe from tab to tab. The first connection is free; then pmosh Pro, which starts with 7 free days.
- The camera and photos keys send a photo to the server, into `~/.pmosh/inbox`, and type its path at the prompt, so Claude Code can open it.

## 4. Know when a tab waits for you

When Claude Code in another tab has printed for 2 seconds or more and then stops for 3, that tab's number turns amber. In a test of Claude Code 2.1.260 under tmux on 2026-12-13, Claude Code with its notification settings at their defaults wrote no terminal bell at the end of a turn, at a permission prompt, or in the 75 seconds after a turn, so pmosh had only that rule to go by. With the plugin, the same test gave one bell at the end of each turn, one when the permission prompt came up, and one 60 seconds after a turn when nothing had been typed, and the number turns amber when the bell arrives. In a Claude Code session:

```
/plugin install pmosh --marketplace pmosh-app/pmosh
```

[The amber tab number](amber-tab-number.md) has the details. pmosh shows no alert while the phone is locked; [Alerts on the lock screen](alerts-on-the-lock-screen.md) describes how your server can send one.

## 5. Pictures from Claude Code

With the plugin on, `/pmosh:show FILE` asks Claude Code to put a picture, a video or a sound inside its reply. Claude Code can also run `show FILE` with its Bash tool; pmosh then draws the picture under the line that `show` prints, or on a card over the tab when that line is not in the pane. [host/README.md](../host/README.md) describes both programs.

pmosh is not made by, endorsed by or partnered with Anthropic. Claude Code is a product of Anthropic.
