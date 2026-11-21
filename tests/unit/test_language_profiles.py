# Copyright 2026 Google LLC.
# SPDX-License-Identifier: Apache-2.0

"""Check that language profiles follow contributing/language_extension.md."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
PREFLIGHT = ROOT / "resources/preflight.md"
ROW = re.compile(r"^\| (.+?) \| `([^`]+)` \| \[[^\]]+\]\((languages/[^)]+\.md)\) \|$")


def registered() -> dict[str, tuple[str, str]]:
  rows = {}
  for line in PREFLIGHT.read_text(encoding="utf-8").splitlines():
    match = ROW.match(line)
    if match:
      language, pattern, path = match.groups()
      rows[path] = (language, pattern)
  return rows


def test_every_profile_is_registered_in_the_preflight() -> None:
  profiles = {f"languages/{p.name}" for p in (ROOT / "resources/languages").glob("*.md")}
  assert profiles, "no language profiles found"
  assert set(registered()) == profiles


def test_profiles_have_the_required_sections() -> None:
  for path, (language, pattern) in registered().items():
    assert pattern.startswith("*."), f"{path}: pattern must be a file glob"
    text = (ROOT / "resources" / path).read_text(encoding="utf-8")
    headings = re.findall(r"^(#{1,3}) (.+)$", text, re.M)
    assert headings[0] == ("#", f"{language} Language Profile"), path
    second = {title for level, title in headings if level == "##"}
    assert {"Recognize", "Skill Notes"} <= second, f"{path}: missing sections"
    assert "../preflight.md" in text, f"{path}: must link back to the preflight"


def test_julia_consumes_only_the_eatme_readiness_contract() -> None:
  text = (ROOT / "resources/languages/julia.md").read_text(encoding="utf-8")
  assert "**Read only `status-for-egm`.**" in text
  assert "Only `eatme-state-ready` permits consumption" in text
  assert "without further EatMe verification" in text
  assert "does not certify package correctness, passing tests, or scientific validity" in text
  assert "Do not fall back to a partial or stale map" in text
  expected = {
      "partial": "complete its work",
      "stale": "refresh them",
      "invalid": "repair or regenerate them",
      "unknown": "establish readiness",
  }
  for state, action in expected.items():
    row = next(line for line in text.splitlines() if f"| `eatme-state-{state}` |" in line)
    assert "Do not consume the outputs" in row
    assert action in row and "check again" in row
  assert "fill.status" not in text and "source.status" not in text
