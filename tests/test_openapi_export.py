#################################################################################
#  Copyright (c) 2026 Contributors to the Eclipse Foundation
#
#  See the NOTICE file(s) distributed with this work for additional
#  information regarding copyright ownership.
#
#  This program and the accompanying materials are made available under the
#  terms of the Apache License, Version 2.0 which is available at
#  https://www.apache.org/licenses/LICENSE-2.0.
#
#  Unless required by applicable law or agreed to in writing, software
#  distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
#  WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
#  License for the specific language governing permissions and limitations
#  under the License.
#
#  AI Disclosure: This file was entirely AI-generated.
#  The AI-generated portions are made available under CC0-1.0 and not subject
#  to the project's license. The human contributor has reviewed and verified
#  that the code is correct.
#
#  SPDX-License-Identifier: Apache-2.0 AND CC0-1.0
#  Assisted-By: Antigravity (Gemini 3.8 Flash)
#################################################################################
"""Tests for OpenAPI export and TRG 7.02 license header preservation (#112)."""
from pathlib import Path

import pytest

from tools.export_openapi import (
    DEFAULT_OUTPUT,
    OPENAPI_LICENSE_HEADER,
    check_openapi,
    export_openapi,
    generate_openapi_yaml,
    main,
)


def test_openapi_yaml_has_license_header() -> None:
    """The committed openAPI.yaml starts with the required TRG 7.02 Apache-2.0 header."""
    assert DEFAULT_OUTPUT.is_file(), f"{DEFAULT_OUTPUT} must exist"
    lines = DEFAULT_OUTPUT.read_text(encoding="utf-8").splitlines()
    header_lines = OPENAPI_LICENSE_HEADER.splitlines()

    assert len(lines) >= len(header_lines)
    header_slice = lines[: len(header_lines)]
    assert lines[: len(header_lines)] == header_lines
    assert any("SPDX-License-Identifier: Apache-2.0" in line for line in header_slice)
    assert any("Copyright (c) 2026 Contributors to the Eclipse Foundation" in line for line in header_slice)


def test_openapi_yaml_matches_fresh_export() -> None:
    """The committed openAPI.yaml matches a fresh export with no drift."""
    committed = DEFAULT_OUTPUT.read_text(encoding="utf-8")
    fresh = generate_openapi_yaml()
    assert committed == fresh, (
        f"{DEFAULT_OUTPUT} is out of date with current application endpoints or schema. "
        "Run 'uv run python tools/export_openapi.py' to update it."
    )


def test_check_openapi_success() -> None:
    """check_openapi returns True for the committed file."""
    assert check_openapi(DEFAULT_OUTPUT) is True


def test_check_openapi_detects_mismatch(tmp_path: Path) -> None:
    """check_openapi returns False when content differs or file is missing."""
    missing_file = tmp_path / "missing.yaml"
    assert check_openapi(missing_file) is False

    modified_file = tmp_path / "modified.yaml"
    modified_file.write_text("openapi: 3.1.0\ninfo: {}\n", encoding="utf-8")
    assert check_openapi(modified_file) is False


def test_cli_check_mode(capsys: pytest.CaptureFixture[str]) -> None:
    """CLI --check returns 0 for up-to-date file and prints confirmation."""
    exit_code = main(["--check"])
    assert exit_code == 0
    captured = capsys.readouterr()
    assert "is up to date and preserves license header" in captured.out


def test_cli_check_mode_failure(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """CLI --check returns 1 when file does not match or is missing."""
    missing = tmp_path / "nonexistent.yaml"
    assert main(["--check", "-o", str(missing)]) == 1
    captured = capsys.readouterr()
    assert "does not exist" in captured.err

    stale = tmp_path / "stale.yaml"
    stale.write_text("openapi: 3.1.0\n", encoding="utf-8")
    assert main(["--check", "-o", str(stale)]) == 1
    captured = capsys.readouterr()
    assert "differs from fresh export" in captured.err


def test_export_openapi_writes_to_custom_path(tmp_path: Path) -> None:
    """export_openapi writes the expected content with license header to a specified file."""
    out_file = tmp_path / "custom_openapi.yaml"
    result = export_openapi(out_file)
    assert result == out_file
    assert out_file.is_file()

    content = out_file.read_text(encoding="utf-8")
    assert content == generate_openapi_yaml()
