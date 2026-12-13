"""pmosh-show's videos and sounds: python3 -m pytest host/tests/test_show_video.py

Videos and sounds (11/30). A video goes out as a
picture entry: its poster is the entry's picture (01.jpg), the video a file beside it (v01.mp4) named in the poster's
record (`"video": {...}`). What the app reads of it is held to the real script by the app's own tests; this file covers what only the script does: what a file
is, when it goes as it is and when it is made playable or sized, the poster, the record, the cap, the refusals, the two
lines a session gets back, and --list / --again / --session.

Every test video and sound here is made by ffmpeg in the test itself (testsrc2, a sine tone): no file of another
person's making. No tmux of anyone's is touched: PMOSH_OUTBOX is a scratch outbox, PMOSH_SHOW_TTY a file standing in for
the pane's terminal, TMUX_TMPDIR a scratch folder (so a tmux the script starts or asks can only be a scratch one), and
the tests that need tmux start their own server there (`tmux -L` is not used: the script asks the server its $TMUX names).
"""
import importlib.machinery
import importlib.util
import json
import os
import shutil
import subprocess
import threading
import time

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_loader = importlib.machinery.SourceFileLoader("pmosh_show_video", os.environ.get("PMOSH_SHOW_SCRIPT") or os.path.join(HERE, "pmosh-show"))
_spec = importlib.util.spec_from_loader("pmosh_show_video", _loader)
show = importlib.util.module_from_spec(_spec)
_loader.exec_module(show)

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
FFPROBE = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"
needs_ffmpeg = pytest.mark.skipif(not (os.access(FFMPEG, os.X_OK) and os.access(FFPROBE, os.X_OK)),
                                  reason="no ffmpeg / ffprobe on this host")
pytestmark = needs_ffmpeg

try:
    from PIL import Image
    HAVE_PIL = True
except Exception:
    HAVE_PIL = False


def ff(*args):
    subprocess.run([FFMPEG, "-hide_banner", "-nostdin", "-v", "error", "-y"] + list(args), check=True)


def make(path, kind):
    """The test media, by kind: each a few seconds of testsrc2 and a 440 Hz sine."""
    src = ["-f", "lavfi", "-i", "testsrc2=size=320x568:rate=30:duration=3",
           "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=44100:duration=3"]
    if kind == "ok":            # playable, within the limits, index first: goes as it is
        ff(*src, "-c:v", "libx264", "-crf", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k",
           "-movflags", "+faststart", path)
    elif kind == "moov-end":    # the same, its index after its media
        ff(*src, "-c:v", "libx264", "-crf", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k", path)
    elif kind == "big":         # 1080p at 10 Mbit/s: over the long edge and the rate
        ff("-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30:duration=3", "-f", "lavfi", "-i",
           "sine=frequency=440:sample_rate=48000:duration=3", "-c:v", "libx264", "-b:v", "10M", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-movflags", "+faststart", path)
    elif kind == "sixty":       # 60 frames a second
        ff("-f", "lavfi", "-i", "testsrc2=size=640x360:rate=60:duration=3", "-f", "lavfi", "-i",
           "sine=frequency=440:duration=3", "-c:v", "libx264", "-crf", "30", "-pix_fmt", "yuv420p", "-c:a", "aac",
           "-movflags", "+faststart", path)
    elif kind == "turned":      # a landscape stream shown a quarter turned (a phone held upright)
        tmp = path + ".src.mp4"
        make(tmp, "sixty")
        ff("-display_rotation:v:0", "90", "-i", tmp, "-c", "copy", path)
        os.unlink(tmp)
    elif kind == "webm":        # VP9 + Opus: the phone plays neither
        ff(*src, "-c:v", "libvpx-vp9", "-b:v", "300k", "-c:a", "libopus", path)
    elif kind == "mkv":         # H.264 + AAC in Matroska: the streams are fine, the file is not
        ff(*src, "-c:v", "libx264", "-crf", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", path)
    elif kind == "hev1":        # HEVC tagged hev1: only the tag is in the way
        ff(*src, "-c:v", "libx265", "-x265-params", "log-level=error", "-tag:v", "hev1", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-movflags", "+faststart", path)
    elif kind == "silent":      # no sound at all
        ff("-f", "lavfi", "-i", "testsrc2=size=320x568:rate=30:duration=3", "-c:v", "libx264", "-crf", "30",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", path)
    elif kind in ("m4a", "mp3", "wav"):
        codec = {"m4a": ["-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart"], "mp3": ["-c:a", "libmp3lame"],
                 "wav": []}[kind]
        ff("-f", "lavfi", "-i", "sine=frequency=440:sample_rate=44100:duration=3", *codec, path)
    else:
        raise ValueError(kind)
    return path


@pytest.fixture(scope="session")
def media(tmp_path_factory):
    d = tmp_path_factory.mktemp("media")
    names = {"ok": "ok.mp4", "moov-end": "moov-end.mp4", "big": "big1080.mp4", "sixty": "sixty.mp4",
             "turned": "turned.mov", "webm": "clip.webm", "mkv": "clip.mkv", "hev1": "hev1.mp4", "silent": "silent.mp4",
             "m4a": "tone.m4a", "mp3": "tone.mp3", "wav": "tone.wav"}
    return {k: make(str(d / v), k) for k, v in names.items()}


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("PMOSH_OUTBOX", str(tmp_path / "outbox"))
    monkeypatch.setenv("PMOSH_SHOW_TTY", str(tmp_path / "tty.out"))
    monkeypatch.setenv("TMUX_TMPDIR", str(tmp_path / "tmux"))
    (tmp_path / "tmux").mkdir()
    monkeypatch.delenv("TMUX", raising=False)
    monkeypatch.delenv("TMUX_PANE", raising=False)
    return tmp_path


def run(args, capsys):
    rc = show.main(args)
    out = capsys.readouterr()
    return rc, out.out, out.err


def said(err):
    """stderr without the program's own name in front (`show: ` installed, the test runner's name here)."""
    return err.split(": ", 1)[1] if ": " in err else err


def entry(env, out):
    pid = out.split()[0].split(":", 1)[1]
    with open(env / "outbox" / pid / "meta.json") as f:
        return pid, json.loads(f.readline())


def probe(path):
    r = subprocess.run([FFPROBE, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path],
                       stdout=subprocess.PIPE, check=True)
    return json.loads(r.stdout)


def streams(info, kind):
    return [s for s in info["streams"] if s["codec_type"] == kind]


def stream_md5(path, which):
    """The md5 of one stream's packets, copied out as they are: equal = the same frames, nothing made again."""
    r = subprocess.run([FFMPEG, "-hide_banner", "-v", "error", "-i", path, "-map", "0:%s:0" % which, "-c", "copy",
                        "-f", "md5", "-"], stdout=subprocess.PIPE, check=True)
    return r.stdout.decode().strip()


def boxes(path):
    import struct
    order = []
    with open(path, "rb") as f:
        while True:
            h = f.read(8)
            if len(h) < 8:
                return order
            size, kind = struct.unpack(">I4s", h)
            order.append(kind.decode("latin-1"))
            if size == 1:
                size = struct.unpack(">Q", f.read(8))[0]
                f.seek(size - 16, 1)
            elif size == 0:
                return order
            else:
                f.seek(size - 8, 1)


# ---------------------------------------------------------------------------------------------
# What goes out, and how

def test_a_playable_video_within_the_limits_goes_byte_for_byte(env, media, capsys):
    rc, out, err = run([media["ok"]], capsys)
    assert rc == 0, err
    pid, meta = entry(env, out)
    data = open(media["ok"], "rb").read()
    assert open(env / "outbox" / pid / "v01.mp4", "rb").read() == data
    pic = meta["pics"][0]
    poster = os.path.getsize(env / "outbox" / pid / "01.jpg")
    assert pic == {"file": "01.jpg", "name": "ok.mp4", "w": 320, "h": 568, "bytes": poster,
                   "video": {"v": 1, "file": "v01.mp4", "bytes": len(data), "seconds": 3.0, "w": 320, "h": 568,
                             "sound": True}}
    assert sorted(os.listdir(env / "outbox" / pid)) == ["01.jpg", "meta.json", "v01.mp4"]
    # The two lines a picture gives: the row, and (no tab here) where it went.
    assert out.splitlines() == ["pmosh-pic:%s ok.mp4 320x568" % pid, "sent to pmosh tab test"]
    # The pane gets the same reference a picture gets, the poster's size in it.
    assert (env / "tty.out").read_bytes() == ("\033]1337;pmosh-show=%s:320x568:1:u\a" % pid).encode()


def test_a_playable_video_with_its_index_at_the_end_gets_the_index_first_and_the_same_frames(env, media, capsys):
    assert boxes(media["moov-end"]).index("moov") > boxes(media["moov-end"]).index("mdat")
    rc, out, err = run([media["moov-end"]], capsys)
    assert rc == 0, err
    pid, meta = entry(env, out)
    v = str(env / "outbox" / pid / "v01.mp4")
    assert boxes(v).index("moov") < boxes(v).index("mdat"), "the index comes first: it plays as it arrives"
    assert stream_md5(v, "v") == stream_md5(media["moov-end"], "v"), "the same video frames, none made again"
    assert stream_md5(v, "a") == stream_md5(media["moov-end"], "a")


def test_a_video_larger_than_the_phone_shows_is_sized(env, media, capsys):
    rc, out, err = run([media["big"]], capsys)
    assert rc == 0, err
    pid, meta = entry(env, out)
    v = str(env / "outbox" / pid / "v01.mp4")
    info = probe(v)
    vs, au = streams(info, "video")[0], streams(info, "audio")[0]
    assert (vs["codec_name"], vs["codec_tag_string"], vs["pix_fmt"]) == ("h264", "avc1", "yuv420p")
    assert (vs["width"], vs["height"]) == (1280, 720)
    assert au["codec_name"] == "aac"
    assert int(info["format"]["bit_rate"]) <= (show.VIDEO_KBPS + show.SOUND_KBPS) * 1000 * 1.15
    assert boxes(v).index("moov") < boxes(v).index("mdat")
    assert meta["pics"][0]["w"] == 1280 and meta["pics"][0]["h"] == 720
    assert meta["pics"][0]["video"]["w"] == 1280 and meta["pics"][0]["video"]["h"] == 720
    assert out.splitlines()[0] == "pmosh-pic:%s big1080.mp4 1280x720" % pid


def test_a_video_over_thirty_frames_a_second_is_made_thirty(env, media, capsys):
    rc, out, err = run([media["sixty"]], capsys)
    assert rc == 0, err
    pid, _meta = entry(env, out)
    vs = streams(probe(str(env / "outbox" / pid / "v01.mp4")), "video")[0]
    assert vs["avg_frame_rate"] == "30/1"


def test_a_turned_video_is_upright_and_its_poster_too(env, media, capsys):
    rc, out, err = run([media["turned"]], capsys)
    assert rc == 0, err
    pid, meta = entry(env, out)
    vs = streams(probe(str(env / "outbox" / pid / "v01.mp4")), "video")[0]
    assert (vs["width"], vs["height"]) == (360, 640)
    assert not [sd for sd in vs.get("side_data_list") or [] if sd.get("rotation")], "no turn left to apply"
    assert (meta["pics"][0]["w"], meta["pics"][0]["h"]) == (360, 640)
    pv = streams(probe(str(env / "outbox" / pid / "01.jpg")), "video")[0]
    assert (pv["width"], pv["height"]) == (360, 640)


def test_vp9_and_opus_in_webm_are_made_h264_and_aac_in_mp4(env, media, capsys):
    rc, out, err = run([media["webm"]], capsys)
    assert rc == 0, err
    pid, meta = entry(env, out)
    assert meta["pics"][0]["video"]["file"] == "v01.mp4"
    info = probe(str(env / "outbox" / pid / "v01.mp4"))
    assert streams(info, "video")[0]["codec_name"] == "h264" and streams(info, "audio")[0]["codec_name"] == "aac"


def test_h264_in_matroska_goes_as_the_same_streams_in_mp4(env, media, capsys):
    rc, out, err = run([media["mkv"]], capsys)
    assert rc == 0, err
    pid, _meta = entry(env, out)
    v = str(env / "outbox" / pid / "v01.mp4")
    assert "mp4" in probe(v)["format"]["format_name"]
    assert stream_md5(v, "v") == stream_md5(media["mkv"], "v")


def test_hevc_tagged_hev1_gets_the_hvc1_tag_and_the_same_frames(env, media, capsys):
    rc, out, err = run([media["hev1"]], capsys)
    assert rc == 0, err
    pid, _meta = entry(env, out)
    v = str(env / "outbox" / pid / "v01.mp4")
    assert streams(probe(v), "video")[0]["codec_tag_string"] == "hvc1"
    assert stream_md5(v, "v") == stream_md5(media["hev1"], "v")


def test_a_video_without_sound_says_so(env, media, capsys):
    rc, out, err = run([media["silent"]], capsys)
    assert rc == 0, err
    _pid, meta = entry(env, out)
    assert meta["pics"][0]["video"]["sound"] is False


@pytest.mark.parametrize("kind", ["m4a", "mp3", "wav"])
def test_a_sound_gets_a_picture_of_its_shape_and_goes_as_aac_in_m4a(env, media, capsys, kind):
    rc, out, err = run([media[kind]], capsys)
    assert rc == 0, err
    pid, meta = entry(env, out)
    pic = meta["pics"][0]
    assert (pic["w"], pic["h"]) == show.SOUND_POSTER
    assert pic["video"]["file"] == "v01.m4a"
    assert pic["video"]["sound"] is True and (pic["video"]["w"], pic["video"]["h"]) == (0, 0)
    assert 2.9 <= pic["video"]["seconds"] <= 3.1
    info = probe(str(env / "outbox" / pid / "v01.m4a"))
    assert [s["codec_name"] for s in info["streams"]] == ["aac"]
    pv = streams(probe(str(env / "outbox" / pid / "01.jpg")), "video")[0]
    assert (pv["width"], pv["height"]) == show.SOUND_POSTER
    if kind == "m4a":
        assert open(str(env / "outbox" / pid / "v01.m4a"), "rb").read() == open(media["m4a"], "rb").read()


def test_a_file_that_is_neither_is_one_plain_line(env, capsys):
    txt = env / "notes.txt"
    txt.write_text("hello, not a video\n")
    rc, out, err = run([str(txt)], capsys)
    assert rc == 1 and out == ""
    assert err.count("\n") == 1 and said(err).startswith("notes.txt: not a picture, a video or a sound")
    assert not (env / "tty.out").exists()
    assert not (env / "outbox").exists() or not os.listdir(env / "outbox")


def test_over_the_cap_is_refused_in_one_line_naming_the_size(env, media, capsys, monkeypatch):
    monkeypatch.setattr(show, "VIDEO_CAP", 100 * 1024)
    rc, out, err = run([media["ok"]], capsys)
    size = os.path.getsize(media["ok"]) / 1048576.0
    assert rc == 1 and out == ""
    assert said(err) == "ok.mp4: %.1f MB after sizing is over the 0 MB a video may be\n" % size
    assert not (env / "outbox").exists() or not os.listdir(env / "outbox")
    assert not (env / "tty.out").exists()


def test_keep_sends_what_the_phone_plays_as_it_is_and_refuses_what_it_does_not(env, media, capsys):
    rc, out, err = run(["--keep", media["big"]], capsys)
    assert rc == 0, err
    pid, meta = entry(env, out)
    assert open(env / "outbox" / pid / "v01.mp4", "rb").read() == open(media["big"], "rb").read()
    assert (meta["pics"][0]["video"]["w"], meta["pics"][0]["video"]["h"]) == (1920, 1080)
    assert (meta["pics"][0]["w"], meta["pics"][0]["h"]) == (1280, 720), "the poster at the scroll's size"
    rc, out, err = run(["--keep", media["webm"]], capsys)
    assert rc == 1 and out == ""
    assert said(err) == ("clip.webm: the phone does not play it as it is (a MATROSKA file); without --keep show "
                         "makes it playable\n")


def test_the_hosts_values_go_in_the_record(env, media, capsys):
    rc, out, err = run(["--loop", "--from", "1.5", "--mix", media["silent"]], capsys)
    assert rc == 0, err
    _pid, meta = entry(env, out)
    v = meta["pics"][0]["video"]
    assert list(v) == ["v", "file", "bytes", "seconds", "w", "h", "sound", "loop", "start", "mix"]
    assert (v["loop"], v["start"], v["mix"]) == (True, 1.5, True)
    rc, out, err = run([media["silent"]], capsys)
    _pid, meta = entry(env, out)
    assert "loop" not in meta["pics"][0]["video"] and "start" not in meta["pics"][0]["video"]
    assert "mix" not in meta["pics"][0]["video"], "each value left out for its default"


@pytest.mark.skipif(not HAVE_PIL, reason="Pillow is not installed")
def test_the_poster_is_the_hosts_own(env, media, capsys):
    red = env / "red.png"
    Image.new("RGB", (400, 300), (200, 30, 40)).save(red)
    rc, out, err = run(["--poster", str(red), media["silent"]], capsys)
    assert rc == 0, err
    pid, meta = entry(env, out)
    im = Image.open(env / "outbox" / pid / "01.jpg").convert("RGB")
    assert im.size == (320, 568), "filled to the video's shape"
    r, g, b = im.getpixel((160, 284))
    assert abs(r - 200) < 12 and abs(g - 30) < 12 and abs(b - 40) < 12
    # The frame at a second of the host's choosing: the frame ffmpeg itself gives there.
    rc, out, err = run(["--poster-at", "2", media["silent"]], capsys)
    assert rc == 0, err
    pid, _meta = entry(env, out)
    ff("-ss", "2", "-i", media["silent"], "-frames:v", "1", str(env / "at2.png"))
    got = Image.open(env / "outbox" / pid / "01.jpg").convert("RGB").resize((32, 57))
    want = Image.open(env / "at2.png").convert("RGB").resize((32, 57))
    diff = sum(abs(a - b) for pa, pb in zip(got.getdata(), want.getdata()) for a, b in zip(pa, pb)) / (32 * 57 * 3)
    assert diff < 12, diff


def test_what_the_options_refuse(env, media, capsys):
    rc, _, err = run(["--from", "9", media["silent"]], capsys)
    assert rc == 1 and "--from 9.0 is past its end (3.0 s)" in err
    rc, _, err = run(["--poster-at", "1", media["m4a"]], capsys)
    assert rc == 1 and "--poster-at is for a video" in err
    png = env / "a.png"
    if HAVE_PIL:
        Image.new("RGB", (8, 6), (1, 2, 3)).save(png)
        rc, _, err = run(["--loop", str(png)], capsys)
        assert rc == 1 and "are for a video or a sound" in err
        rc, _, err = run([media["silent"], str(png)], capsys)
        assert rc == 1 and "goes in a show of its own" in err
    rc, _, err = run(["--again", "abcdefgh", "--loop"], capsys)
    assert rc == 2 and "set when it is made" in err
    assert not (env / "tty.out").exists()


def test_an_app_before_videos_fetches_the_poster_alone(env, media, capsys):
    """The command line every pmosh from 1.5.25 to 1.5.58 runs (PictureFetch.remoteCommand), against this entry: the
    list and the poster, and the byte count the list names adds up."""
    rc, out, err = run([media["ok"]], capsys)
    pid, meta = entry(env, out)
    home = env / "home"
    (home / ".pmosh").mkdir(parents=True)
    os.symlink(str(env / "outbox"), str(home / ".pmosh" / "outbox"))
    old = ("cd \"$HOME/.pmosh/outbox/%s\" 2>/dev/null && [ -f meta.json ] || exit 44;"
           " printf \"PMOSHPIC1 \" && cat meta.json [0-9][0-9].*" % pid)
    r = subprocess.run(["/bin/sh", "-c", old], stdout=subprocess.PIPE, env=dict(os.environ, HOME=str(home)))
    assert r.returncode == 0
    head, _, rest = r.stdout.partition(b"\n")
    assert head.startswith(b"PMOSHPIC1 ")
    listed = json.loads(head[len(b"PMOSHPIC1 "):])
    assert sum(p["bytes"] for p in listed["pics"]) == len(rest)
    assert rest == open(env / "outbox" / pid / "01.jpg", "rb").read()


def test_list_and_again_for_a_video(env, media, capsys):
    rc, out, err = run([media["ok"]], capsys)
    pid, meta = entry(env, out)
    rc, listed, _ = run(["--list"], capsys)
    first = listed.splitlines()[0]
    total = (meta["pics"][0]["bytes"] + meta["pics"][0]["video"]["bytes"]) // 1024
    assert first == "pmosh-pic:%s    0m ago  video 0:03  %5d KB  ok.mp4" % (pid, total)
    (env / "tty.out").unlink()
    rc, again, err = run(["--again", pid], capsys)
    assert rc == 0, err
    assert again.splitlines()[0] == out.splitlines()[0]
    assert (env / "tty.out").read_bytes() == ("\033]1337;pmosh-show=%s:320x568:1:u\a" % pid).encode()


def test_length_words():
    assert [show.length_words(s) for s in (0.2, 12.21, 12.6, 59.6, 185, 3723)] == ["0:01", "0:12", "0:13", "1:00",
                                                                                   "3:05", "1:02:03"]


# ---------------------------------------------------------------------------------------------
# The two lines, --session and --list, on a tmux server of the test's own

class Scratch:
    """A tmux server in the test's own TMUX_TMPDIR, its panes running a bare shell (no profile, so no Claude Code)."""

    def __init__(self, tmp):
        self.socket = str(tmp / "tmux" / "scratch")
        self.env = dict(os.environ, TMUX_TMPDIR=str(tmp / "tmux"), CLAUDE_CODE_RUNNING="1")
        self.env.pop("TMUX", None)
        self.env.pop("TMUX_PANE", None)

    def tmux(self, *args):
        r = subprocess.run(["tmux", "-S", self.socket] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           env=self.env, timeout=10)
        assert r.returncode == 0, r.stderr
        return r.stdout.decode().strip()

    def session(self, name):
        self.tmux("new-session", "-d", "-s", name, "-x", "100", "-y", "30", "-e", "CLAUDE_CODE_RUNNING=1",
                  "bash --noprofile --norc -i")
        pane = self.tmux("display-message", "-p", "-t", "=%s:" % name, "#{pane_id}")
        self.tmux("set-option", "-t", "=%s:" % name, "@client_app", "pmosh")   # as the app marks it (markClientApp)
        return pane

    def close(self):
        subprocess.run(["tmux", "-S", self.socket, "kill-server"], env=self.env, stderr=subprocess.DEVNULL)


@pytest.fixture
def scratch(env, monkeypatch):
    s = Scratch(env)
    yield s
    s.close()


def phone(scratch, pane, word, delay=0.3):
    """A phone that marks the newest entry's ack on `pane` after `delay` s, as pmosh writes it."""
    box = os.environ["PMOSH_OUTBOX"]

    def mark():
        seen = set(os.listdir(box)) if os.path.isdir(box) else set()
        t0 = time.time()
        while time.time() - t0 < 6:
            now = set(os.listdir(box)) if os.path.isdir(box) else set()
            new = [n for n in now - seen if os.path.exists(os.path.join(box, n, "meta.json"))]
            if new:
                time.sleep(delay)
                scratch.tmux("set-option", "-p", "-t", pane, "@pmosh_pic_ack", "%s %s" % (new[0], word))
                return
            time.sleep(0.05)
    t = threading.Thread(target=mark, daemon=True)
    t.start()
    return t


def in_pane(monkeypatch, scratch, pane):
    """As if show ran in that pane: $TMUX names the scratch server, $TMUX_PANE the pane."""
    monkeypatch.setenv("TMUX", "%s,1,0" % scratch.socket)
    monkeypatch.setenv("TMUX_PANE", pane)


def test_the_second_line_for_a_phone_that_plays_videos(env, media, scratch, capsys, monkeypatch):
    pane = scratch.session("main3")
    scratch.tmux("set-option", "-t", "=main3:", "@pmosh_settings", '{"pmosh":"1.5.59","video":1}')
    in_pane(monkeypatch, scratch, pane)
    phone(scratch, pane, "shown inline")
    rc, out, err = run([media["ok"]], capsys)
    assert rc == 0, err
    lines = out.splitlines()
    pid = lines[0].split()[0].split(":", 1)[1]
    assert lines[0] == "pmosh-pic:%s ok.mp4 320x568" % pid
    assert len(lines) == 2 and lines[1].startswith("on the phone after ") and "for pmosh tab main3, which is on screen" in lines[1]
    assert "poster only" not in lines[1]


def test_the_second_line_for_a_phone_that_draws_the_poster_only(env, media, scratch, capsys, monkeypatch):
    pane = scratch.session("main3")
    scratch.tmux("set-option", "-t", "=main3:", "@pmosh_settings", '{"pmosh":"1.5.58"}')
    in_pane(monkeypatch, scratch, pane)
    # Before the first build with videos was known: the phone's own version.
    monkeypatch.setattr(show, "FIRST_VIDEOS", None)
    phone(scratch, pane, "shown inline")
    rc, out, err = run([media["ok"]], capsys)
    assert rc == 0, err
    lines = out.splitlines()
    assert len(lines) == 2
    assert lines[1].endswith("; the phone draws the poster only: its pmosh 1.5.58 plays no videos")
    # Since 1.5.60 shipped: the line names it beside the phone's version, or alone when the phone gave none.
    monkeypatch.setattr(show, "FIRST_VIDEOS", (1, 5, 60))
    phone(scratch, pane, "shown inline")
    rc, out, err = run([media["ok"]], capsys)
    assert out.splitlines()[1].endswith("; the phone draws the poster only: its pmosh 1.5.58 is older than 1.5.60")
    scratch.tmux("set-option", "-t", "=main3:", "@pmosh_settings", '{"tab lines":1}')
    phone(scratch, pane, "shown inline")
    rc, out, err = run([media["ok"]], capsys)
    assert out.splitlines()[1].endswith("; the phone draws the poster only: its build is older than 1.5.60")


def test_a_picture_gets_its_second_line_as_before(env, scratch, capsys, monkeypatch):
    if not HAVE_PIL:
        pytest.skip("Pillow is not installed")
    pane = scratch.session("main3")
    scratch.tmux("set-option", "-t", "=main3:", "@pmosh_settings", '{"pmosh":"1.5.58"}')
    in_pane(monkeypatch, scratch, pane)
    png = env / "a.png"
    Image.new("RGB", (64, 48), (9, 9, 9)).save(png)
    phone(scratch, pane, "shown")
    rc, out, err = run([str(png)], capsys)
    assert rc == 0, err
    second = out.splitlines()[1]
    assert second.startswith("on screen in pmosh tab main3 after ") and second.endswith(" s")
    assert "poster" not in second


def test_session_puts_a_video_in_another_tab(env, media, scratch, capsys, monkeypatch):
    here = scratch.session("main1")
    there = scratch.session("main7")
    scratch.tmux("set-option", "-t", "=main7:", "@pmosh_settings", '{"pmosh":"1.5.59","video":1}')
    in_pane(monkeypatch, scratch, here)
    phone(scratch, there, "held card:tab")
    rc, out, err = run(["--session", "main7", media["ok"]], capsys)
    assert rc == 0, err
    pid, meta = entry(env, out)
    assert meta["from"] == {"session": "main7"}
    lines = out.splitlines()
    assert lines[1].startswith("on the phone after ") and "pmosh tab main7 is NOT on screen" in lines[1]
    # The escape went to that tab's terminal (here: the file standing in for it), the line's field "t": printed elsewhere.
    assert (env / "tty.out").read_bytes() == ("\033]1337;pmosh-show=%s:320x568:1:t\a" % pid).encode()


def test_list_says_where_the_phone_put_a_video(env, media, scratch, capsys, monkeypatch):
    pane = scratch.session("main3")
    in_pane(monkeypatch, scratch, pane)
    rc, out, err = run(["--no-wait", media["ok"]], capsys)
    pid, _meta = entry(env, out)
    scratch.tmux("set-option", "-p", "-t", pane, "@pmosh_pic_place_" + pid, "scroll %d" % int(time.time()))
    rc, listed, _ = run(["--list"], capsys)
    rows = listed.splitlines()
    assert rows[0].startswith("pmosh-pic:%s    0m ago  video 0:03" % pid)
    assert rows[1].startswith("    tab main3: in the scroll since ")
