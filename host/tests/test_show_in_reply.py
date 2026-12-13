"""show-in-reply with a video: python3 -m pytest host/tests/test_show_in_reply.py

Videos (11/30): `show-in-reply FILE` puts a picture's row in the reply text of a Claude Code tab
(host/pmosh-show-in-reply, installed as show-in-reply). A video goes the same way: `show` makes its
entry, the same row comes back, and the video's own options are handed to `show` as they are. The script runs here as
it runs for a session: a subprocess with $TMUX and $TMUX_PANE naming a pane, `show` on its PATH; the pane is in a tmux
server of the test's own (in its own TMUX_TMPDIR, a bare shell, no profile), the outbox and the watcher's log scratch
files. Test media made by ffmpeg here.
"""
import json
import os
import shutil
import subprocess
import time

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.environ.get("PMOSH_SHOW_IN_REPLY_SCRIPT") or os.path.join(HERE, "pmosh-show-in-reply")
SHOW = os.environ.get("PMOSH_SHOW_SCRIPT") or os.path.join(HERE, "pmosh-show")
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
pytestmark = pytest.mark.skipif(not os.access(FFMPEG, os.X_OK) or not shutil.which("tmux"),
                                reason="needs ffmpeg and tmux on this host")


@pytest.fixture
def box(tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    os.symlink(SHOW, str(bin_dir / "show"))
    (tmp_path / "tmux").mkdir()
    socket = str(tmp_path / "tmux" / "scratch")
    base = dict(os.environ, TMUX_TMPDIR=str(tmp_path / "tmux"), CLAUDE_CODE_RUNNING="1")
    base.pop("TMUX", None)
    base.pop("TMUX_PANE", None)

    def tmux(*args):
        r = subprocess.run(["tmux", "-S", socket] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=base,
                           timeout=10)
        assert r.returncode == 0, r.stderr
        return r.stdout.decode().strip()

    tmux("new-session", "-d", "-s", "main3", "-x", "120", "-y", "30", "-e", "CLAUDE_CODE_RUNNING=1",
         "bash --noprofile --norc -i")
    tmux("set-option", "-t", "=main3:", "@client_app", "pmosh")
    pane = tmux("display-message", "-p", "-t", "=main3:", "#{pane_id}")
    env = dict(base, PATH=str(bin_dir) + os.pathsep + os.environ.get("PATH", ""), TMUX="%s,1,0" % socket,
               TMUX_PANE=pane, PMOSH_OUTBOX=str(tmp_path / "outbox"), SHOW_IN_REPLY_LOG=str(tmp_path / "watch.log"))
    yield {"tmp": tmp_path, "env": env, "tmux": tmux, "pane": pane}
    subprocess.run(["tmux", "-S", socket, "kill-server"], env=base, stderr=subprocess.DEVNULL)
    # The watcher this test's script started ends by itself (15 min at most, or 33 s after the row was seen): end it
    # here, found by its exact arguments (this tree's script, --watch, this test's own pane), never by a pattern.
    for pid in watchers(pane):
        try:
            os.kill(pid, 15)
        except OSError:
            pass


def watchers(pane):
    """The pids of the watchers this tree's script started for `pane`: argv[1:3] exactly (script, --watch, pane)."""
    found = []
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            with open("/proc/%s/cmdline" % d, "rb") as f:
                argv = f.read().split(b"\0")
        except OSError:
            continue
        args = [a.decode("utf-8", "replace") for a in argv]
        if os.path.realpath(SCRIPT) in args[:2] and "--watch" in args[:3] and pane in args[:4]:
            i = args.index("--watch")
            if i + 1 < len(args) and args[i + 1] == pane and os.path.realpath(args[i - 1]) == os.path.realpath(SCRIPT):
                found.append(int(d))
    return found


def clip(path):
    subprocess.run([FFMPEG, "-hide_banner", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i",
                    "testsrc2=size=320x568:rate=30:duration=3", "-f", "lavfi", "-i",
                    "sine=frequency=440:sample_rate=44100:duration=3", "-c:v", "libx264", "-crf", "30", "-pix_fmt",
                    "yuv420p", "-c:a", "aac", "-movflags", "+faststart", path], check=True)
    return path


def reply(box, *args):
    r = subprocess.run([SCRIPT] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=box["env"], timeout=120)
    return r.returncode, r.stdout.decode(), r.stderr.decode()


def meta(box, pid):
    with open(os.path.join(box["env"]["PMOSH_OUTBOX"], pid, "meta.json")) as f:
        return json.loads(f.readline())


def test_a_video_gives_the_reply_its_row(box):
    src = clip(str(box["tmp"] / "Funny Clip_1.mp4"))
    rc, out, err = reply(box, "-c", "the clip", src)
    assert rc == 0, err
    lines = out.splitlines()
    assert len(lines) == 2
    assert lines[0].startswith("reply-row: pmosh-pic:") and lines[0].endswith(" funny-clip-1.mp4 320x568")
    assert lines[1].startswith("in the reply: the text after 'reply-row: '")
    pid = lines[0].split("pmosh-pic:")[1].split()[0]
    m = meta(box, pid)
    assert m["caption"] == "the clip" and m["from"] == {"session": "main3"}
    v = m["pics"][0]["video"]
    assert (v["file"], v["sound"], v["w"], v["h"]) == ("v01.mp4", True, 320, 568)
    assert "loop" not in v


def test_another_show_earlier_on_the_path_is_not_the_one_that_runs(box):
    # A program of another maker named `show` stands first on the PATH; the row still comes from the show beside the
    # script (in this tree: pmosh-show).
    other = box["tmp"] / "other-bin"
    other.mkdir()
    fake = other / "show"
    fake.write_text("#!/bin/sh\necho 'this is another show' >&2\nexit 3\n")
    fake.chmod(0o755)
    env = dict(box["env"], PATH=str(other) + os.pathsep + box["env"]["PATH"])
    src = clip(str(box["tmp"] / "clip.mp4"))
    r = subprocess.run([SCRIPT, src], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=120)
    assert r.returncode == 0, r.stderr
    assert r.stdout.decode().splitlines()[0].startswith("reply-row: pmosh-pic:")
    assert b"another show" not in r.stderr


def test_the_videos_options_go_to_show(box):
    src = clip(str(box["tmp"] / "a.mp4"))
    rc, out, err = reply(box, "--loop", "--from", "1.5", "--mix", src)
    assert rc == 0, err
    pid = out.splitlines()[0].split("pmosh-pic:")[1].split()[0]
    v = meta(box, pid)["pics"][0]["video"]
    assert (v.get("loop"), v.get("start"), v.get("mix")) == (True, 1.5, True)


def test_what_show_refuses_comes_back_in_one_line(box):
    txt = box["tmp"] / "notes.txt"
    txt.write_text("not a video")
    rc, out, err = reply(box, str(txt))
    assert rc == 1 and out == ""
    assert err.count("\n") == 1 and "notes.txt: not a picture, a video or a sound" in err


def test_the_watcher_announces_a_video_whose_row_reached_the_pane(box):
    src = clip(str(box["tmp"] / "b.mp4"))
    rc, out, err = reply(box, src)
    assert rc == 0, err
    row = out.splitlines()[0][len("reply-row: "):]
    pid = row.split()[0].split(":", 1)[1]
    # The reply's row reaches the tab's pane (here: printed in the scratch pane's shell).
    box["tmux"]("send-keys", "-t", box["pane"], "printf '%s\\n' '" + row + "'", "Enter")
    log = box["tmp"] / "watch.log"
    deadline = time.time() + 30
    while time.time() < deadline:
        text = log.read_text() if log.exists() else ""
        if "show --again said" in text:
            break
        time.sleep(0.5)
    text = log.read_text()
    assert "the row of %s is in the pane" % pid in text
    assert "%s has no mark 8 s after the first row: announcing it" % pid in text
