"""host/install.py: python3 -m pytest host/tests/test_install.py

It installs show, show-in-reply and pmosh-alert into a scratch folder, from the checkout and from a web copy served here on
127.0.0.1 (the way the one-line install fetches them from GitHub), refuses to replace a file of another program,
and removes only its own files.
"""
import functools
import http.server
import os
import subprocess
import sys
import threading

import pytest

HOST = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(HOST, "install.py")


def run(args, env=None, code=None):
    cmd = [sys.executable, INSTALL] + args if code is None else [sys.executable, "-c", code] + args
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env or os.environ, timeout=60)
    return r.returncode, r.stdout.decode(), r.stderr.decode()


def same(a, b):
    with open(a, "rb") as f, open(b, "rb") as g:
        return f.read() == g.read()


def test_install_from_the_checkout_and_remove(tmp_path):
    d = tmp_path / "bin"
    rc, out, err = run(["--dir", str(d)])
    assert rc == 0, out + err
    for command, name in (("show", "pmosh-show"), ("show-in-reply", "pmosh-show-in-reply"),
                          ("pmosh-alert", "pmosh-alert")):
        p = d / command
        assert same(p, os.path.join(HOST, name)) and os.access(p, os.X_OK)
    assert "is not on your PATH" in out
    rc, out, err = run(["--dir", str(d), "--remove"])
    assert rc == 0 and not os.path.exists(d / "show") and not os.path.exists(d / "show-in-reply"), out + err
    assert not os.path.exists(d / "pmosh-alert"), out + err


def test_a_file_of_another_program_is_left_alone(tmp_path):
    d = tmp_path / "bin"
    d.mkdir()
    other = d / "show"
    other.write_text("#!/bin/sh\necho another program\n")
    rc, out, err = run(["--dir", str(d)])
    assert rc == 1 and "not one of pmosh's programs" in out
    assert other.read_text() == "#!/bin/sh\necho another program\n" and not os.path.exists(d / "show-in-reply")
    rc, out, err = run(["--dir", str(d), "--remove"])
    assert other.read_text() == "#!/bin/sh\necho another program\n" and "left as it is" in out
    rc, out, err = run(["--dir", str(d), "--force"])
    assert rc == 0 and same(other, os.path.join(HOST, "pmosh-show"))


def test_the_one_line_install_from_a_web_copy(tmp_path):
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=HOST)
    handler.log_message = lambda *a, **k: None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        base = "http://127.0.0.1:%d/" % server.server_address[1]
        code = ("import urllib.request as u; exec(u.urlopen(%r).read())" % (base + "install.py"))
        d = tmp_path / "bin"
        env = dict(os.environ, PMOSH_RAW=base, PATH=str(d) + os.pathsep + os.environ.get("PATH", ""))
        rc, out, err = run(["--dir", str(d)], env=env, code=code)
        assert rc == 0, out + err
        assert same(d / "show", os.path.join(HOST, "pmosh-show"))
        assert same(d / "show-in-reply", os.path.join(HOST, "pmosh-show-in-reply"))
        assert same(d / "pmosh-alert", os.path.join(HOST, "pmosh-alert"))
        assert "is not on your PATH" not in out
    finally:
        server.shutdown()
