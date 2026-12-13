"""The plugin's bell hook: python3 -m pytest host/tests/test_plugin_bell.py

hooks/bell.sh gets made-up hook input on stdin, as Claude Code gives it, and must print one JSON object whose
"terminalSequence" is a bare BEL inside tmux, and nothing outside it. Claude Code itself is not run here: a stand-in
in a tmux pane writes that sequence to its own terminal, as Claude Code writes it to its own, and the test reads what a
control-mode client (pmosh is one) gets: the BEL in that pane's %output and in no other pane's, and the session's
alert-bell hook (the entry pmosh sets) running. The tmux server is the test's own (a socket in a scratch folder).
"""
import json
import os
import select
import shutil
import subprocess
import time

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BELL = os.path.join(ROOT, "hooks", "bell.sh")
INPUTS = {
    "Stop": {"session_id": "abc123", "transcript_path": "/tmp/t.jsonl", "cwd": "/tmp", "permission_mode": "default",
             "hook_event_name": "Stop", "stop_hook_active": False, "last_assistant_message": "Done."},
    "PermissionRequest": {"session_id": "abc123", "transcript_path": "/tmp/t.jsonl", "cwd": "/tmp",
                          "permission_mode": "default", "hook_event_name": "PermissionRequest", "tool_name": "Bash",
                          "tool_input": {"command": "ls", "description": "List files"}},
    "Notification": {"session_id": "abc123", "transcript_path": "/tmp/t.jsonl", "cwd": "/tmp",
                     "hook_event_name": "Notification", "message": "Claude is waiting for your input",
                     "notification_type": "idle_prompt"},
}


KIND = {"Stop": "finished", "PermissionRequest": "permission", "Notification": "finished"}


def hook(event, tmux, tmp_path):
    env = dict(os.environ)
    env.pop("TMUX", None)
    # pmosh-alert's folder: one of the test's own with no alert.conf in it, so the hook starts nothing
    env["PMOSH_ALERT_DIR"] = str(tmp_path / "no-alert-conf")
    if tmux:
        env["TMUX"] = "/tmp/tmux-1000/default,1234,0"
    r = subprocess.run(["sh", BELL, KIND[event]], input=json.dumps(INPUTS[event]).encode(), stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, env=env, timeout=10)
    return r.returncode, r.stdout.decode(), r.stderr.decode()


@pytest.mark.parametrize("event", sorted(INPUTS))
def test_inside_tmux_it_asks_claude_code_for_a_bare_bel(event, tmp_path):
    rc, out, err = hook(event, tmux=True, tmp_path=tmp_path)
    assert rc == 0 and err == ""
    assert out.endswith("\n") and out.count("\n") == 1
    assert json.loads(out) == {"terminalSequence": "\x07"}


@pytest.mark.parametrize("event", sorted(INPUTS))
def test_outside_tmux_it_prints_nothing(event, tmp_path):
    assert hook(event, tmux=False, tmp_path=tmp_path) == (0, "", "")


def test_the_hook_file_names_the_events_and_the_script():
    with open(os.path.join(ROOT, "hooks", "hooks.json")) as f:
        hooks = json.load(f)["hooks"]
    assert sorted(hooks) == ["Notification", "PermissionRequest", "Stop"]
    # each group: its matcher (none for Stop and PermissionRequest) and the kind bell.sh hands to pmosh-alert
    groups = [(event, g.get("matcher"), [h["args"][1] for h in g["hooks"]]) for event, gs in hooks.items() for g in gs]
    assert groups == [("Stop", None, ["finished"]), ("PermissionRequest", None, ["permission"]),
                      ("Notification", "idle_prompt", ["finished"]),
                      ("Notification", "elicitation_dialog|elicitation_url_dialog", ["waits"])]
    for event, gs in hooks.items():
        for group in gs:
            for h in group["hooks"]:
                assert h == {"type": "command", "command": "sh",
                             "args": ["${CLAUDE_PLUGIN_ROOT}/hooks/bell.sh", h["args"][1]]}
    for name in ("plugin.json", "marketplace.json"):
        with open(os.path.join(ROOT, ".claude-plugin", name)) as f:
            assert json.load(f)["name"] == "pmosh"


needs_tmux = pytest.mark.skipif(not shutil.which("tmux"), reason="needs tmux on this host")


@needs_tmux
def test_the_bel_reaches_that_pane_only_and_rings_tmux(tmp_path):
    (tmp_path / "tmux").mkdir()
    socket = str(tmp_path / "tmux" / "bell")
    base = dict(os.environ, TMUX_TMPDIR=str(tmp_path / "tmux"))
    base.pop("TMUX", None)
    base.pop("TMUX_PANE", None)

    def tmux(*args):
        r = subprocess.run(["tmux", "-S", socket] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           env=base, timeout=10)
        assert r.returncode == 0, r.stderr
        return r.stdout.decode().strip()

    sh = "sh -c 'PS1=\"$ \" exec sh'"
    tmux("new-session", "-d", "-s", "work", "-x", "120", "-y", "30", sh)
    a = tmux("display-message", "-p", "-t", "=work:0", "#{pane_id}")
    b = tmux("split-window", "-d", "-P", "-F", "#{pane_id}", "-t", "=work:0", sh)
    c = tmux("new-window", "-d", "-P", "-F", "#{pane_id}", "-t", "=work:", sh)
    # the entry pmosh puts in the session's alert-bell hook array (TmuxSession.bellHookCommand)
    tmux("set-hook", "-t", "=work:", "alert-bell[46]", 'set -F @pmosh_wants "#{window_activity}"')
    assert tmux("show-options", "-qv", "-t", "=work:", "@pmosh_wants") == ""
    cc = subprocess.Popen(["tmux", "-S", socket, "-C", "attach", "-t", "=work:"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=base)
    try:
        stand_in = ("sh %s < /dev/null | python3 -c 'import json,sys; sys.stdout.write(json.load(sys.stdin)"
                    "[\"terminalSequence\"])'; tmux wait-for -S rang" % BELL)
        tmux("send-keys", "-t", a, stand_in, "Enter")
        tmux("wait-for", "rang")
        cc.stdin.write(b"display-message -p end-of-test\n")
        cc.stdin.flush()
        got, deadline = b"", time.time() + 10
        while b"end-of-test" not in got and time.time() < deadline:
            ready, _, _ = select.select([cc.stdout], [], [], 0.5)
            if ready:
                got += os.read(cc.stdout.fileno(), 65536)
        assert b"end-of-test" in got, got[-400:]
        rows = [l for l in got.decode("latin-1").splitlines() if l.startswith("%output ")]
        bells = {}
        for row in rows:
            pane = row.split(" ", 2)[1]
            bells[pane] = bells.get(pane, 0) + row.count("\\007")
        assert bells.get(a, 0) == 1, bells
        assert bells.get(b, 0) == 0 and bells.get(c, 0) == 0, bells
        assert tmux("show-options", "-qv", "-t", "=work:", "@pmosh_wants") != ""
    finally:
        cc.kill()
        cc.wait()
        subprocess.run(["tmux", "-S", socket, "kill-server"], env=base, stderr=subprocess.DEVNULL)
