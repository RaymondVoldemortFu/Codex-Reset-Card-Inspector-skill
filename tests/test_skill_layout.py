from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SkillLayoutTests(unittest.TestCase):
    def test_required_files_exist(self) -> None:
        required = [
            ROOT / "skill" / "SKILL.md",
            ROOT / "skill" / "agents" / "openai.yaml",
            ROOT / "skill" / "scripts" / "inspect_reset_cards.py",
        ]
        for path in required:
            with self.subTest(path=path):
                self.assertTrue(path.is_file())

    def test_skill_frontmatter(self) -> None:
        text = (ROOT / "skill" / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        frontmatter = text.split("---", 2)[1]
        self.assertIn("name: codex-reset-card-inspector", frontmatter)
        self.assertIn("description:", frontmatter)


if __name__ == "__main__":
    unittest.main()

