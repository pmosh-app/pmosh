---
name: show
description: Show a picture, a video or a sound in the pmosh tab this session runs in, inside the reply. For a session that runs in tmux and is read in the pmosh app on an iPhone or iPad.
argument-hint: FILE [FILE...]
disable-model-invocation: true
allowed-tools: Bash(show-in-reply *)
---

Show these files in the pmosh tab this session runs in: $ARGUMENTS

1. Run `show-in-reply` with the Bash tool, the files after it as given. For a caption, put `-c "TEXT"` before the files.
2. The command prints one line that starts with `reply-row: ` for each picture. Write the text after `reply-row: ` in your reply, on a row of its own, with a blank line before it and after it. It is never the first row of the reply and never inside a list.
3. If the command prints an error instead (for example "not inside a tmux pane"), say what it printed in one sentence and stop.

The pmosh app draws each picture under its row in the reply. A video or a sound is drawn as a picture with a play mark, and a tap plays it.
