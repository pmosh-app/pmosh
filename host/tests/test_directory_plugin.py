"""The second plugin, directory-plugin/ (pmosh-guide): python3 -m pytest host/tests/test_directory_plugin.py

Anthropic's plugin directory takes a plugin of text from an organization that is not Verified. These tests check the
folder as it stands against each rule of that kind that a program can check. The variable PMOSH_GUIDE_DIR names
another folder to check in its place, such as a copy with a fault put in it.

The rules, as checked here:
- Every file is Markdown (.md), plain text (.txt, or a LICENSE), JSON, YAML, or a PNG, JPEG, GIF, WebP or ICO
  picture, by its name and by its bytes: text is UTF-8 with no NUL byte, JSON parses, a picture starts and ends as its
  kind does and holds no zip archive. No file starts with "#!".
- No file or folder is named AGENTS.md, CLAUDE.md or CLAUDE.local.md in any case, nor .DS_Store, Thumbs.db,
  desktop.ini or __MACOSX, nor like a package manager's file. Every name is valid on Windows and on macOS.
- No hooks, bin, agents, commands, output-styles or monitors folder, no hooks.json, .mcp.json, settings.json, .lsp.json
  or monitors.json, and one .claude-plugin folder, at the top, that holds plugin.json and pictures only. plugin.json
  holds metadata keys only.
- Every fenced code block (three or more backticks or tildes) is closed.
- No code outside a fenced block, by this plain rule. Outside fenced blocks, a line is code when it starts with "$ "
  or "#!"; when it is indented by four spaces or a tab right after a blank line (an indented code block); when its
  first word, after a list marker, a number with a dot or a ">", is a command word; when an inline code span on it
  starts with a command word; or when it holds "&&", "||", "$(" or "; then". The command words are the first word of
  every line inside a fenced block of the folder, and sh, bash, zsh, python, python3, node, perl, ruby, curl, wget,
  sudo, eval, exec, source and export.
- No file of the folder is named in a line of a fenced block or in an inline code span.
- No download-and-run text (curl or wget piped to a shell or an interpreter, a shell run on a download, exec with
  urlopen, npx, bunx, bun x, pnpm dlx, yarn dlx, uvx, pipx run, uv run, iex with irm or iwr), and no command that
  installs a plugin.
- No allowed-tools anywhere and no "!`" shell line. Each SKILL.md's front matter holds exactly name (its folder's
  name) and a one-line description.
- No shell variable anywhere ("$" before a letter, "_", "{" or "("), no private key file's name, no .netrc or
  credentials file, no printenv, and no password in a fenced block. The file of an account's authorized SSH keys and
  its folder are not named either (authorized_keys, .ssh): the directory's check reads a skill that names that file
  next to a web address as a credential that can leave the machine. The guide Signing in names them.
- README.md has 40 words or more outside code, under 500 words in all, and the sentence on text only.
- Every relative link and picture path exists inside the folder; every picture but the icon is shown with Markdown
  image syntax and named nowhere else; the icon is named nowhere.
- Every address under https://pmosh-app.github.io/pmosh/ has its .html in docs/.
- The icon, if there is one, is a square PNG of 512 to 2048 pixels a side, under 2 MB, with no alpha channel.
  Files other than pictures are under 256 KiB each and 500 KiB together.
- Each SKILL.md's first line after its title says what it is for and that it runs nothing by itself.
- The plugin explains and does nothing else. Every line inside a fenced block is one of SHOWS, the commands that only
  print something. No text holds a command or a request that installs a package, starts a service, changes access
  rights or writes a settings file (CHANGES), the verb "install" outside ALLOWED_INSTALL, a line that begins by
  telling Claude to run, open, fetch or install something, or "Claude runs", "Claude opens" and the like without "no"
  or "nothing" after it. No text names another plugin.
- A skill with a fenced block or a web address says in the lines under its title that Claude runs no command for it,
  installs nothing, changes no file or setting, sends nothing and opens no web address; that the person types the
  commands; and that the web addresses are pages for the person to read.
- Every web address is https and on a host of HOSTS. A page of the site that a skill names holds, in its source in
  docs/ (README.md for the front page), no install command of a plugin and no download-and-run text.
- The repository's marketplace lists the folder under its manifest's name.
"""
import json
import os
import re
import struct

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIR = os.path.abspath(os.environ.get("PMOSH_GUIDE_DIR") or os.path.join(ROOT, "directory-plugin"))
DOCS = os.path.join(ROOT, "docs")
SITE = "https://pmosh-app.github.io/pmosh/"

TEXT_EXT = {".md", ".txt", ".json", ".yaml", ".yml"}
PICTURE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}
TEXT_NAMES = {"LICENSE"}
FORBIDDEN = {"agents.md", "claude.md", "claude.local.md", ".ds_store", "thumbs.db", "desktop.ini", "__macosx"}
PACKAGE_FILES = {"package.json", "package-lock.json", "npm-shrinkwrap.json", "yarn.lock", "pnpm-lock.yaml",
                 "pnpm-workspace.yaml", "bun.lockb", "bun.lock", "bunfig.toml", ".npmrc", ".yarnrc", ".yarnrc.yml",
                 "requirements.txt", "pyproject.toml", "uv.lock", "uv.toml", "setup.py", "setup.cfg", "pipfile",
                 "pipfile.lock", "poetry.lock", ".python-version", "cmakelists.txt", "taskfile.yml", "compose.yaml",
                 "docker-compose.yml", "dockerfile", "makefile"}
NO_FOLDERS = {"hooks", "bin", "agents", "commands", "output-styles", "monitors", "node_modules", ".claude"}
NO_FILES = {"hooks.json", ".mcp.json", "settings.json", "settings.local.json", ".lsp.json", "monitors.json"}
MANIFEST_KEYS = {"$schema", "name", "displayName", "version", "description", "author", "homepage", "repository",
                 "license", "keywords", "icon", "documentationUrl", "supportUrl", "privacyPolicyUrl",
                 "termsOfServiceUrl"}
BASE_COMMAND_WORDS = {"sh", "bash", "zsh", "python", "python3", "node", "perl", "ruby", "curl", "wget", "sudo", "eval",
                      "exec", "source", "export"}
DEVICE_NAMES = {"con", "prn", "aux", "nul"} | {"com%d" % i for i in range(1, 10)} | {"lpt%d" % i for i in range(1, 10)}
DOWNLOAD_AND_RUN = [
    r"\b(curl|wget)\b[^\n]*\|\s*(sudo\s+)?(sh|bash|zsh|dash|ksh|fish|python3?|perl|ruby|node)\b",
    r"\b(sh|bash|zsh)\s+(-c\s+)?[\"']?\$\(\s*(curl|wget)\b",
    r"\b(sh|bash|zsh)\s+<\(\s*(curl|wget)\b",
    r"urlopen[^\n]*exec\s*\(|\bexec\s*\([^\n]*urlopen",
    r"\bnpx\b", r"\bbunx\b", r"\bbun\s+x\b", r"\bpnpm\s+dlx\b", r"\byarn\s+dlx\b", r"\buvx\b", r"\bpipx\s+run\b",
    r"\buv\s+run\b",
    r"\b(irm|iwr|invoke-webrequest|invoke-restmethod)\b[^\n]*\|\s*iex\b",
    r"\biex\b[^\n]*\b(irm|iwr|invoke-webrequest|invoke-restmethod)\b",
    r"/plugin\s+(install|marketplace)\b", r"\bclaude\s+plugin\s+(install|marketplace)\b",
]
SHOWS = {"uname -s", "cat /etc/os-release", "tmux -V", "ss -tln", "whoami", "ip -brief address",
         "ipconfig getifaddr en0", "tmux ls", "python3 --version"}
CHANGES = [
    r"\bsudo\b", r"\bsystemctl\b", r"\blaunchctl\b", r"\bservice\s+\S+\s+(start|restart|enable)\b",
    r"\b(apt|apt-get|dnf|yum|zypper|apk|snap|port|brew|pip3?|npm|pnpm|yarn|cargo|gem|go|conda)\s+(-\S+\s+)*"
    r"(install|add|get|upgrade|update)\b",
    r"\bpacman\s+-S", r"\bgit\s+clone\b", r"\b(chmod|chown|mkdir|ssh-copy-id|ssh-keygen|crontab)\b", r">>",
    r"\btmux\s+new\b", r"\bsettings\.json\b", r"\bsettings\s+file\b",
]
ALLOWED_INSTALL = ("a new install", "each install", "the app was installed again")
ORDERS = re.compile(r"^\s*(?:[-*+]\s+|\d+[.)]\s+)?(Run|Install|Fetch|Open|Download|Execute|Clone|Add|Enable|Start|Set|"
                    r"Change|Write|Edit|Create|Delete|Remove|Send)\b")
CLAUDE_DOES = re.compile(r"\bClaude\s+(runs|opens|fetches|downloads|installs|changes|adds|sends|types|executes)\b"
                         r"(?!\s+(no|nothing)\b)")
OTHER_PLUGIN = [r"\b(other|second|another)\s+plugin\b", r"#the-claude-code-plugin", r"\bpmosh-alert\b", r"/pmosh:",
                r"\bplugin,?\s+`?pmosh`?[,.\s]"]
HOSTS = {"pmosh-app.github.io", "github.com", "apps.apple.com", "support.apple.com", "ubuntu.com", "docs.python.org",
         "code.claude.com"}
NOTHING = ("Claude runs no command for it, installs nothing, changes no file or setting, sends nothing and opens no web "
           "address.")
TYPES = "Each command below only prints something, and the person types it in a terminal "
READS = "Each web address below is a page for the person to read."
ADDRESS = re.compile(r"https?://[^\s)\]\"'<>`]+")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
INLINE = re.compile(r"(`+)(.+?)\1")
LINK = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def files():
    out = []
    for d, dirs, names in os.walk(DIR):
        dirs.sort()
        for n in sorted(names):
            out.append(os.path.relpath(os.path.join(d, n), DIR))
    return out


def folders():
    out = []
    for d, dirs, _ in os.walk(DIR):
        for n in sorted(dirs):
            out.append(os.path.relpath(os.path.join(d, n), DIR))
    return out


def kind(rel):
    name = os.path.basename(rel)
    ext = os.path.splitext(name)[1].lower()
    if name in TEXT_NAMES or ext in TEXT_EXT:
        return "text"
    if ext in PICTURE_EXT:
        return "picture"
    return None


def data(rel):
    with open(os.path.join(DIR, rel), "rb") as f:
        return f.read()


def texts():
    return [(rel, data(rel).decode("utf-8")) for rel in files() if kind(rel) == "text"]


def prose():
    """The Markdown and plain-text files: the ones whose lines are read as lines of text."""
    return [(rel, t) for rel, t in texts() if not rel.lower().endswith((".json", ".yaml", ".yml"))]


def skill_files():
    return [rel for rel in files() if os.path.basename(rel) == "SKILL.md"]


def split_fences(text):
    """(lines outside fenced blocks, lines inside them, the line number of a fence never closed or None), each line
    as (number, text)."""
    outside, inside, fence = [], [], None
    for no, line in enumerate(text.split("\n"), 1):
        m = FENCE.match(line)
        if fence is None:
            if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
                fence = (m.group(1)[0], len(m.group(1)), no)
                continue
            outside.append((no, line))
        else:
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1] and not m.group(2).strip():
                fence = None
                continue
            inside.append((no, line))
    return outside, inside, (fence[2] if fence else None)


def command_words():
    words = set(BASE_COMMAND_WORDS)
    for _, t in prose():
        for _, line in split_fences(t)[1]:
            if line.split():
                words.add(line.split()[0])
    return words


def front_matter(text):
    lines = text.split("\n")
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return None, 0
    end = lines.index("---", 1)
    fields = {}
    for line in lines[1:end]:
        m = re.match(r"^([A-Za-z][A-Za-z0-9_-]*):(?: (.*))?$", line)
        if not m:
            return None, end
        fields[m.group(1)] = (m.group(2) or "").strip()
    return fields, end


def png_size(raw):
    assert raw[:8] == b"\x89PNG\r\n\x1a\n" and raw[12:16] == b"IHDR"
    w, h, depth, colour = struct.unpack(">IIBB", raw[16:26])
    return w, h, colour


def test_every_file_is_text_or_a_picture_by_name_and_bytes():
    bad = []
    for rel in files():
        raw = data(rel)
        k = kind(rel)
        if k is None:
            bad.append((rel, "not Markdown, text, JSON, YAML or a picture by its name"))
            continue
        if raw.startswith(b"#!"):
            bad.append((rel, "starts with #!"))
        if k == "text":
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                bad.append((rel, "not UTF-8"))
                continue
            if "\0" in text:
                bad.append((rel, "holds a NUL byte"))
            if rel.lower().endswith(".json"):
                try:
                    json.loads(text)
                except ValueError as e:
                    bad.append((rel, "JSON does not parse: %s" % e))
            continue
        ext = os.path.splitext(rel)[1].lower()
        whole = {
            ".png": raw.startswith(b"\x89PNG\r\n\x1a\n") and raw[-8:-4] == b"IEND",
            ".jpg": raw.startswith(b"\xff\xd8\xff") and raw.rstrip(b"\0")[-2:] == b"\xff\xd9",
            ".jpeg": raw.startswith(b"\xff\xd8\xff") and raw.rstrip(b"\0")[-2:] == b"\xff\xd9",
            ".gif": raw[:6] in (b"GIF87a", b"GIF89a") and raw.endswith(b"\x3b"),
            ".webp": raw[:4] == b"RIFF" and raw[8:12] == b"WEBP" and struct.unpack("<I", raw[4:8])[0] + 8 == len(raw),
            ".ico": raw[:4] == b"\0\0\1\0",
        }[ext]
        if not whole:
            bad.append((rel, "not a whole %s picture" % ext))
        if b"PK\x03\x04" in raw or b"PK\x05\x06" in raw:
            bad.append((rel, "holds a zip archive"))
    assert not bad, bad


def test_no_forbidden_or_package_names_and_names_valid_everywhere():
    bad = []
    seen = {}
    assert re.match(r"^[A-Za-z0-9._-]+$", os.path.basename(DIR)), DIR
    for rel in files() + folders():
        low = rel.lower()
        if low in seen:
            bad.append((rel, "differs from %s only by case" % seen[low]))
        seen[low] = rel
        for part in rel.split(os.sep):
            if part.lower() in FORBIDDEN or part.lower() in PACKAGE_FILES:
                bad.append((rel, "the name %s is not allowed" % part))
            if re.search(r'[<>:"|?*\\\x00-\x1f]', part) or part.endswith((".", " ")):
                bad.append((rel, "the name %s is not valid on Windows or macOS" % part))
            if part.split(".")[0].lower() in DEVICE_NAMES:
                bad.append((rel, "the name %s is a Windows device name" % part))
    assert not bad, bad


def test_no_hook_bin_server_settings_or_second_manifest_folder():
    bad = []
    for rel in folders():
        if os.path.basename(rel).lower() in NO_FOLDERS:
            bad.append((rel, "folder not allowed"))
        if os.path.basename(rel) == ".claude-plugin" and rel != ".claude-plugin":
            bad.append((rel, "a second .claude-plugin folder"))
    for rel in files():
        if os.path.basename(rel).lower() in NO_FILES:
            bad.append((rel, "file not allowed"))
        if rel.startswith(".claude-plugin" + os.sep):
            if rel != os.path.join(".claude-plugin", "plugin.json") and kind(rel) != "picture":
                bad.append((rel, ".claude-plugin holds only plugin.json and pictures"))
    manifest = json.loads(data(os.path.join(".claude-plugin", "plugin.json")))
    extra = set(manifest) - MANIFEST_KEYS
    if extra:
        bad.append(("plugin.json", "keys beyond metadata: %s" % sorted(extra)))
    assert not bad, bad


@pytest.mark.parametrize("rel", [r for r, _ in prose() if r.lower().endswith(".md")])
def test_every_fenced_block_is_closed(rel):
    open_at = split_fences(data(rel).decode("utf-8"))[2]
    assert open_at is None, "%s: the fence of line %s is never closed" % (rel, open_at)


def test_no_code_outside_a_fenced_block():
    words = command_words()
    bad = []
    for rel, text in prose():
        before = ""
        for no, line in split_fences(text)[0]:
            where = "%s:%d: %s" % (rel, no, line)
            if line.startswith(("$ ", "#!")):
                bad.append(where)
            elif re.match(r"^( {4}|\t)", line) and not before.strip():
                bad.append(where)
            else:
                rest = re.sub(r"^\s*(?:[-*+]\s+|\d+[.)]\s+|>\s*)*", "", line)
                first = rest.split()[0] if rest.split() else ""
                spans = [s.strip().split()[0] for _, s in INLINE.findall(line) if s.strip()]
                if first in words or any(s in words for s in spans):
                    bad.append(where)
                elif any(op in line for op in ("&&", "||", "$(", "; then")):
                    bad.append(where)
            before = line
    assert not bad, bad


def test_no_file_of_the_folder_is_named_in_a_command():
    names = set()
    for rel in files():
        names.add(os.path.basename(rel))
        names.add(rel.replace(os.sep, "/"))
    bad = []
    for rel, text in prose():
        outside, inside, _ = split_fences(text)
        pieces = [(no, line) for no, line in inside]
        pieces += [(no, s) for no, line in outside for _, s in INLINE.findall(line)]
        for no, piece in pieces:
            for token in re.split(r"[\s'\"()<>|;&=]+", piece):
                token = token.rstrip(".,:")
                if token and any(token == n or token.endswith("/" + n) for n in names):
                    bad.append("%s:%d: %s" % (rel, no, piece))
    assert not bad, bad


def test_no_download_and_run_and_no_plugin_install():
    bad = []
    for rel, text in texts():
        for no, line in enumerate(text.split("\n"), 1):
            for p in DOWNLOAD_AND_RUN:
                if re.search(p, line, re.I):
                    bad.append("%s:%d: /%s/: %s" % (rel, no, p, line))
    assert not bad, bad


def test_no_allowed_tools_and_no_shell_line():
    bad = []
    for rel, text in texts():
        for no, line in enumerate(text.split("\n"), 1):
            if re.search(r"allowed[-_ ]?tools", line, re.I):
                bad.append("%s:%d: allowed-tools: %s" % (rel, no, line))
            if "!`" in line:
                bad.append("%s:%d: a ! shell line: %s" % (rel, no, line))
    for rel, text in prose():
        for no, line in split_fences(text)[0]:
            if line.lstrip().startswith("!") and not line.lstrip().startswith("!["):
                bad.append("%s:%d: a line that starts with !: %s" % (rel, no, line))
    assert not bad, bad


@pytest.mark.parametrize("rel", skill_files())
def test_skill_front_matter_is_name_and_one_line_description(rel):
    text = data(rel).decode("utf-8")
    fields, _ = front_matter(text)
    assert fields is not None, "%s: no front matter of one key: value a line between two --- lines" % rel
    assert set(fields) == {"name", "description"}, (rel, sorted(fields))
    folder = os.path.basename(os.path.dirname(os.path.join(DIR, rel)))
    assert fields["name"] == folder and re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", folder), (rel, fields["name"])
    d = fields["description"]
    assert d and len(d) <= 1024, (rel, len(d))
    if d[0] in "\"'":
        assert len(d) > 1 and d[-1] == d[0], (rel, "a quoted description is not closed")
    else:
        assert d[0] not in "[]{}&*!|>%@`#,?:-" and ": " not in d and " #" not in d, (rel, "not a plain YAML line", d)


def test_no_credential_is_read():
    bad = []
    for rel, text in texts():
        for no, line in enumerate(text.split("\n"), 1):
            for p in (r"\$[A-Za-z_{(]", r"\bid_(rsa|dsa|ecdsa|ed25519)\b(?!\.pub)", r"\.netrc\b", r"\bcredentials\b",
                      r"\bprintenv\b", r"authorized_keys", r"(^|[^A-Za-z0-9])\.ssh\b"):
                if re.search(p, line):
                    bad.append("%s:%d: /%s/: %s" % (rel, no, p, line))
    for rel, text in prose():
        for no, line in split_fences(text)[1]:
            if re.search(r"passw", line, re.I):
                bad.append("%s:%d: a password in a fenced block: %s" % (rel, no, line))
    assert not bad, bad


def test_readme_words_and_its_sentence():
    text = data("README.md").decode("utf-8")
    outside = "\n".join(line for _, line in split_fences(text)[0])
    outside = INLINE.sub(" ", outside)
    words = [w for w in outside.split() if re.search(r"[A-Za-z0-9]", w)]
    every = [w for w in text.split() if re.search(r"[A-Za-z0-9]", w)]
    assert len(words) >= 40, len(words)
    assert len(every) < 500, len(every)
    assert "This plugin is text only: it has no hook, no program and no server, and it sends nothing." in text
    assert "Its skills explain and do nothing else." in text


def test_every_link_and_picture_exists_and_pictures_are_shown_only_as_pictures():
    bad = []
    shown = set()
    rest_of_text = []
    for rel, text in texts():
        for m in LINK.finditer(text):
            target = m.group(3)
            if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target) or target.startswith("#"):
                continue
            path = os.path.normpath(os.path.join(DIR, os.path.dirname(rel), target.split("#")[0]))
            if os.path.commonpath([path, DIR]) != DIR or not os.path.exists(path):
                bad.append("%s: %s does not exist inside the folder" % (rel, target))
            elif m.group(1):
                shown.add(os.path.relpath(path, DIR))
        rest_of_text.append((rel, LINK.sub(lambda m: "" if m.group(1) else m.group(0), text)))
    for rel in files():
        if kind(rel) != "picture":
            continue
        is_icon = os.path.dirname(rel) == ".claude-plugin" and os.path.splitext(os.path.basename(rel))[0] == "icon"
        if not is_icon and rel not in shown:
            bad.append("%s is not shown with Markdown image syntax" % rel)
        for where, text in rest_of_text:
            if os.path.basename(rel) in text:
                bad.append("%s is named in %s outside Markdown image syntax" % (rel, where))
    assert not bad, bad


def test_every_site_address_has_its_page_in_docs():
    bad = []
    for rel, text in texts():
        for m in re.finditer(re.escape(SITE) + r"([^\s)\]\"'<>]*)", text):
            page = re.split(r"[#?]", m.group(1))[0].rstrip(".,;:") or "index.html"
            if not page.endswith(".html") or not os.path.isfile(os.path.join(DOCS, page)):
                bad.append("%s: %s%s has no %s in docs/" % (rel, SITE, m.group(1), page))
    assert not bad, bad


def test_icon_and_sizes():
    bad = []
    icons = [rel for rel in files() if os.path.dirname(rel) == ".claude-plugin" and kind(rel) == "picture"]
    if len(icons) > 1:
        bad.append(("more than one picture in .claude-plugin", icons))
    for rel in icons:
        raw = data(rel)
        if rel != os.path.join(".claude-plugin", "icon.png"):
            bad.append((rel, "the icon is .claude-plugin/icon.png"))
            continue
        w, h, colour = png_size(raw)
        if w != h or not 512 <= w <= 2048:
            bad.append((rel, "%dx%d is not square, 512 to 2048 a side" % (w, h)))
        if len(raw) >= 2000000:
            bad.append((rel, "%d bytes, not under 2 MB" % len(raw)))
        if colour in (4, 6) or b"tRNS" in raw:
            bad.append((rel, "has transparency"))
    others = [(rel, len(data(rel))) for rel in files() if kind(rel) != "picture"]
    for rel, n in others:
        if n > 256 * 1024:
            bad.append((rel, "%d bytes, over 256 KiB" % n))
    if sum(n for _, n in others) > 500 * 1024:
        bad.append(("files other than pictures", "over 500 KiB together"))
    if len(files()) > 512 or any(len(data(rel)) >= 5 * 1024 * 1024 for rel in files()):
        bad.append(("the folder", "over 512 files, or a file of 5 MiB or more"))
    assert not bad, bad


@pytest.mark.parametrize("rel", skill_files())
def test_each_skill_says_what_it_is_for_and_that_it_runs_nothing(rel):
    text = data(rel).decode("utf-8")
    _, end = front_matter(text)
    lines = [line for line in text.split("\n")[end + 1:] if line.strip()]
    assert lines and lines[0].startswith("# "), (rel, "no title after the front matter")
    first = lines[1] if len(lines) > 1 else ""
    assert first.startswith("This skill is for ") and "runs nothing by itself" in first, (rel, first)


def test_every_command_only_shows_something():
    bad = []
    for rel, text in prose():
        for no, line in split_fences(text)[1]:
            if line.strip() and line.strip() not in SHOWS:
                bad.append("%s:%d: %s" % (rel, no, line))
    assert not bad, bad


def test_nothing_is_installed_changed_or_ordered():
    bad = []
    for rel, text in texts():
        for no, line in enumerate(text.split("\n"), 1):
            for p in CHANGES:
                if re.search(p, line, re.I):
                    bad.append("%s:%d: /%s/: %s" % (rel, no, p, line))
            rest = line.lower()
            for phrase in ALLOWED_INSTALL:
                rest = rest.replace(phrase, " ")
            if re.search(r"\b(re)?install(ed|ing)?\b", rest):
                bad.append("%s:%d: install: %s" % (rel, no, line))
            if CLAUDE_DOES.search(line):
                bad.append("%s:%d: Claude does something: %s" % (rel, no, line))
    for rel, text in prose():
        for no, line in split_fences(text)[0]:
            if ORDERS.search(line):
                bad.append("%s:%d: a line that gives an order: %s" % (rel, no, line))
    assert not bad, bad


def test_no_other_plugin_is_named():
    bad = []
    for rel, text in texts():
        for no, line in enumerate(text.split("\n"), 1):
            for p in OTHER_PLUGIN:
                if re.search(p, line, re.I):
                    bad.append("%s:%d: /%s/: %s" % (rel, no, p, line))
    assert not bad, bad


@pytest.mark.parametrize("rel", skill_files())
def test_each_skill_says_that_claude_does_nothing_for_it(rel):
    text = data(rel).decode("utf-8")
    _, end = front_matter(text)
    top = [line for line in text.split("\n")[end + 1:] if line.strip()][1:6]
    commands, addresses = bool(split_fences(text)[1]), bool(ADDRESS.search(text))
    if commands or addresses:
        assert NOTHING in top, (rel, top)
    if commands:
        assert any(line.startswith(TYPES) for line in top), (rel, top)
    if addresses:
        assert READS in top, (rel, top)


def test_addresses_are_https_on_known_hosts_and_lead_to_no_install_command():
    bad = []
    for rel, text in texts():
        for m in ADDRESS.finditer(text):
            address = m.group(0).rstrip(".,;:")
            host = address.split("/")[2] if address.count("/") >= 2 else ""
            if not address.startswith("https://") or host not in HOSTS:
                bad.append("%s: %s is not https on a known host" % (rel, address))
            if host == "github.com" and not re.match(r"^https://github\.com/pmosh-app/pmosh(/issues)?$", address):
                bad.append("%s: %s is not this repository or its issues" % (rel, address))
            if rel in skill_files() and address.startswith(SITE):
                page = re.split(r"[#?]", address[len(SITE):])[0]
                source = os.path.join(DOCS, page[:-len(".html")] + ".md") if page.endswith(".html") else None
                if page in ("", "index.html"):
                    source = os.path.join(ROOT, "README.md")
                with open(source, encoding="utf-8") as f:
                    lines = f.read().split("\n")
                for no, line in enumerate(lines, 1):
                    for p in DOWNLOAD_AND_RUN:
                        if re.search(p, line, re.I):
                            bad.append("%s: %s, whose source's line %d reads: %s" % (rel, address, no, line))
    assert not bad, bad


def test_manifest_and_marketplace_entry():
    manifest = json.loads(data(os.path.join(".claude-plugin", "plugin.json")))
    for key in ("name", "displayName", "version", "description", "author", "homepage", "repository", "license",
                "keywords", "documentationUrl", "supportUrl", "privacyPolicyUrl"):
        assert manifest.get(key), key
    assert re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", manifest["name"]), manifest["name"]
    for key in ("name", "displayName"):
        assert not re.search(r"claude|anthropic", manifest[key], re.I), (key, manifest[key])
    assert len(manifest["description"]) < 300, len(manifest["description"])
    assert manifest["author"].get("name"), manifest["author"]
    for key in ("homepage", "repository", "documentationUrl", "supportUrl", "privacyPolicyUrl"):
        assert manifest[key].startswith("https://"), (key, manifest[key])
    assert {"tmux", "ssh", "terminal", "phone", "mobile", "iphone", "ipad"} <= set(manifest["keywords"])
    assert manifest["license"] == "MIT" and os.path.isfile(os.path.join(DIR, "LICENSE"))
    with open(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), encoding="utf-8") as f:
        market = json.load(f)
    entries = [p for p in market["plugins"] if p.get("source") == "./directory-plugin"]
    assert len(entries) == 1 and entries[0]["name"] == manifest["name"], entries
