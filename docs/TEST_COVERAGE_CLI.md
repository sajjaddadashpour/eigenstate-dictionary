# CLI test coverage — `eigenstate_dictionary/cli.py`

Tracking issue: PRI-1190 (follow-up to PRI-1187).

## Status

| metric | before PRI-1190 | after PRI-1190 |
| ------ | --------------- | -------------- |
| statements | 53 | 53 |
| covered | 0 | 46 |
| coverage | **0%** | **87%** |
| tests | 0 | 3 (`tests/test_cli.py`) |

Reproduce:

```
python -m coverage run --source=eigenstate_dictionary.cli -m pytest tests/
python -m coverage report --include='eigenstate_dictionary/cli.py'
```

## Covered paths (3 targeted tests)

1. **argparse wiring + exit code on bad args** — `eigenstate-dict` with no
   subcommand raises `SystemExit(2)` and writes a usage line to stderr.
2. **`map` happy path** — `eigenstate-dict map ocean` prints a JSON-decodable
   PRR coordinate (`lemma`, `theta`, `r`, `eta`, `domain`, `eigenenergy`).
3. **`validate` delegation path** — `eigenstate-dict validate ocean` exercises
   `cmd_validate`, which delegates to `eigenstate_dictionary._validator.validate_coordinate`
   and emits its `to_dict()` payload.

## Remaining gaps (7 statements)

Lines 32, 36, 40–41, 45–46, 98 — the `cmd_batch`, `cmd_distance`,
`cmd_combine`, `cmd_disambiguate` dispatch bodies and the `__main__` guard.
Each is a 1–2 line wrapper around an already-tested `_calculator` function;
they were left out of this PR to keep the surface minimal per PRI-1190's
"3 targeted unit tests" scope.

## Out of scope (carried forward from PRI-1190 description)

- Full coverage of `_validator.py` (~73%).
- The `client.py` behaviour bugs flagged in earlier inventory work — those are
  code-change tickets, not test-coverage tickets.

> Note: PRI-1190 originally referenced an `EigenstateDictionaryClient` auth-error
> path through `cli.py`. The current CLI is fully offline (no HTTP client), so
> the analogous boundary — delegation to `_validator` — is covered instead.
