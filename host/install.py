#!/usr/bin/env python3
"""Install pmosh's programs for your server, for one user: `show`, `show-in-reply` and `pmosh-alert` in ~/.local/bin.

    python3 host/install.py              from a copy of this repository
    python3 host/install.py --remove     take them off again
    python3 -c 'import urllib.request as u; exec(u.urlopen("https://raw.githubusercontent.com/pmosh-app/pmosh/main/host/install.py").read())'
                                         straight from GitHub, with nothing but python3

    --dir DIR    put them in DIR instead of ~/.local/bin
    --force      replace a file named show, show-in-reply or pmosh-alert there that is not one of these programs

It writes the three files and nothing else: no root, no service, no change to any other file. A file of the same name
that is not one of these programs is left as it is unless --force is given. When the folder is not on your PATH it
says so. To run it from GitHub with an option, put the option after the quoted line, for example ... read())' --remove
"""
import os
import sys
import urllib.request

RAW = os.environ.get("PMOSH_RAW") or "https://raw.githubusercontent.com/pmosh-app/pmosh/main/host/"
PROGRAMS = {"show": "pmosh-show", "show-in-reply": "pmosh-show-in-reply", "pmosh-alert": "pmosh-alert"}
MARKS = {"show": "pmosh-show -- show a picture", "show-in-reply": "show-in-reply -- put pictures INSIDE the reply",
         "pmosh-alert": "pmosh-alert -- an alert on your phone"}


def source(name):
    """The program's text: the file beside this one when there is one, else the copy on GitHub."""
    here = globals().get("__file__")
    if here:
        path = os.path.join(os.path.dirname(os.path.abspath(here)), name)
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                return f.read(), path
    url = RAW + name
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read().decode("utf-8"), url


def ours(path, command):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return MARKS[command] in f.read(2000)
    except OSError:
        return False


def main(argv):
    remove = "--remove" in argv
    force = "--force" in argv
    folder = os.path.expanduser("~/.local/bin")
    if "--dir" in argv:
        i = argv.index("--dir")
        if i + 1 >= len(argv):
            print("--dir needs a folder")
            return 2
        folder = os.path.abspath(os.path.expanduser(argv[i + 1]))
    if sys.version_info < (3, 8):
        print("these programs need python3 3.8 or later; this is %s" % sys.version.split()[0])
        return 1
    if remove:
        for command in PROGRAMS:
            path = os.path.join(folder, command)
            if not os.path.lexists(path):
                print("%s: not there" % path)
            elif ours(path, command) or force:
                os.remove(path)
                print("%s: removed" % path)
            else:
                print("%s: not one of pmosh's programs, left as it is (--force removes it)" % path)
        return 0
    texts = {}
    for command, name in PROGRAMS.items():
        text, where = source(name)
        if MARKS[command] not in text[:2000] or not text.startswith("#!/usr/bin/env python3"):
            print("%s does not look like %s; nothing was installed" % (where, name))
            return 1
        compile(text, name, "exec")
        texts[command] = text
    os.makedirs(folder, exist_ok=True)
    for command, text in texts.items():
        path = os.path.join(folder, command)
        if os.path.lexists(path) and not ours(path, command) and not force:
            print("%s: a file of that name is there and is not one of pmosh's programs; nothing was changed "
                  "(--force replaces it, --dir DIR puts these in another folder)" % path)
            return 1
    for command, text in texts.items():
        path = os.path.join(folder, command)
        tmp = "%s.tmp-%d" % (path, os.getpid())
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(text)
        os.chmod(tmp, 0o755)
        os.replace(tmp, path)
        print("%s: installed" % path)
    on_path = any(os.path.realpath(p) == os.path.realpath(folder) for p in os.environ.get("PATH", "").split(os.pathsep) if p)
    if not on_path:
        print("%s is not on your PATH; add it, for example with: export PATH=\"%s:$PATH\"" % (folder, folder))
    print("Try it in a pmosh tab: show some-picture.png")
    print("For an alert on your phone when an agent needs you: pmosh-alert --setup ntfy")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
