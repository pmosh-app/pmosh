# tmux scroll: how to scroll back with a mouse, a keyboard, and on a phone

tmux keeps the lines that scrolled off the top of a pane in its history, and you read them in copy mode. With a mouse, turn the mouse option on and the wheel scrolls that history. With a keyboard, press Ctrl-b then [ to enter copy mode and page through it. On a phone, pmosh puts scrollback paging keys above the keyboard and lets you scroll the session with your finger.

## How much history there is

tmux holds the output of a pane in its history, and the `history-limit` option sets how many lines, for new windows. When the history is full, the oldest lines are dropped. So scrolling back only reaches as far as that limit, and a session that has been running a long time may not hold the very first lines.

## With a mouse

The mouse option is off by default. Turn it on in `~/.tmux.conf`:

```
set -g mouse on
```

Then reload the file, or start a new session. With the mouse on, the default bindings use the wheel to scroll. Scrolling up in a pane that is not in copy mode enters copy mode and scrolls the history; scrolling down moves back toward the bottom. Inside copy mode the wheel scrolls five lines at a time. The same bindings let you select and resize panes and copy text with the mouse.

This works in a terminal on the server and over SSH from a computer. On a phone it depends on the SSH app: some turn a swipe into turns of the wheel, and others do not.

## With a keyboard

Press Ctrl-b, let go, then press [ to enter copy mode. The keys then scroll the history. tmux starts with emacs-style keys, or vi-style ones when your EDITOR or VISUAL says vi; `set -g mode-keys vi` picks the vi ones. Both are listed in `man tmux`. The moves that matter:

- Page Up and Page Down scroll one page. In the vi table, C-b and C-f do the same.
- Up and Down, or j and k in the vi table, move a line at a time.
- g scrolls to the top of the history and G to the bottom, in the vi table.
- In the vi table, C-u and C-d move half a page.
- q leaves copy mode and returns to the bottom.

While you are in copy mode the pane is not taking your typing, so you can read and copy without sending keys to the program running in it.

## On a phone with pmosh

pmosh attaches to each tmux session over SSH with tmux's control mode, so the app draws the session itself and you scroll it with your finger. Two rows of on-screen keys sit above the keyboard, and one of them is scrollback paging, so the same page-up and page-down moves are a tap away. A tab you scrolled up goes back to the bottom when you type in it, paste, drop a picture, choose a photo with the camera or photos key, or press a key that sends something, so you see what you put in.

In a session pmosh makes, Claude Code uses its classic renderer, so the conversation lands in tmux's history and scrolls under your finger. That is the scrollback these keys and gestures move through.

[pmosh](https://apps.apple.com/app/id6788939205) needs a server with SSH and tmux, and is $3.99 a month, $29.99 a year, or $39.99 once. On a computer, the mouse and keyboard routes above are the same tmux the phone shows; the phone only changes how you move through the history.

More: [tmux in five minutes](tmux-in-five-minutes.md) · [tmux on an iPhone: one terminal screen, or one tab per session](termius-ios-tmux.md)
