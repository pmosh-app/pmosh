# AGENTS.md

Notes for coding agents and people working in this repository.

- `host/`: the programs for a pmosh user's server (python3, no other packages). Their tests: `python3 -m pytest host/tests`.
- `.claude-plugin/`, `hooks/`, `skills/`, `bin/`: the Claude Code plugin `pmosh`. Check it with `claude plugin validate --strict .`.
- `docs/`: the guides. Edit the `.md` files, then run `python3 docs/build.py` to write the `.html` files the site serves.
- Every sentence in the guides has to be true for the App Store version of pmosh. A feature that is not in that version is not described as if it were.
