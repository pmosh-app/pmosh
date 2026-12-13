# AGENTS.md

The host programs: python3 3.8 or later, standard library only (Pillow and ffmpeg are optional, see README.md here).

- Run the tests: `python3 -m pytest host/tests` (needs pytest; the video tests need ffmpeg and tmux and skip themselves without them).
- The tests never touch a tmux server they did not start: a test that needs tmux starts its own server in a scratch folder.
