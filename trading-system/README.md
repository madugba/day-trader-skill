# trading-system

The intelligence layer above the 11 `trader-*` skills: central rules,
knowledge, a validation pipeline, risk procedures, and persistent memory.
It does not change any skill. It adds files that Claude reads and a
preflight script that checks the personal configuration.

Not financial advice. Most people who day trade lose money. Paper trading is
the default and nothing here places an order.

## Quick start

```bash
cd trading-system
bash scripts/setup.sh                 # creates trader/, links the skills, copies the config template if absent
# open context/USER_PROFILE.md and trader/config.json with Claude and fill in every <<SET: ...>>
python3 scripts/preflight.py          # must pass before sizing, risk checks, or the broker skill
claude                                # start Claude Code in this folder: CLAUDE.md loads automatically
```

Requirements: Python 3.8 or newer. The skills use only the standard library.
The SEC-based tools need a name and email in `sec_user_agent` (kept in your
own `trader/config.json`, which is git-ignored).

## Layout

See `context/README.md` for the file map, the authority hierarchy, and the
rules for adding knowledge. `CLAUDE.md` is the control file and holds the
context-loading protocol.

## Tests

From the repository root:

```bash
python3 -m unittest discover -s tests -v
```

`tests/test_trading_system.py` covers this folder. One pre-existing test in
`tests/test_entry.py` depends on the calendar date (see
`context/KNOWLEDGE_BASE.md`).
