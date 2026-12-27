# What your agent can put on your phone

The program in a pmosh tab can do more than print text. An agent on your server (Claude Code, Codex or any other) or a script of your own can put a status line with buttons at the bottom of a tab, a notice at the top of the screen, a picture inside the chat, and pages of its own with rows that run something when you press them. Everything a button or a row runs is a program on your own server; the app sends it only which button was pressed, and only when you press it.

In Claude Code, the [plugin](../README.md#the-claude-code-plugin) brings this guide as a skill, so you can ask for it in your own words: "put a line at the bottom of this tab while the tests run, with a button that stops them". For another agent, give it the address of this page.

The rest of this page is written for the agent.

You are most likely an agent running on the server. By writing tmux options and small files there, you can put these on the person's phone:

1. a line at the bottom of a tab, in a colour, with an age that counts by itself
2. up to three buttons on that line that run a program of yours when the person taps one
3. a notice at the top of the screen, whichever tab is open
4. a picture inside the chat
5. a page: a tab of its own with cards, tables, and rows that run something when pressed
6. text on the phone's clipboard

For pmosh 1.5.65 and later. Any programming language will do. Nothing of pmosh's has to be installed.

## Before you start

- Is it pmosh? `tmux show-environment PMOSH_CLIENT` prints "PMOSH_CLIENT=pmosh/1.5.65 ..." in a session
  that pmosh has opened. "unknown variable": pmosh has not opened this session yet; what you write
  still shows up when it does.
- The tab's name: `tmux display -p -t "$TMUX_PANE" '#{session_name}'` (called TAB below).
- What the phone is set to, one line of JSON: `tmux show-options -t "=TAB:" -qv @pmosh_settings`
  ("pmosh" is the version, "device" the model, "settings" the switches of the app by their names).
  Nothing printed: pmosh has not opened this tab.
- Everything you put into a tmux option below is JSON in plain ASCII on ONE line: any other character
  as \uXXXX, and a dollar sign as \u0024 (tmux changes a bare one). Most JSON writers do the first by
  themselves. In a shell's single quotes an apostrophe is \u0027.
- Times are whole seconds since 1970.
- It is the person's screen. Ask once before you put something there that stays, take down what is
  over, and leave other programs' notices and pages alone.

## 1. A line at the bottom of a tab

```
tmux set-option -t "=TAB:" @pmosh_tab_line '{"v":1,"text":"tests running {age}","tone":"wait","since":1798400000,"mark":false}'
tmux set-option -t "=TAB:" -u @pmosh_tab_line        # takes it off
```

- text: 60 characters at most, and {age} takes up to 9. An iPhone held upright shows about 47 (with one
  short button about 39, with two about 30, with three about 21); the rest is cut with "...". Signs
  work too: \u25cf is a full circle, \u25cb an empty one, \u2713 a check, \u2717 a cross.
- {age}: the time since "since", counted on the phone in minutes, then hours, then days, in Roman
  numerals: "XII m" is twelve minutes. You never write the line again for the time to move.
- tone: "ok" blue, "wait" amber, "no" red, "none" grey.
- mark: true turns the tab's number amber, so the person sees which tab wants them; a tap on the tab
  count goes there. Use it only when you really need them.
- The line stays until you take it off or the session ends. So let the job that ends take it down or
  change it, not the next session of yours.
- 400 bytes at most. It reaches the phone within about a second.

## 2. Buttons on that line

One button is "button" (the word on it) and "act" (your name for what it does):

```
{"v":1,"text":"build failed","tone":"no","button":"retry","act":"retry-build"}
```

For two or three add "buttons", pairs of [word, act] drawn from left to right. The last pair must be
the same as "button" and "act":

```
{"v":1,"text":"build failed","tone":"no","buttons":[["show log","log"],["retry","retry-build"]],"button":"retry","act":"retry-build"}
```

- word: 1 to 12 ASCII characters. act: a-z, 0-9 and "-", 24 at most, a letter or digit first.
- A tap runs `~/.pmosh/tab-act TAB ACT SINCE` on this host (SINCE is the line's "since", or "-").
  You write that program. It must be executable, exit 0, and print this one line within 75 seconds:

```
{"v":1,"ok":true,"say":"build started"}
```

- say: 60 ASCII characters at most. The person sees it in the line's place for 3 seconds or more, also
  when your program changes or removes the line; in red when "ok" is false. With no such line, or
  another exit code, the person sees that there was no answer.
- It runs in the home folder, over the phone's own SSH connection, so it has no $TMUX and a short PATH:
  name every program by its full path, tmux too (`command -v tmux` in the tab prints it). With no -L or
  -S it reaches the person's usual tmux server.
- Start anything long detached, with its output closed: `nohup CMD >/dev/null 2>&1 &`
- The phone never sends a command, only those three words, and only when the person taps. Check them
  in your program. One tab-act serves every tab: if the file is there already, add to it.
- For buttons the tab's name must be of letters, digits, "_" and "-" (the names pmosh gives are).

## 3. A notice at the top of the screen

One tmux option for the whole host holds every notice:

```
tmux set-option -g @pmosh_top_row '{"v":1,"seq":17984000001,"items":[{"id":"deploy","tag":"site","text":"Deploy finished","lvl":0,"at":1798400000,"until":1798400900}]}'
```

- seq: must grow with every change. Tenths of a second since 1970 work.
- items: 24 at most. The phone shows one at a time and goes through them; one that is new or changed
  comes up at once. Each needs an "id" and a "text"; the rest may be left out.
- id: a later notice with the same id takes its place. text: 400 characters at most. tag: a short
  label before it, 16 at most. color: the tag's, as "#30d158".
- lvl: 0 a notice, 1 wants the person (amber), 2 something broke (red). at: when you posted it.
- until: when the phone takes it down by itself; 0 or left out = it stays until you take it off.
- You replace the whole list each time, so read it first (`tmux show-options -gqv @pmosh_top_row`),
  keep the notices that are not yours and drop those whose "until" has passed. "items":[] clears it.
- Did it arrive? After 2 or 3 seconds `tmux show-options -gqv @pmosh_top_row_ack` prints your seq and
  one word: "SEQ shown TIME", "SEQ held TIME" (pmosh is not in front; it shows when it is) or
  "SEQ off TIME" (the person switched the row off). Nothing, or an older seq: no phone is connected.

## 4. A picture inside the chat

1. Pick an id of 6 to 32 characters, a-z and 0-9, and make the folder ~/.pmosh/outbox/ID/
2. Put the picture there as 01.png or 01.jpg (more of them: 02.png ...). 24 pictures and 24 MB at most;
   about 2400 pixels on the long side is plenty.
3. Write ~/.pmosh/outbox/ID/meta.json, one line, last:

```
{"v":1,"id":"ID","created":1798400000,"pics":[{"file":"01.png","name":"chart.png","w":1200,"h":800,"bytes":48211}],"caption":"Response times this week","from":{"session":"TAB"}}
```

   w and h are its size in pixels, bytes the file's exact size, caption the words drawn under the
   picture (it may be left out), from the tab it is for. With several pictures give each a
   "label": "A", "B" ...
4. Write this row where the picture should be, in your reply or in the output of a command:

```
pmosh-pic:ID Response times
```

   One space and some words must follow the id. The row stands on a line of its own with a blank line
   before it, at most five spaces in: not in a list, not in a code block, not as a reply's first line.

The phone fetches the folder over its own SSH connection when the row comes onto its screen, and draws
the picture under it. `tmux show-options -p -t "$TMUX_PANE" -qv @pmosh_pic_place_ID` then prints
"scroll TIME". Keep the folder for two weeks or so: the person may open the picture again.

## 5. A page

A page is a tab of its own that you write and the phone draws. Two parts: the page's file, and one
tmux option that says which pages this host has.

```
~/.pmosh/pages/NAME.json        (NAME: a-z, 0-9 and "-", 40 at most, a letter or digit first)
```

```
{"v":2,"title":"Deploys","subtitle":"two services","updated":1798400000,
 "cards":[{"title":"api","pill":"live","tone":"ok","since":1798390000,
   "blocks":[{"row":"Version","value":"2.4.1"},
             {"row":"Certificate","until":1799000000},
             {"text":"No errors in the last hour.","label":"Health","tone":"ok"},
             {"mono":["12:01 started","12:02 healthy"],"label":"Log"},
             {"table":[["","p50","p99"],["api","21 ms","140 ms"]],"label":"Times"},
             {"picture":"ID","label":"Traffic"},
             {"note":"Times are UTC."},
             {"action":"rollback","label":"Roll back to 2.4.0","glyph":"bolt","tone":"no","ask":"Roll api back to 2.4.0?"},
             {"input":"note","label":"Add a note","placeholder":"what happened","button":"Save"}]}]}
```

```
tmux set-option -g @pmosh_pages '{"v":1,"seq":17984000001,"pages":[{"name":"deploys","title":"Deploys","rev":17984000001,"updated":1798400000}]}'
```

- The file may be on several lines and in UTF-8; the tmux option may not. Raise "rev" whenever the file
  changes and "seq" whenever the option does (tenths of a second since 1970 work for both). An open
  page then changes by itself.
- Keep the pages that are not yours in the option (24 at most). A page goes away when it leaves it.
- The person opens it from the list that comes up when + is held, or by tapping this row, which you
  write in your reply or a command prints, on a line of its own like a picture's:

```
pmosh-page:deploys Deploys
```

- A page needs its cards; every other key may be left out, and the phone skips what it does not know.
- A block is known by its first key: row, text, quote (a list of lines), mono (a list of lines), note,
  action, input, picture (an id from part 4), table (first row = the header; 6 columns, 40 rows).
- tone, on a page, a card or a block: the four of part 1. pill: a short word in the tone's colour.
- since and until, on a card, a row or a text: drawn as "4 h 12 min" and "6 days left", and the phone
  counts them on.
- glyph, on a page, a card or an action: check clock x minus bell bolt doc chart flag gear heart star
  shield person cart dollar calendar globe terminal speech list pin house car key.
- 262,144 bytes a page, 40 cards, 40 blocks a card, 2,000 characters a string, 60 in the title.
- A press on an action, or on an input's button, runs this on the host:

```
~/.pmosh/pages/.act NAME ID REV TAB INPUT
```

  NAME is the page, ID the action's or the input's own name (formed like a page's name), REV the rev the
  phone drew, TAB the terminal tab last in front or "-", INPUT the typed text in base64 or "-". You
  write that program, by the rules of part 2 (executable, exit 0, one file for every page), and it
  prints one line within 60 seconds; say may have 200 characters:

```
{"v":1,"ok":true,"say":"rolled back"}
```

  "ask" makes the phone ask first. The phone sends those five words and never a command, only on a
  press. Check them, and run only what your own list names.
- Did the person see it? `tmux show-options -gqv @pmosh_page_seen` prints "NAME REV TIME" once a page
  has been on the screen.

## 6. Text on the phone's clipboard

A program copies with OSC 52 and pmosh puts the text on the phone's clipboard. Claude Code's /copy does
this already. From a tool shell that is not the pane's own terminal:

```
printf '\033]52;c;%s\033\\' "$(printf '%s' 'TEXT' | base64 | tr -d '\n')" > "$(tmux display -p -t "$TMUX_PANE" '#{pane_tty}')"
```

- UTF-8 text up to 1 MiB. Sent while pmosh is not on screen, it lands when the person comes back.
- pmosh never answers a read, so nothing on the phone's clipboard can be seen from here.
- When you hand the person a link, a command or a code they will paste, copy it in the same turn.

## What comes from the phone

- Photos and videos from the camera and photos keys arrive in ~/.pmosh/inbox, and pmosh types their
  paths into the tab.
- A program that rings the terminal bell turns its tab's number amber while the person is elsewhere.
