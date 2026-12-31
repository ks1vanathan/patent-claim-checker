"""Tests for the command line, including its exit codes."""

from patent_claim_checker.cli import main


def run(tmp_path, content: bytes) -> int:
    file = tmp_path / "claims.txt"
    file.write_bytes(content)
    return main(["check", str(file)])


def test_clean_file(tmp_path, capsys):
    assert run(tmp_path, b"1. A pump comprising a motor.") == 0
    assert "Claims checked: 1. Possible errors: 0." in capsys.readouterr().out


def test_file_with_an_error(tmp_path, capsys):
    assert run(tmp_path, b"1. A pump, wherein the motor is off.") == 1
    assert 'Claim 1: "the motor" has not been introduced' in capsys.readouterr().out


def test_reads_old_windows_text_encoding(tmp_path):
    assert run(tmp_path, "1. A pump at 150 °C.".encode("cp1252")) == 0


def test_no_claims_and_missing_file(tmp_path):
    assert run(tmp_path, b"nothing here") == 2
    assert main(["check", str(tmp_path / "missing.txt")]) == 2
