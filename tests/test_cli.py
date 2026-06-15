"""
Targeted unit tests for ``eigenstate_dictionary.cli`` (PRI-1190).

Covers the three highest-risk uncovered paths in the offline CLI:

1. argparse wiring + non-zero exit code when no subcommand is given.
2. ``map`` happy path — JSON-serialised eigenstate coordinate on stdout.
3. ``validate`` path — exercises the ``cmd_validate`` branch that delegates to
   ``eigenstate_dictionary._validator.validate_coordinate``.

Note: the CLI is fully offline (no HTTP client / auth). PRI-1190's original
description referenced an ``EigenstateDictionaryClient`` auth path that does not
exist in this module; we therefore cover the in-process delegation to
``_validator`` instead, which is the analogous failure-surface boundary.
"""

import json

import pytest

from eigenstate_dictionary import cli


def _run_cli(monkeypatch, argv):
    """Invoke ``cli.main()`` with a synthetic ``sys.argv``."""
    monkeypatch.setattr("sys.argv", ["eigenstate-dict", *argv])
    cli.main()


class TestCliArgparseWiring:
    def test_no_subcommand_exits_nonzero(self, monkeypatch, capsys):
        """argparse must reject invocation without a subcommand (exit code 2)."""
        monkeypatch.setattr("sys.argv", ["eigenstate-dict"])
        with pytest.raises(SystemExit) as excinfo:
            cli.main()
        assert excinfo.value.code == 2
        # argparse writes the usage/error to stderr
        assert "usage" in capsys.readouterr().err.lower()


class TestCliMapHappyPath:
    def test_map_prints_valid_eigenstate_json(self, monkeypatch, capsys):
        """``map <word>`` prints a JSON-decodable PRR coordinate to stdout."""
        _run_cli(monkeypatch, ["map", "ocean"])
        payload = json.loads(capsys.readouterr().out)
        for key in ("lemma", "theta", "r", "eta", "domain", "eigenenergy"):
            assert key in payload, f"missing key: {key}"
        assert payload["lemma"] == "ocean"
        assert 0.0 <= payload["theta"] <= 360.0
        assert 0.0 <= payload["r"] <= 1.0


class TestCliValidateDelegation:
    def test_validate_delegates_to_validator(self, monkeypatch, capsys):
        """``validate <word>`` runs ``map_word`` + ``validate_coordinate`` and
        emits the validator's ``to_dict()`` payload."""
        _run_cli(monkeypatch, ["validate", "ocean"])
        result = json.loads(capsys.readouterr().out)
        # validate_coordinate.to_dict() always includes at minimum a verdict
        # field; we don't assert the verdict value (data-dependent) — only that
        # the delegation path executed and returned a dict-shaped payload.
        assert isinstance(result, dict)
        assert result, "validator returned empty payload"
