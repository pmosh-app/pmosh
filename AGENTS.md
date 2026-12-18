# AGENTS.md

Notes for coding agents and people working in this repository.

- `host/`: the programs for a pmosh user's server (python3, no other packages). Their tests: `python3 -m pytest host/tests`.
- `.claude-plugin/`, `hooks/`, `skills/`, `bin/`: the Claude Code plugin `pmosh`. Check it with `claude plugin validate --strict .`.
- `directory-plugin/`: a second plugin, `pmosh-guide`, made for Anthropic's plugin directory, which takes from an organization that is not Verified only a plugin of text: four skills (`skills/NAME/SKILL.md`), a README, the licence, its manifest and its icon. It may hold only Markdown, JSON, the plain-text LICENSE and pictures. No file in it may be named AGENTS.md, CLAUDE.md or CLAUDE.local.md, in any case, so its notes for agents are this line. No code stands outside a fenced code block, and every sentence about pmosh rests on a guide in `docs/` or on the App Store text. It does not name the file of an account's authorized SSH keys or its folder: the directory's check reads a skill that names that file next to a web address as a credential that can leave the machine, so the skills point to the guide Signing in for it. `python3 -m pytest host/tests/test_directory_plugin.py` checks these rules; `claude plugin validate --strict directory-plugin` checks its manifest.
- `docs/`: the guides. Edit the `.md` files, then run `python3 docs/build.py` to write the `.html` files the site serves.
- Every sentence in the guides has to be true for the App Store version of pmosh. A feature that is not in that version is not described as if it were.
