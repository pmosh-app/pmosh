"""host/pmosh-alert and the plugin's hook that starts it: python3 -m pytest host/tests/test_alert.py

Every test has its own folder for alert.conf, alert.log and alert-state.json (PMOSH_ALERT_DIR) and, where it needs
tmux, its own tmux server (`tmux -L al-<name>` with TMUX_TMPDIR in the test's scratch folder), so no file of the
person running the tests and no tmux server of theirs is read or changed. The sender is a stand-in: a command that
appends what it got to a file, or a small HTTP server on 127.0.0.1 that keeps each request as it came. A terminal
client is a real `tmux attach` on a pseudo-terminal of the test's own; a control-mode client is `tmux -C attach`,
the way pmosh attaches. One test waits 61 seconds, for the rule's 60.
"""
import base64
import http.server
import json
import os
import pty
import shutil
import socket
import stat
import subprocess
import sys
import threading
import time
import urllib.parse

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ALERT = os.path.join(ROOT, "host", "pmosh-alert")
BELL = os.path.join(ROOT, "hooks", "bell.sh")
HOST = socket.gethostname().split(".")[0]
TITLE = "pmosh · " + HOST

needs_tmux = pytest.mark.skipif(not shutil.which("tmux"), reason="needs tmux on this host")


# ---------------------------------------------------------------------------------------------
# Helpers: the folder, the stand-in sender, a tmux server of the test's own.

class Box:
    """A test's folder: PMOSH_ALERT_DIR, a HOME, and the file the stand-in command appends to."""

    def __init__(self, tmp_path):
        self.root = tmp_path
        self.dir = tmp_path / "alert"
        self.home = tmp_path / "home"
        self.home.mkdir()
        self.got = tmp_path / "got.jsonl"
        self.stand_in = tmp_path / "stand-in.sh"
        self.stand_in.write_text(
            "#!/bin/sh\n"
            "python3 -c 'import json, os, sys; print(json.dumps({k: os.environ.get(k) for k in "
            "(\"PMOSH_ALERT_TITLE\", \"PMOSH_ALERT_BODY\", \"PMOSH_ALERT_SESSION\", \"PMOSH_ALERT_KIND\")}))' "
            ">> %s\n" % self.got)
        self.stand_in.chmod(0o755)

    def env(self, **more):
        env = dict(os.environ, PMOSH_ALERT_DIR=str(self.dir), HOME=str(self.home))
        for k in ("TMUX", "TMUX_PANE", "PMOSH_ALERT_PUSHOVER_URL"):
            env.pop(k, None)
        env.update(more)
        return env

    def run(self, *args, env=None, timeout=20):
        r = subprocess.run([sys.executable, ALERT] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           env=env or self.env(), timeout=timeout)
        return r.returncode, r.stdout.decode(), r.stderr.decode()

    def setup_command(self, extra_lines=()):
        rc, out, err = self.run("--setup", "command", str(self.stand_in))
        assert rc == 0 and "Written:" in out, out + err
        if extra_lines:
            with open(self.dir / "alert.conf", "a") as f:
                f.write("".join(l + "\n" for l in extra_lines))

    def sent(self):
        if not self.got.exists():
            return []
        return [json.loads(l) for l in self.got.read_text().splitlines() if l.strip()]

    def log(self):
        p = self.dir / "alert.log"
        return p.read_text().splitlines() if p.exists() else []


class Tmux:
    """A tmux server of the test's own: `tmux -L al-<name>`, its socket in the test's scratch folder."""

    def __init__(self, tmp_path, name):
        self.tmpdir = tmp_path / ("tmux-" + name)
        self.tmpdir.mkdir()
        self.name = "al-" + name
        self.env = dict(os.environ, TMUX_TMPDIR=str(self.tmpdir))
        self.env.pop("TMUX", None)
        self.env.pop("TMUX_PANE", None)
        self.clients = []
        self("-f", "/dev/null", "new-session", "-d", "-s", "work", "-x", "100", "-y", "30", "sh")
        self.socket = self("display-message", "-p", "-t", "=work:", "#{socket_path}")
        self.pane = self("display-message", "-p", "-t", "=work:0", "#{pane_id}")

    def __call__(self, *args):
        r = subprocess.run(["tmux", "-L", self.name] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           env=self.env, timeout=10)
        assert r.returncode == 0, r.stderr
        return r.stdout.decode().strip()

    def pane_env(self):
        """What tmux puts in the environment of a program in the pane."""
        return {"TMUX": "%s,%s,0" % (self.socket, self("display-message", "-p", "#{pid}")), "TMUX_PANE": self.pane}

    def attach_terminal(self):
        """A client in a terminal (a pseudo-terminal of the test's own); returns the side the keys are typed in."""
        master, slave = pty.openpty()
        p = subprocess.Popen(["tmux", "-L", self.name, "attach", "-t", "=work"], stdin=slave, stdout=slave,
                             stderr=slave, env=dict(self.env, TERM="xterm"), start_new_session=True)
        os.close(slave)
        self.clients.append((p, master))
        threading.Thread(target=self._drain, args=(master,), daemon=True).start()
        deadline = time.time() + 10
        while time.time() < deadline and not self("list-clients", "-F", "#{client_name}"):
            time.sleep(0.1)
        assert self("list-clients", "-F", "#{client_name}")
        return master

    def attach_control(self):
        """A client in control mode, the way pmosh attaches; returns its stdin."""
        p = subprocess.Popen(["tmux", "-L", self.name, "-C", "attach", "-t", "=work"], stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=self.env)
        self.clients.append((p, None))
        threading.Thread(target=self._drain, args=(p.stdout.fileno(),), daemon=True).start()
        deadline = time.time() + 10
        while time.time() < deadline and "control-mode" not in self("list-clients", "-F", "#{client_flags}"):
            time.sleep(0.1)
        return p.stdin

    @staticmethod
    def _drain(fd):
        try:
            while os.read(fd, 65536):
                pass
        except OSError:
            pass

    def activity(self):
        return [int(x) for x in self("list-clients", "-F", "#{client_activity}").split()]

    def close(self):
        for p, master in self.clients:
            p.kill()
            p.wait()
            if master is not None:
                try:
                    os.close(master)
                except OSError:
                    pass
        subprocess.run(["tmux", "-L", self.name, "kill-server"], env=self.env, stderr=subprocess.DEVNULL)


@pytest.fixture
def box(tmp_path):
    return Box(tmp_path)


@pytest.fixture
def server(tmp_path):
    made = []

    def make(name):
        t = Tmux(tmp_path, name)
        made.append(t)
        return t
    yield make
    for t in made:
        t.close()


class Catch:
    """An HTTP server on 127.0.0.1 that keeps each request as it came and answers `status` with `body`."""

    def __init__(self, status=200, body=b'{"id":"x"}'):
        self.requests = []
        outer = self

        class Handler(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def do_POST(self):
                n = int(self.headers.get("Content-Length") or 0)
                outer.requests.append({"method": self.command, "path": self.path,
                                       "headers": list(self.headers.items()), "body": self.rfile.read(n)})
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *a):
                pass

        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = "http://127.0.0.1:%d" % self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()


def silent_port():
    """A port that takes the connection and never answers (the kernel's backlog does the taking)."""
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    s.listen(8)
    return s


# ---------------------------------------------------------------------------------------------
# No conf, the conf's three forms and its mode, --off and --on.

def test_with_no_conf_nothing_happens(box):
    for args in (["--event", "finished"], ["--event", "waits"], ["the build is done"], ["--event", "nonsense"]):
        assert box.run(*args, env=box.env(TMUX="/nonexistent,1,0")) == (0, "", "")
    assert not box.dir.exists(), "no folder, no log, no state"
    # and the default folder is ~/.pmosh: nothing is made there either
    env = box.env(TMUX="/nonexistent,1,0")
    env.pop("PMOSH_ALERT_DIR")
    assert box.run("--event", "finished", env=env) == (0, "", "")
    assert not (box.home / ".pmosh").exists()


def test_with_no_conf_the_hook_starts_nothing(box, tmp_path):
    env = box.env(TMUX="/nonexistent,1,0")
    r = subprocess.run(["sh", BELL, "finished"], input=b'{"hook_event_name":"Stop"}', stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, env=env, timeout=10)
    assert r.returncode == 0 and r.stderr == b""
    assert json.loads(r.stdout) == {"terminalSequence": "\x07"}
    time.sleep(1.5)
    assert not box.dir.exists()


def mode(p):
    return stat.S_IMODE(os.stat(p).st_mode)


def conf_lines(box):
    return [l for l in (box.dir / "alert.conf").read_text().splitlines() if l and not l.startswith("#")]


def test_setup_ntfy_with_a_random_topic(box):
    rc, out, err = box.run("--setup", "ntfy")
    assert rc == 0 and err == ""
    (line,) = conf_lines(box)
    way, topic, server = line.split()
    assert way == "ntfy" and server == "https://ntfy.sh"
    assert topic.startswith("pmosh-") and len(topic) == len("pmosh-") + 32
    int(topic[len("pmosh-"):], 16)  # 32 hex digits: 128 bits
    assert mode(box.dir / "alert.conf") == 0o600
    assert topic in out and "Subscribe to the topic %s." % topic in out and "pmosh-alert --test" in out
    rc, out2, _ = box.run("--setup", "ntfy")
    assert conf_lines(box)[0].split()[1] != topic, "a new random topic each time"


def test_setup_the_three_forms(box):
    box.run("--setup", "ntfy", "my-topic_1", "https://ntfy.example.org/")
    assert conf_lines(box) == ["ntfy my-topic_1 https://ntfy.example.org"]
    box.run("--setup", "pushover", "u" * 30, "a" * 30)
    assert conf_lines(box) == ["pushover %s %s" % ("u" * 30, "a" * 30)]
    box.run("--setup", "command", "notify-send -u critical \"$PMOSH_ALERT_TITLE\" \"$PMOSH_ALERT_BODY\"")
    assert conf_lines(box) == ['command notify-send -u critical "$PMOSH_ALERT_TITLE" "$PMOSH_ALERT_BODY"']
    assert mode(box.dir / "alert.conf") == 0o600
    for bad in (["ntfy", "has space?"], ["ntfy", "t", "ftp://x"], ["pushover", "only-one"],
                ["pushover", "a-b", "c"], ["command"], ["carrier-pigeon"]):
        rc, out, err = box.run("--setup", *bad)
        assert rc == 0 and ("Nothing was written" in out or "pmosh-alert --setup" in out), (bad, out)
    assert conf_lines(box) == ['command notify-send -u critical "$PMOSH_ALERT_TITLE" "$PMOSH_ALERT_BODY"']


@needs_tmux
def test_off_and_on(box, server):
    t = server("off")
    box.setup_command()
    assert box.run("--off") == (0, "Alerts at events are off.\n", "")
    assert mode(box.dir / "alert.conf") == 0o600 and "off" in conf_lines(box)
    box.run("--event", "finished", env=box.env(**t.pane_env()))
    assert box.sent() == [] and box.log()[-1].endswith("not sent: alerts are off (pmosh-alert --on)")
    assert box.run("--on") == (0, "Alerts at events are on.\n", "")
    assert mode(box.dir / "alert.conf") == 0o600 and "off" not in conf_lines(box)
    box.run("--event", "finished", env=box.env(**t.pane_env()))
    assert [s["PMOSH_ALERT_BODY"] for s in box.sent()] == ["work: finished its turn"]


# ---------------------------------------------------------------------------------------------
# The rule: who is at the terminal.

@needs_tmux
def test_no_client_attached_sends(box, server):
    t = server("noclient")
    box.setup_command()
    assert t("list-clients") == ""
    assert box.run("--event", "finished", env=box.env(**t.pane_env())) == (0, "", "")
    (got,) = box.sent()
    assert got == {"PMOSH_ALERT_TITLE": TITLE, "PMOSH_ALERT_BODY": "work: finished its turn",
                   "PMOSH_ALERT_SESSION": "work", "PMOSH_ALERT_KIND": "finished its turn"}
    assert box.log()[-1].endswith("| work | finished its turn | sent (command)")


@needs_tmux
def test_a_key_5_seconds_ago_holds_it_and_61_seconds_without_one_sends_it(box, server):
    """A client in a terminal: a key 5 s before the event holds the alert, 61 s without a key lets it go. The same
    61 s with a client in control mode (pmosh's kind) and keys sent through it until 6 s before the event: tmux keeps
    that client's attach time as its activity, so the alert goes there too."""
    a = server("key")
    b = server("ctl")
    box.setup_command()
    keys = a.attach_terminal()
    ctl = b.attach_control()
    time.sleep(1.2)
    before = a.activity()[0]
    os.write(keys, b"x")
    deadline = time.time() + 5
    while a.activity()[0] == before and time.time() < deadline:
        time.sleep(0.1)
    assert a.activity()[0] > before, "tmux sets a terminal client's activity when a key is typed into it"
    t_key = time.time()
    ctl_attached = b.activity()[0]
    time.sleep(5)
    box.run("--event", "finished", env=box.env(**a.pane_env()))
    box.run("--event", "finished", env=box.env(**b.pane_env()))
    assert box.sent() == []
    held = [l for l in box.log() if "not sent:" in l]
    assert len(held) == 2 and all("last activity of a client of this server was" in l for l in held), box.log()
    while time.time() < t_key + 55:
        ctl.write(("send-keys -t %s -H 61\n" % b.pane).encode())
        ctl.flush()
        time.sleep(5)
    assert b.activity()[0] == ctl_attached, "keys through a control-mode client leave its activity as it was"
    while time.time() < t_key + 61.5:
        time.sleep(0.5)
    box.run("--event", "finished", env=box.env(**a.pane_env()))
    box.run("--event", "finished", env=box.env(**b.pane_env()))
    assert [s["PMOSH_ALERT_BODY"] for s in box.sent()] == ["work: finished its turn"] * 2


@needs_tmux
def test_from_inside_a_pane(box, server):
    """Run in the pane itself, as a hook or a script is: TMUX and TMUX_PANE are tmux's own."""
    t = server("inpane")
    box.setup_command()
    env_line = "PMOSH_ALERT_DIR=%s HOME=%s" % (box.dir, box.home)
    t("send-keys", "-t", t.pane, "-l", "%s %s %s --event waits; tmux wait-for -S done" % (env_line, sys.executable,
                                                                                         ALERT))
    t("send-keys", "-t", t.pane, "Enter")
    t("wait-for", "done")
    assert [s["PMOSH_ALERT_BODY"] for s in box.sent()] == ["work: waits for your answer"]


# ---------------------------------------------------------------------------------------------
# The limit, the kinds, a line of your own, --test.

@needs_tmux
def test_one_alert_per_session_in_m_seconds_unless_the_kind_changes(box, server):
    t = server("limit")
    box.setup_command(["repeat-seconds 3"])
    env = box.env(**t.pane_env())
    for k in ("finished", "finished", "permission", "permission", "finished"):
        box.run("--event", k, env=env)
    assert [s["PMOSH_ALERT_KIND"] for s in box.sent()] == ["finished its turn", "asks for permission",
                                                           "finished its turn"]
    assert sum("went 0 s ago (repeat-seconds 3)" in l for l in box.log()) == 2, box.log()
    time.sleep(3.2)
    box.run("--event", "finished", env=env)
    assert len(box.sent()) == 4
    # another session of the same server has its own count, and so has a session of the same name on another server
    t("new-session", "-d", "-s", "other", "sh")
    other = dict(t.pane_env(), TMUX_PANE=t("display-message", "-p", "-t", "=other:0", "#{pane_id}"))
    box.run("--event", "finished", env=box.env(**other))
    assert box.sent()[-1]["PMOSH_ALERT_BODY"] == "other: finished its turn"
    second = server("limit2")
    box.run("--event", "finished", env=box.env(**second.pane_env()))
    assert len(box.sent()) == 6 and box.sent()[-1]["PMOSH_ALERT_BODY"] == "work: finished its turn"


@needs_tmux
def test_the_default_limit_is_120_seconds(box, server):
    t = server("limit120")
    box.setup_command()
    env = box.env(**t.pane_env())
    box.run("--event", "finished", env=env)
    state = json.loads((box.dir / "alert-state.json").read_text())
    key = "%s|work" % t.socket
    assert list(state) == [key]
    state[key]["at"] -= 119
    (box.dir / "alert-state.json").write_text(json.dumps(state))
    box.run("--event", "finished", env=env)
    assert len(box.sent()) == 1 and "went 119 s ago (repeat-seconds 120)" in box.log()[-1]
    state[key]["at"] -= 2
    (box.dir / "alert-state.json").write_text(json.dumps(state))
    box.run("--event", "finished", env=env)
    assert len(box.sent()) == 2


@needs_tmux
def test_the_three_kinds_and_a_line_of_your_own(box, server):
    t = server("kinds")
    box.setup_command()
    env = box.env(**t.pane_env())
    for k in ("finished", "permission", "waits"):
        box.run("--event", k, env=env)
    box.run("the build is done", env=env)
    box.run("--event", "made-up", env=env)
    assert [s["PMOSH_ALERT_BODY"] for s in box.sent()] == [
        "work: finished its turn", "work: asks for permission", "work: waits for your answer",
        "work: the build is done"]
    assert all(s["PMOSH_ALERT_TITLE"] == TITLE for s in box.sent())
    assert box.log()[-1].endswith("not sent: --event takes finished, permission or waits")


def test_test_sends_whatever_the_rule_says(box):
    box.setup_command()
    rc, out, err = box.run("--test")
    assert rc == 0 and out == "Sent (command).\n"
    assert box.sent()[-1]["PMOSH_ALERT_BODY"] == "a test of pmosh-alert"
    box.run("--off")
    rc, out, err = box.run("--test")
    assert "Sent (command)." in out and "pmosh-alert --on" in out and len(box.sent()) == 2


def test_outside_tmux_it_sends_nothing(box):
    box.setup_command()
    assert box.run("--event", "finished") == (0, "", "")
    assert box.sent() == [] and box.log()[-1].endswith("not sent: not inside tmux (no TMUX in the environment)")


# ---------------------------------------------------------------------------------------------
# A send that fails or hangs.

@needs_tmux
def test_a_send_that_fails(box, server):
    t = server("fails")
    env = box.env(**t.pane_env())
    box.run("--setup", "command", "exit 3")
    assert box.run("--event", "finished", env=env) == (0, "", "")
    assert box.log()[-1].endswith("not sent: the command exited with status 3")
    assert "exit 3" not in "\n".join(box.log()), "the command line is not written in the log"
    # a failed send does not count for the limit: the next event of the same kind is tried
    box.run("--event", "finished", env=env)
    assert box.log()[-1].endswith("not sent: the command exited with status 3")
    catch = Catch(status=500, body=b'{"error":"x"}')
    try:
        box.run("--setup", "ntfy", "secret-topic-1", catch.url)
        assert box.run("--event", "waits", env=env) == (0, "", "")
        assert box.log()[-1].endswith("not sent: ntfy answered HTTP 500")
    finally:
        catch.close()
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    box.run("--setup", "ntfy", "secret-topic-1", "http://127.0.0.1:%d" % port)
    assert box.run("--event", "waits", env=env) == (0, "", "")
    assert "not sent: ntfy could not be reached" in box.log()[-1]
    assert "secret-topic-1" not in "\n".join(box.log())


@needs_tmux
def test_a_send_that_hangs(box, server):
    t = server("hangs")
    quiet = silent_port()
    try:
        box.run("--setup", "ntfy", "secret-topic-2", "http://127.0.0.1:%d" % quiet.getsockname()[1])
        t0 = time.time()
        assert box.run("--event", "finished", env=box.env(**t.pane_env())) == (0, "", "")
        took = time.time() - t0
        assert 4.5 < took < 7, took
        assert box.log()[-1].endswith("not sent: no answer from ntfy in 5 s")
        # the hook, the program's caller in Claude Code, returns at once while the send hangs
        before = len(box.log())
        env = box.env(**t.pane_env())
        t0 = time.time()
        r = subprocess.run(["sh", BELL, "waits"], input=b'{"hook_event_name":"Notification"}',
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=10)
        took = time.time() - t0
        assert r.returncode == 0 and json.loads(r.stdout) == {"terminalSequence": "\x07"} and took < 1, took
        deadline = time.time() + 10
        while len(box.log()) == before and time.time() < deadline:
            time.sleep(0.2)
        assert box.log()[-1].endswith("| work | waits for your answer | not sent: no answer from ntfy in 5 s")
        command = "sleep 30; echo late >> %s" % box.got
        box.run("--setup", "command", command)
        t0 = time.time()
        box.run("--event", "permission", env=box.env(**t.pane_env()))
        assert time.time() - t0 < 7 and box.log()[-1].endswith("not sent: the command ran past 5 s and was stopped")
    finally:
        quiet.close()


# ---------------------------------------------------------------------------------------------
# The plugin's hook starts it.

@needs_tmux
def test_the_hook_starts_it_with_the_kind(box, server):
    t = server("hook")
    box.setup_command()
    env = box.env(**t.pane_env())
    cases = [("finished", '{"hook_event_name":"Stop"}', "finished its turn"),
             ("permission", '{"hook_event_name":"PermissionRequest","tool_name":"Bash"}', "asks for permission"),
             ("permission", '{"hook_event_name":"PermissionRequest","tool_name":"AskUserQuestion"}',
              "waits for your answer"),
             ("waits", '{"hook_event_name":"Notification","notification_type":"elicitation_dialog"}',
              "waits for your answer")]
    for n, (arg, stdin, kind) in enumerate(cases):
        (box.dir / "alert-state.json").unlink(missing_ok=True)
        r = subprocess.run(["sh", BELL, arg], input=stdin.encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           env=env, timeout=10)
        assert r.returncode == 0 and r.stderr == b"" and json.loads(r.stdout) == {"terminalSequence": "\x07"}
        deadline = time.time() + 10
        while len(box.sent()) == n and time.time() < deadline:
            time.sleep(0.1)
        assert box.sent()[-1]["PMOSH_ALERT_KIND"] == kind, (arg, stdin)
    # outside tmux the hook prints nothing and starts nothing
    r = subprocess.run(["sh", BELL, "finished"], input=b"{}", stdout=subprocess.PIPE, env=box.env(), timeout=10)
    time.sleep(1.5)
    assert r.stdout == b"" and len(box.sent()) == 4


# ---------------------------------------------------------------------------------------------
# The ntfy and Pushover forms, against a server on 127.0.0.1.

@needs_tmux
def test_the_ntfy_request_exactly(box, server):
    t = server("ntfy")
    catch = Catch()
    try:
        box.run("--setup", "ntfy", "pmosh-test-topic", catch.url + "/")
        box.run("--event", "finished", env=box.env(**t.pane_env()))
        (req,) = catch.requests
        headers = dict(req["headers"])
        assert req["method"] == "POST" and req["path"] == "/pmosh-test-topic"
        assert req["body"] == b"work: finished its turn"
        assert headers["Title"] == "=?UTF-8?B?%s?=" % base64.b64encode(TITLE.encode()).decode()
        assert headers["Content-Type"] == "text/plain; charset=utf-8"
        assert headers["User-Agent"] == "pmosh-alert/1"
        assert headers["Content-Length"] == str(len(b"work: finished its turn"))
        assert sorted(headers) == ["Accept-Encoding", "Connection", "Content-Length", "Content-Type", "Host",
                                   "Title", "User-Agent"], headers
        assert "Click" not in headers and "Priority" not in headers
        assert box.log()[-1].endswith("| work | finished its turn | sent (ntfy)")
        assert "pmosh-test-topic" not in "\n".join(box.log())
    finally:
        catch.close()


@needs_tmux
def test_the_pushover_request_exactly(box, server):
    t = server("pushover")
    catch = Catch(body=b'{"status":1,"request":"647d2300-702c-4b38-8b2f-d56326ae460b"}')
    user, token = "u" + "1" * 29, "a" + "2" * 29
    try:
        box.run("--setup", "pushover", user, token)
        env = box.env(PMOSH_ALERT_PUSHOVER_URL=catch.url + "/1/messages.json", **t.pane_env())
        box.run("--event", "permission", env=env)
        (req,) = catch.requests
        headers = dict(req["headers"])
        assert req["method"] == "POST" and req["path"] == "/1/messages.json"
        assert headers["Content-Type"] == "application/x-www-form-urlencoded"
        assert urllib.parse.parse_qs(req["body"].decode()) == {
            "token": [token], "user": [user], "title": [TITLE], "message": ["work: asks for permission"]}
        assert box.log()[-1].endswith("| work | asks for permission | sent (pushover)")
        log = "\n".join(box.log())
        assert user not in log and token not in log
    finally:
        catch.close()
    bad = Catch(status=400, body=b'{"user":"invalid","errors":["user identifier is invalid"],"status":0}')
    try:
        env = box.env(PMOSH_ALERT_PUSHOVER_URL=bad.url + "/1/messages.json", **t.pane_env())
        box.run("--event", "waits", env=env)
        assert box.log()[-1].endswith("not sent: Pushover answered HTTP 400: user identifier is invalid")
    finally:
        bad.close()
