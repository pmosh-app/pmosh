"""pmosh-show test-suite: python3 -m pytest host/tests/test_show.py

The host half of "pictures from the host" (11/13). What the app's side expects of an outbox entry
is held to the real script by the app's own tests; this
file covers what only the script does: reading a file's kind and size from its bytes, sizing,
the contact sheet, the outbox's upkeep, and the words it answers with. No tmux is touched:
PMOSH_SHOW_TTY names a file that stands in for the pane's terminal, PMOSH_OUTBOX a scratch outbox.
"""
import importlib.machinery
import importlib.util
import io
import json
import os
import struct
import sys
import time
import zlib

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# PMOSH_SHOW_SCRIPT: another copy of the script, for a control run (11/17: 1.5.36's, where the tests of the
# switch must fail).
_loader = importlib.machinery.SourceFileLoader("pmosh_show", os.environ.get("PMOSH_SHOW_SCRIPT") or os.path.join(HERE, "pmosh-show"))
_spec = importlib.util.spec_from_loader("pmosh_show", _loader)
show = importlib.util.module_from_spec(_spec)
_loader.exec_module(show)

try:
    from PIL import Image
    HAVE_PIL = True
except Exception:
    HAVE_PIL = False

needs_pil = pytest.mark.skipif(not HAVE_PIL, reason="Pillow is not installed")


def png_bytes(w, h, rgb=(255, 0, 0)):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("PMOSH_OUTBOX", str(tmp_path / "outbox"))
    monkeypatch.setenv("PMOSH_SHOW_TTY", str(tmp_path / "tty.out"))
    monkeypatch.delenv("TMUX", raising=False)
    monkeypatch.delenv("TMUX_PANE", raising=False)
    return tmp_path


def run(args, capsys):
    rc = show.main(args)
    out = capsys.readouterr()
    return rc, out.out, out.err


def entry(env, out):
    pid = out.split()[0].split(":", 1)[1]
    with open(env / "outbox" / pid / "meta.json") as f:
        return pid, json.loads(f.readline())


def test_sniff_reads_the_kind_from_the_first_bytes():
    assert show.sniff(png_bytes(1, 1)) == "png"
    assert show.sniff(b"\xff\xd8\xff\xe0" + b"\x00" * 20) == "jpeg"
    assert show.sniff(b"GIF89a" + b"\x00" * 20) == "gif"
    assert show.sniff(b"RIFF\x00\x00\x00\x00WEBPVP8 ") == "webp"
    assert show.sniff(b"\x00\x00\x00\x18ftypheic\x00\x00\x00\x00") == "heic"
    assert show.sniff(b"%PDF-1.7\n") == "pdf"
    assert show.sniff(b"<?xml version='1.0'?>\n<svg xmlns='http://www.w3.org/2000/svg'/>") == "svg"
    assert show.sniff(b"  <svg viewBox='0 0 1 1'/>") == "svg"
    assert show.sniff(b"hello, not a picture") is None
    assert show.sniff(b"") is None


def test_dims_from_the_header_alone(tmp_path):
    p = tmp_path / "a.png"
    p.write_bytes(png_bytes(37, 11))
    assert show.dims(str(p), "png") == (37, 11)
    g = tmp_path / "a.gif"
    g.write_bytes(b"GIF89a" + struct.pack("<HH", 320, 200) + b"\x00" * 10)
    assert show.dims(str(g), "gif") == (320, 200)
    assert show.dims(str(tmp_path / "missing.png"), "png") == (0, 0)


@needs_pil
def test_a_jpeg_turned_by_its_exif_reports_the_upright_size(tmp_path):
    im = Image.new("RGB", (40, 20), (10, 20, 30))
    exif = Image.Exif()
    exif[0x0112] = 6            # the camera's "turn a quarter right to view"
    p = tmp_path / "turned.jpg"
    im.save(p, "JPEG", exif=exif)
    assert show.dims(str(p), "jpeg") == (20, 40)
    path, ext, w, h = show.prepare(str(p), "turned.jpg", str(tmp_path), 0, False)
    assert (ext, w, h) == ("jpg", 20, 40)
    assert Image.open(path).size == (20, 40), "the pixels themselves are upright now"


def test_a_small_upright_png_goes_byte_for_byte(env, capsys):
    data = png_bytes(64, 48)
    src = env / "small.png"
    src.write_bytes(data)
    rc, out, err = run([str(src)], capsys)
    assert rc == 0, err
    pid, meta = entry(env, out)
    assert meta["pics"] == [{"file": "01.png", "name": "small.png", "w": 64, "h": 48, "bytes": len(data)}]
    assert (env / "outbox" / pid / "01.png").read_bytes() == data
    assert out.splitlines()[0] == "pmosh-pic:%s small.png 64x48" % pid
    assert (env / "tty.out").read_bytes() == ("\033]1337;pmosh-show=%s:64x48:1:u\a" % pid).encode()


@needs_pil
def test_a_large_photo_is_sized_down_and_a_large_png_keeps_a_phone_screens_pixels(env, capsys):
    photo = env / "photo.jpg"
    Image.new("RGB", (4032, 3024), (120, 130, 140)).save(photo, "JPEG", quality=90)
    screen = env / "screen.png"
    Image.new("RGB", (1179, 2556), (12, 12, 12)).save(screen, "PNG")
    huge = env / "huge.png"
    Image.new("RGB", (4000, 1000), (200, 10, 10)).save(huge, "PNG")
    rc, out, err = run([str(photo), str(screen), str(huge)], capsys)
    assert rc == 0, err
    pid, meta = entry(env, out)
    sizes = [(p["w"], p["h"]) for p in meta["pics"]]
    assert sizes == [(2400, 1800), (1179, 2556), (2880, 720)]
    assert [p["label"] for p in meta["pics"]] == ["A", "B", "C"]
    assert (env / "outbox" / pid / "02.png").read_bytes() == screen.read_bytes(), "a screen picture is not touched"
    assert "3 pictures: A photo.jpg, B screen.png, C huge.png" in out.splitlines()[0]


@needs_pil
def test_see_through_png_too_large_for_png_is_flattened_onto_white(env, capsys, monkeypatch):
    monkeypatch.setattr(show, "PNG_CAP", 200)       # every PNG is "too large" here
    monkeypatch.setattr(show, "PASS_BYTES", 10)
    src = env / "glass.png"
    # Noise on the left half (so the PNG has some size), nothing at all on the right half.
    noise = Image.frombytes("RGB", (25, 50), os.urandom(25 * 50 * 3)).convert("RGBA")
    im = Image.new("RGBA", (50, 50), (0, 0, 0, 0))
    im.paste(noise, (0, 0))
    im.save(src, "PNG")
    rc, out, err = run([str(src)], capsys)
    assert rc == 0, err
    pid, meta = entry(env, out)
    assert meta["pics"][0]["file"] == "01.jpg"
    flat = Image.open(env / "outbox" / pid / "01.jpg").convert("RGB")
    r, g, b = flat.getpixel((40, 25))
    assert min(r, g, b) > 235, "the see-through half is white, not black"


@needs_pil
def test_sheet_puts_every_picture_on_one_lettered_sheet(env, capsys):
    files = []
    for i, size in enumerate([(500, 667), (120, 160), (800, 500), (300, 300), (640, 480)]):
        p = env / ("p%d.jpg" % i)
        Image.new("RGB", size, (40 * i, 100, 200 - 30 * i)).save(p, "JPEG")
        files.append(str(p))
    rc, out, err = run(["--sheet", "-c", "which one"] + files, capsys)
    assert rc == 0, err
    pid, meta = entry(env, out)
    assert len(meta["pics"]) == 1, "one picture goes to the phone"
    assert meta["pics"][0]["name"] == "5 pictures, A to E"
    assert [s["label"] for s in meta["sheet"]] == ["A", "B", "C", "D", "E"]
    assert [s["name"] for s in meta["sheet"]] == ["p%d.jpg" % i for i in range(5)]
    assert meta["caption"] == "which one"
    sheet = Image.open(env / "outbox" / pid / "01.jpg")
    assert sheet.size[0] == 3 * 600 + 4 * 12, "three columns"
    assert sheet.size[1] == 2 * 600 + 3 * 12, "two rows"
    # The second picture is 120 x 160 in the file and fills its cell's height on the sheet.
    cell = sheet.crop((12 + 612, 12, 12 + 612 + 600, 612))
    assert cell.getpixel((300, 300)) != (28, 28, 30), "a small picture is scaled up into its cell"
    lines = out.splitlines()
    assert lines[1].strip() == "A p0.jpg, B p1.jpg, C p2.jpg, D p3.jpg, E p4.jpg"


def test_letters_run_past_z():
    assert [show.letter(i) for i in (0, 1, 25, 26, 27, 51, 52)] == ["A", "B", "Z", "AA", "AB", "AZ", "BA"]


def test_what_is_not_a_picture_is_refused_with_its_name(env, capsys):
    txt = env / "notes.txt"
    txt.write_text("hello")
    rc, out, err = run([str(txt)], capsys)
    assert rc == 1 and out == ""
    assert "notes.txt: not a picture" in err
    rc, out, err = run([str(env / "nope.png")], capsys)
    assert rc == 1 and "no such file" in err
    rc, out, err = run([], capsys)
    assert rc == 2
    assert not (env / "tty.out").exists(), "nothing was sent to the pane"


def test_too_many_at_once_points_at_the_sheet(env, capsys):
    src = env / "one.png"
    src.write_bytes(png_bytes(4, 4))
    rc, out, err = run([str(src)] * (show.GROUP_PICS + 1), capsys)
    assert rc == 2 and "--sheet" in err


def test_again_sends_the_same_entry_once_more(env, capsys):
    src = env / "one.png"
    src.write_bytes(png_bytes(8, 6))
    rc, out, _ = run([str(src)], capsys)
    pid, _meta = entry(env, out)
    (env / "tty.out").unlink()
    rc, out2, err = run(["--again", pid], capsys)
    assert rc == 0, err
    assert out2.splitlines()[0] == out.splitlines()[0]
    assert (env / "tty.out").read_bytes() == ("\033]1337;pmosh-show=%s:8x6:1:u\a" % pid).encode()
    rc, _, err = run(["--again", "zzzzzz99"], capsys)
    assert rc == 1 and "not in the outbox" in err
    rc, _, err = run(["--again", "../../etc"], capsys)
    assert rc == 1 and "not a picture id" in err


def test_old_entries_go_and_the_newest_stays(env, capsys):
    src = env / "one.png"
    src.write_bytes(png_bytes(8, 6))
    rc, out, _ = run([str(src)], capsys)
    old, _meta = entry(env, out)
    stale = time.time() - (show.KEEP_DAYS + 1) * 86400
    os.utime(env / "outbox" / old, (stale, stale))
    stranger = env / "outbox" / "Not-An-Entry"
    stranger.mkdir()
    rc, out, _ = run([str(src)], capsys)
    new, _meta = entry(env, out)
    assert not (env / "outbox" / old).exists(), "an entry past its days is removed"
    assert (env / "outbox" / new).exists()
    assert stranger.exists(), "nothing that is not an entry is touched"


def test_the_outbox_is_private_to_the_user(env, capsys):
    src = env / "one.png"
    src.write_bytes(png_bytes(8, 6))
    rc, out, _ = run([str(src)], capsys)
    pid, _meta = entry(env, out)
    assert (os.stat(env / "outbox").st_mode & 0o077) == 0
    assert (os.stat(env / "outbox" / pid).st_mode & 0o077) == 0
    assert (os.stat(env / "outbox" / pid / "01.png").st_mode & 0o077) == 0


def test_client_version_and_the_ack_it_waits_for(monkeypatch):
    assert show.client_version("pmosh/1.5.25 (iPhone16,1; iOS 26.6)") == (1, 5, 25)
    assert show.client_version("pmosh/1.6 (iPad)") == (1, 6, 0)
    assert show.client_version("") is None
    assert show.client_version("Termius") is None
    answers = iter(["", "otherid99 shown", "abcdef12 held"])
    monkeypatch.setattr(show, "tmux", lambda *a: next(answers))
    monkeypatch.setattr(show.time, "sleep", lambda s: None)
    took, state, detail = show.wait_ack("%1", "abcdef12", 5)
    assert state == "held" and took >= 0 and detail == ""
    monkeypatch.setattr(show, "tmux", lambda *a: None)
    assert show.wait_ack("%1", "abcdef12", 0.05) is None


# ---------------------------------------------------------------------------------------------
# 11/17: no answer from the phone, and the tab's pmosh says "Pictures from host" is off.

SETTINGS_ON = json.dumps({"pmosh": "1.5.37", "settings": {"Pictures from host": True, "Copy from host to clipboard": True}})
SETTINGS_OFF = json.dumps({"pmosh": "1.5.37", "settings": {"Pictures from host": False, "Copy from host to clipboard": True}})


def no_answer(env, capsys, monkeypatch, option):
    """show into a pmosh 1.5.37 tab whose phone does not answer, its session's @pmosh_settings `option`."""
    where = {"pane": "%7", "tty": "", "session": "main7", "app": "pmosh", "client": "pmosh/1.5.37 (iPhone16,1; iOS 26.5)"}
    monkeypatch.setattr(show, "find_pane", lambda pane, session: where)
    monkeypatch.setattr(show, "wait_ack", lambda pane, pid, seconds: None)
    asked = []

    def tmux(*args):
        asked.append(args)
        if args[:1] == ("show-options",) and show.SETTINGS_OPTION in args:
            return option
        return None
    monkeypatch.setattr(show, "tmux", tmux)
    pic = env / "door.png"
    pic.write_bytes(png_bytes(4, 4))
    rc, out, err = run(["--session", "main7", "--wait", "0.2", str(pic)], capsys)
    assert rc == 0, err
    return out, asked


def test_no_answer_and_the_switch_off_says_so(env, capsys, monkeypatch):
    out, asked = no_answer(env, capsys, monkeypatch, SETTINGS_OFF)
    assert ("show-options", "-t", "%7", "-qv", "@pmosh_settings") in asked
    line = out.splitlines()[-1]
    assert line.startswith("NOT shown: Pictures from host is off on the phone (pmosh Settings > Behavior > Pictures from host)"), line
    assert "The picture is kept" in line and "main7" in line
    assert "asleep" not in out


def test_no_answer_and_the_switch_on_says_what_it_said(env, capsys, monkeypatch):
    out, _ = no_answer(env, capsys, monkeypatch, SETTINGS_ON)
    assert out.splitlines()[-1].startswith("NOT confirmed by the phone in 0.2 s (pmosh tab main7): the phone may be asleep or away")


def test_no_answer_and_no_option_says_what_it_said(env, capsys, monkeypatch):
    out, _ = no_answer(env, capsys, monkeypatch, None)
    assert out.splitlines()[-1].startswith("NOT confirmed by the phone in 0.2 s (pmosh tab main7)")


def test_no_answer_and_an_option_that_is_not_json_says_what_it_said(env, capsys, monkeypatch):
    for bad in ["{not json", "[1, 2]", json.dumps({"settings": {"Pictures from host": "no"}}), json.dumps({"settings": []}), ""]:
        out, _ = no_answer(env, capsys, monkeypatch, bad)
        assert out.splitlines()[-1].startswith("NOT confirmed by the phone in 0.2 s (pmosh tab main7)"), bad


def test_the_switch_as_the_app_writes_it(monkeypatch):
    """The app's own value (HostSettings.json, its first test's example): read as it is, `$` and all
    non-ASCII escaped."""
    app = ('{"pmosh":"1.5.37","build":"1794903214.1","device":"iPhone16,1","os":"iOS 26.5","transport":"mosh",'
           '"at":1795000000,"guide":"https://example.org/llms.txt","settings":{"Connect with mosh":true,'
           '"Pictures from host":false,"Text size":0,"iCloud sync":false},"key rows":[["\\u0024","\\u23ce"],[]]}')
    monkeypatch.setattr(show, "tmux", lambda *a: app)
    assert show.pictures_switch("%7") is False
    monkeypatch.setattr(show, "tmux", lambda *a: app.replace('"Pictures from host":false', '"Pictures from host":true'))
    assert show.pictures_switch("%7") is True
    assert show.pictures_switch("") is None


# ---------------------------------------------------------------------------------------------
# 11/19: pictures in the scroll. The escape says whether this call's pmosh-pic line will be a row of
# the pane, and pmosh's mark says where the picture went.

def old_app_parse(escape):
    """What pmosh 1.5.25 to 1.5.39 read of the escape (PictureRef.parse): 96 bytes at most after the key,
    the first three fields."""
    body = escape[len(b"\033]1337;"):-1].decode()
    assert body.startswith("pmosh-show=")
    rest = body[len("pmosh-show="):]
    assert len(rest) <= 96, len(rest)
    parts = rest.split(":")
    return parts[0], parts[1], parts[2]


def test_the_escape_carries_the_line_and_the_other_sizes_and_old_apps_read_it_as_before():
    one = {"pics": [{"w": 1200, "h": 800}]}
    esc = show.reference("abcdefgh12", one, "l")
    assert esc == b"\033]1337;pmosh-show=abcdefgh12:1200x800:1:l\a"
    assert old_app_parse(esc) == ("abcdefgh12", "1200x800", "1")
    three = {"pics": [{"w": 1179, "h": 2556}, {"w": 1200, "h": 800}, {"w": 640, "h": 640}]}
    esc = show.reference("abcdefgh12", three, "n")
    assert esc == b"\033]1337;pmosh-show=abcdefgh12:1179x2556:3:n:1200x800,640x640\a"
    assert old_app_parse(esc) == ("abcdefgh12", "1179x2556", "3")
    twelve = {"pics": [{"w": 12000, "h": 12000}] * 12}
    esc = show.reference("abcdefghij0123456789abcdefghij01", twelve, "u")
    assert old_app_parse(esc) == ("abcdefghij0123456789abcdefghij01", "12000x12000", "12")
    assert esc.count(b":") == 3                      # the sizes do not fit: left out, never cut


def test_the_escape_carries_the_captions_length_after_the_sizes():
    """1.5.42: the 6th field is the caption's length, so the app lays a block out with its caption's rows before
    the bytes come; a single picture gets an empty 5th field; when it does not fit, the sizes alone go."""
    one = {"pics": [{"w": 1200, "h": 800}], "caption": "two pictures, one caption"}
    esc = show.reference("abcdefgh12", one, "l")
    assert esc == b"\033]1337;pmosh-show=abcdefgh12:1200x800:1:l::25\a"
    assert old_app_parse(esc) == ("abcdefgh12", "1200x800", "1")
    two = {"pics": [{"w": 1200, "h": 800}, {"w": 1200, "h": 400}], "caption": "x" * 300}
    esc = show.reference("abcdefgh12", two, "u")
    assert esc == b"\033]1337;pmosh-show=abcdefgh12:1200x800:2:u:1200x400:300\a"
    five = {"pics": [{"w": 12000, "h": 12000}] * 5, "caption": "a caption"}
    esc = show.reference("abcdefghij0123456789abcdefghij01", five, "u")
    assert esc.endswith(b":u:" + b",".join([b"12000x12000"] * 4) + b"\a")   # the sizes fit (96), the length does not


def write_before(tmp_path, text):
    f = open(tmp_path / "task.output", "w+b")
    f.write(text.encode())
    f.flush()
    return f


def test_under_claude_code_the_line_is_in_the_pane_only_among_the_first_three_rows(tmp_path, monkeypatch):
    monkeypatch.setenv("CLAUDECODE", "1")
    monkeypatch.setattr(show, "tmux", lambda *a: "78")
    where = {"pane": "%3", "tty": "/dev/pts/999", "session": "main3", "app": "pmosh", "client": ""}
    cases = [("", "l"), ("one\n", "l"), ("one\ntwo\n", "l"), ("one\ntwo\nthree\n", "n"),
             ("x" * 69 + "\n", "l"),                # 69 characters at 68 a row: two rows
             ("x" * 69 + "\nthree\n", "n"),
             ("1\n2\n3\n4\n5\n6\n7\n8\n", "n")]  # seq 1 8; show x (11/19 measurement: no line)
    for text, want in cases:
        f = write_before(tmp_path, text)
        try:
            assert show.line_in_pane(where, True, fd=f.fileno()) == want, (text, want)
        finally:
            f.close()
    f = write_before(tmp_path, "")
    try:
        assert show.line_in_pane(where, False, fd=f.fileno()) == "t"     # --session: printed in another tab
        monkeypatch.delenv("CLAUDECODE")
        assert show.line_in_pane(where, True, fd=f.fileno()) == "u"     # not Claude Code, not the pane's tty
    finally:
        f.close()


def test_the_line_is_printed_before_the_escape_is_sent(env, capsys, monkeypatch):
    seen = []
    real = show.send_reference
    monkeypatch.setattr(show, "send_reference", lambda tty, esc: (seen.append(capsys.readouterr().out), real(tty, esc)))
    pic = env / "door.png"
    pic.write_bytes(png_bytes(4, 4))
    rc, out, err = run([str(pic)], capsys)
    assert rc == 0, err
    assert seen and seen[0].startswith("pmosh-pic:"), seen


def test_every_mark_has_its_own_second_line_and_old_marks_keep_todays():
    tab = "main11"
    # 11/19 (IMAGES-INLINE-FIX point 4): "inline" is not a placement; the line says what the phone reported.
    shown = show.answer((0.3, "shown", "inline"), tab, 4, (1, 5, 41))
    assert shown == ("on the phone after 0.3 s, for pmosh tab main11, which is on screen. pmosh puts the picture under "
                     "this pmosh-pic line once the line is in the tab; it has not reported that yet")
    held = show.answer((0.4, "held", "inline"), tab, 4, (1, 5, 41))
    assert held == ("on the phone after 0.4 s, for pmosh tab main11, which is NOT on screen right now. pmosh puts the "
                    "picture under this pmosh-pic line once the line is in the tab; it has not reported that yet")
    for line in (shown, held):
        assert "in the scroll" not in line
    assert show.answer((0.4, "held", "inline"), tab, 4, (1, 5, 42)).endswith("; `show --list` tells when it has")
    assert show.answer((0.4, "held", "inline"), tab, 4, None).endswith("it has not reported that yet")
    # 1.5.42 and later: placed before it answered
    assert show.answer((0.2, "shown", "scroll"), tab, 4, (1, 5, 42)) == (
        "in the scroll of pmosh tab main11, under its line (the phone reported it after 0.2 s); that tab is on screen")
    assert show.answer((0.2, "held", "scroll"), tab, 4, (1, 5, 42)).endswith("that tab is NOT on screen right now")
    card = show.answer((0.2, "shown", "card:hidden"), tab, 4)
    assert card.startswith("on screen in pmosh tab main11 after 0.2 s, on a card over the tab, not in the scroll: its pmosh-pic line is not in the pane")
    assert "run show as a command of its own" in card
    for why, words in [("fullscreen", "a full-screen program has the pane"), ("off", "Pictures in the scroll is off"),
                       ("tab", "printed in another tab"), ("noline", "no pmosh-pic line came")]:
        assert words in show.answer((0.2, "shown", "card:" + why), tab, 4), why
        assert "NOT on screen" in show.answer((0.2, "held", "card:" + why), tab, 4), why
    # pmosh 1.5.25 to 1.5.39 write "<id> shown" or "<id> held": the lines of 11/13 to 11/18, byte for byte
    assert show.answer((0.6, "shown", ""), tab, 4) == "on screen in pmosh tab main11 after 0.6 s"
    assert show.answer((0.1, "held", ""), tab, 4) == ("on the phone after 0.1 s, but pmosh tab main11 is NOT on screen "
                                                     "right now: it shows when that tab is next opened")


def test_a_1_5_41_tab_gets_no_in_the_scroll_claim_from_main(env, capsys, monkeypatch):
    """11/19: main() hands the tab's version to answer(); the phone's "held inline" is not a placement."""
    where = {"pane": "%9", "tty": "", "session": "main9", "app": "pmosh", "client": "pmosh/1.5.41 (iPhone16,1; iOS 26.6)"}
    monkeypatch.setattr(show, "find_pane", lambda pane, session: where)
    monkeypatch.setattr(show, "wait_ack", lambda pane, pid, seconds: (0.6, "held", "inline"))
    monkeypatch.setattr(show, "tmux", lambda *a: None)
    pic = env / "door.png"
    pic.write_bytes(png_bytes(4, 4))
    rc, out, err = run(["--session", "main9", str(pic)], capsys)
    assert rc == 0, err
    last = out.splitlines()[-1]
    assert last.startswith("on the phone after 0.6 s, for pmosh tab main9, which is NOT on screen right now."), out
    assert "in the scroll" not in last


def test_list_says_where_the_phone_put_each_entry(env, capsys, monkeypatch):
    """1.5.42: per entry, from the option pmosh writes on its tab's pane (`@pmosh_pic_place_<id>`): in the scroll
    since when, on a card since when and why, or not reported (an app before 1.5.42, a tab that never had it)."""
    box = env / "outbox"
    now = int(time.time())
    for pid, session in (("aaaaaa11", "main9"), ("bbbbbb22", "main9"), ("cccccc33", "main11"), ("dddddd44", None)):
        (box / pid).mkdir(parents=True)
        meta = {"v": 1, "id": pid, "created": now - 60,
                "pics": [{"file": "01.png", "name": pid + ".png", "w": 8, "h": 6, "bytes": 100}]}
        if session:
            meta["from"] = {"session": session}
        (box / pid / "meta.json").write_text(json.dumps(meta) + "\n")
    asked = []

    def tmux(*a):
        asked.append(a)
        if a[0] == "list-sessions":
            return "main9\nmain11"
        if a[0] == "list-panes":
            return {"=main9": "%12", "=main11": "%14"}[a[3]]
        if a[:3] == ("show-options", "-p", "-t"):
            return {"%12": '@pmosh_pic_place_aaaaaa11 "scroll %d"\n@pmosh_pic_place_bbbbbb22 "card:noline %d"\n'
                           '@pmosh_pic_ack "bbbbbb22 held inline"' % (now - 50, now - 40), "%14": ""}[a[3]]
        return None
    monkeypatch.setattr(show, "tmux", tmux)
    rc, out, _ = run(["--list"], capsys)
    assert rc == 0
    hms = lambda t: time.strftime("%H:%M:%S", time.localtime(t))
    lines = out.splitlines()
    assert lines[lines.index(next(l for l in lines if "aaaaaa11" in l)) + 1] == \
        "    tab main9: in the scroll since %s" % hms(now - 50)
    assert "    tab main9: on a card since %s: no pmosh-pic line came into the pane" % hms(now - 40) in lines
    assert "    tab main11: not reported (pmosh 1.5.42 and later say where it went)" in lines
    assert "    not reported (pmosh 1.5.42 and later say where it went)" in lines
    assert {a[0] for a in asked} == {"list-sessions", "list-panes", "show-options"}     # read commands only
    monkeypatch.setattr(show, "tmux", lambda *a: None)
    rc, out, _ = run(["--list"], capsys)
    assert out.count("where it went is not known: tmux did not answer") == 4


def test_a_place_of_another_day_carries_its_date():
    then = time.mktime((2026, 11, 18, 19, 57, 38, 0, 0, -1))
    assert show.place_words("scroll", then, now=then + 86400) == "in the scroll since 11-18 19:57:38"
    assert show.place_words("card:hidden", then, now=then + 60).startswith("on a card since 19:57:38: its pmosh-pic line")
