# The programs for your server

Three programs: `show` and `show-in-reply` put a picture, a video or a sound into a pmosh tab, and `pmosh-alert` sends an alert to your phone when an agent needs you and nobody is at the terminal. Each is one python3 file with no package to install (python3 3.8 or later). They need tmux, and `show` and `show-in-reply` need pmosh attached to the session. With Pillow installed, `show` turns a photo upright and sizes it for the phone; for a video or a sound it needs ffmpeg and ffprobe.

## Install

With nothing but python3, from GitHub:

```
python3 -c 'import urllib.request as u; exec(u.urlopen("https://raw.githubusercontent.com/pmosh-app/pmosh/main/host/install.py").read())'
```

or from a copy of this repository: `python3 host/install.py`. Either puts `show`, `show-in-reply` and `pmosh-alert` in `~/.local/bin` and says so when that folder is not on your PATH. `--dir DIR` puts them in another folder. It does not replace a file of the same name that is another program unless you add `--force`.

With the Claude Code plugin on, Claude Code puts the plugin's `bin/` folder, which holds `show` and `show-in-reply`, on the PATH of its Bash tool, and nothing has to be installed for them. In a test of Claude Code 2.1.260 on 2026-12-13 that folder came last on the PATH, so a program named `show` or `show-in-reply` that comes earlier on the PATH runs in its place for Claude Code's Bash tool. `show-in-reply` itself starts the `show` that stands in its own folder, whatever else is on the PATH. The plugin's hook starts the plugin's own copy of `pmosh-alert`, which is not on that PATH; to set the alerts up, install it as above and run `pmosh-alert --setup` once.

## show

**What it does.** `show FILE` puts the picture in the pmosh tab it runs in. The file goes to `~/.pmosh/outbox/<id>/` on the server, and a short escape to the pane's terminal tells pmosh to fetch it over its SSH connection; the picture's bytes never pass through the terminal. It prints a line `pmosh-pic:<id> NAME WxH`; in pmosh a tap on that line opens the picture again while the server keeps it (14 days). Then it waits up to 4 seconds for pmosh to say that the picture arrived, and prints what it heard.

- `show a.png b.jpg` sends two pictures as one group, lettered A and B.
- `show -c "the chart" chart.png` adds a caption.
- `show https://example.org/photo.jpg` fetches the picture first; `cmd | show -` reads it from stdin.
- `show --sheet *.jpg` makes one lettered sheet of them (needs Pillow).
- `show clip.mp4` sends a video: pmosh draws its poster with a play mark and plays it at a tap. `show song.m4a` sends a sound the same way, with a picture of its shape.
- `show --session NAME FILE` sends it to another tab, by its tmux session name.
- `show --list` lists what the outbox holds; `show --help` lists the rest.

**Try it.** In a pmosh tab, at a shell prompt, run `show` with any PNG or JPEG file. The picture appears under the `pmosh-pic:` line. In a tab that is not open in pmosh, `show` still puts the picture in the outbox and says so: "tab work is not open in pmosh, so nothing shows it now; the picture is kept, and a tap on the pmosh-pic line opens it once the tab is open in pmosh".

**Remove it.** `python3 host/install.py --remove` (or the one-line install with `--remove` after it) deletes the installed files (`show`, `show-in-reply` and `pmosh-alert`) and nothing else. The pictures it sent are in `~/.pmosh/outbox`; delete that folder to remove them sooner than the 14 days.

## show-in-reply

**What it does.** In a tab where Claude Code runs, the output of a tool call is above Claude Code's reply. `show-in-reply FILE` puts the picture in the outbox without announcing it and prints a row to write into the reply instead:

```
reply-row: pmosh-pic:<id> NAME WxH
```

The text after `reply-row: ` goes in the reply on a row of its own, with a blank line before and after it, not as the reply's first row and not inside a list. pmosh finds that row in the tab, fetches the picture and draws it under the row. A video or a sound goes the same way. It also starts a watcher that runs for at most 15 minutes and announces the picture if pmosh has not placed it after its row came into the pane; its log is `/tmp/reply-pics-watch.log`.

**Try it.** With the plugin on, type `/pmosh:show FILE` in Claude Code. Without the plugin, ask Claude Code to run `show-in-reply FILE` and to put the row it prints into its reply.

**Remove it.** As for `show`: `python3 host/install.py --remove`.

## pmosh-alert

**What it does.** At an event of an agent (the turn ended, it is about to ask for permission, it waits for your answer) `pmosh-alert` sends one alert through the notification service set in `~/.pmosh/alert.conf`: ntfy, Pushover, or a command of your own. It sends only when nobody is at the terminal (no client attached to the tmux server, or tmux's last activity of every client 60 seconds old or more; keys typed in pmosh do not change that time), and not more than one alert for one tmux session in 120 seconds unless the kind changed. The alert's title is `pmosh · <host>` and its line `<session>: <kind>`; nothing of the terminal's content is sent. The plugin's hook starts it; any other agent or script runs `pmosh-alert --event finished|permission|waits` or `pmosh-alert "your own line"` in its pane. Each send or failure is a line in `~/.pmosh/alert.log`.

**Try it.** `pmosh-alert --setup ntfy` makes a random topic and prints it; subscribe to it in the ntfy app, then run `pmosh-alert --test`. `pmosh-alert --off` and `--on` stop and start it. The whole guide: [Alerts on the lock screen](../docs/alerts-on-the-lock-screen.md).

**Remove it.** As for `show`: `python3 host/install.py --remove`. Delete `~/.pmosh/alert.conf` to stop the alerts while the program stays.

## Tests

`python3 -m pytest host/tests` from the repository root (needs pytest). The tests that need tmux start their own tmux server in a scratch folder; the video tests need ffmpeg and skip themselves without it. One test of `pmosh-alert` waits 61 seconds, for its 60-second rule.
