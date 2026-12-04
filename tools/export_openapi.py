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
"""Export the combined OpenAPI 3.1 specification preserving the TRG 7.02 license header."""
from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

import yaml

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scaffold.app import create_app  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = REPO_ROOT / "docs" / "api" / "openAPI.yaml"

OPENAPI_LICENSE_HEADER = """\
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
#  SPDX-License-Identifier: Apache-2.0
#################################################################################
"""


def generate_openapi_yaml() -> str:
    """Generate the combined OpenAPI 3.1 YAML document with the TRG 7.02 license header."""
    app = create_app()
    spec = app.openapi()
    dumped = yaml.safe_dump(spec, sort_keys=False)
    return f"{OPENAPI_LICENSE_HEADER}\n{dumped}"


def export_openapi(output_path: Path | str = DEFAULT_OUTPUT) -> Path:
    """Export the combined OpenAPI specification to the given file path."""
    target = Path(output_path)
    content = generate_openapi_yaml()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return target


def check_openapi(target_path: Path | str = DEFAULT_OUTPUT) -> bool:
    """Check if the target file matches a fresh export and preserves the license header."""
    target = Path(target_path)
    if not target.is_file():
        return False
    current = target.read_text(encoding="utf-8")
    expected = generate_openapi_yaml()
    return current == expected


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Export the combined OpenAPI 3.1 document with the TRG 7.02 license header."
    )
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Path to output OpenAPI YAML file (default: docs/api/openAPI.yaml)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check whether the committed OpenAPI YAML file matches fresh export instead of writing.",
    )
    args = parser.parse_args(argv)

    if args.check:
        if not args.output.is_file():
            print(f"Error: {args.output} does not exist.", file=sys.stderr)
            return 1
        if not check_openapi(args.output):
            print(
                f"Error: {args.output} differs from fresh export or is missing license header.\n"
                f"Run 'uv run python tools/export_openapi.py' to update it.",
                file=sys.stderr,
            )
            return 1
        print(f"OK: {args.output} is up to date and preserves license header.")
        return 0

    out = export_openapi(args.output)
    print(f"Exported OpenAPI 3.1 specification to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
