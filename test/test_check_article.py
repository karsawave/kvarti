"""Runs check_article.py on small articles. Usage: python test/test_check_article.py"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills/kvarti"
SCRIPT = SKILL / "scripts/check_article.py"
BODY = "The answer comes first.\n\n## Move the images\n\nStart with the largest file.\n"
META = {
    "title": "Make a slow page fast",
    "slug": "make-slow-page-fast",
    "language": "en",
    "meta_title": "Make a Slow Page Fast: Start With Images",
    "meta_description": "Find the largest file on the page, shrink it, and measure again. A short guide with the exact steps.",
}


class CheckArticleTest(unittest.TestCase):
    def check(self, body=BODY, profile=None, code=0, **changes):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root) / "articles/example"
            folder.mkdir(parents=True)
            (folder / "article.md").write_text(body, encoding="utf-8")
            (folder / "meta.json").write_text(json.dumps({**META, **changes}), encoding="utf-8")
            # Always written, so a real profile above the temp folder is never picked up.
            (Path(root) / ".kvarti.json").write_text(json.dumps(profile or {}), encoding="utf-8")
            return self.run_script(folder, code=code)

    def run_script(self, *arguments, code):
        done = subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, arguments)],
                              capture_output=True, encoding="utf-8")
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout + done.stderr

    def test_clean_article_is_ready(self):
        output = self.check()
        self.assertIn("Status: ready", output)
        self.assertIn("100/100", output)
        self.assertNotIn("Warnings", output)

    def test_placeholders_block_and_lower_the_score(self):
        output = self.check(BODY + "\n[ISI ROMA: hasil uji]\n", excerpt="[FILL: excerpt]", code=1)
        self.assertIn("[ISI ROMA: hasil uji]", output)
        self.assertIn("60/100", output)

    def test_unchecked_and_unsourced_facts_block(self):
        facts = [{"claim": "Costs 5 dollars", "source": "https://example.com", "time_sensitive": True, "checked": None},
                 {"claim": "Checked tomorrow", "source": "x", "time_sensitive": True, "checked": "2999-01-01"},
                 {"claim": "No proof"}]
        output = self.check(facts=facts, code=1)
        self.assertIn('check date: "Costs 5 dollars"', output)
        self.assertIn('check date: "Checked tomorrow"', output)
        self.assertIn('without a source: "No proof"', output)
        self.assertIn("80/100", output)

    def test_headings_in_code_do_not_count(self):
        self.check(BODY + "\n```bash\n# a comment\n![](x.png)\n```\n")

    def test_h1_and_heading_jump(self):
        output = self.check("# Title\n\nText.\n\n## Two\n\n#### Four\n", code=1)
        self.assertIn("H1 in the body", output)
        self.assertIn("jumps from H2 to H4", output)

    def test_image_without_alt(self):
        self.assertIn("no alt text", self.check(BODY + "\n![](a.png)\n", code=1))

    def test_missing_field_and_bad_slug(self):
        output = self.check(slug="Bad Slug", meta_title="", code=1)
        self.assertIn("meta_title is missing", output)
        self.assertIn('slug "Bad Slug"', output)

    def test_default_limit_warns_but_house_limit_blocks(self):
        long_title = "x" * 80
        self.assertIn("Warnings (1)\n- title is 80, maximum 70", self.check(title=long_title))
        output = self.check(title=long_title, profile={"limits": {"title": [1, 60], "tags": [1, 6]}}, code=1)
        self.assertIn("title is 80, maximum 60", output)
        self.assertIn("tags is missing", output)
        self.assertNotIn("Warnings", output)

    def test_paragraph_and_internal_link_limits(self):
        body = "One. Two. Three.\n\n[a](/blog/a) [b](https://example.com/b) [c](https://example.com.evil.test/c)\n"
        profile = {"site": {"url": "https://example.com/"},
                   "limits": {"paragraph_sentences": [None, 2], "internal_links": [3, None]}}
        output = self.check(body, profile, code=1)
        self.assertIn("paragraph_sentences is 3, maximum 2", output)
        self.assertIn("internal_links is 2, minimum 3", output)

    def test_voice_rules(self):
        profile = {"voice": {"avoid": ["Anda", "\u2014"], "exact_case": ["Kamu"]}}
        output = self.check("Bandara ramai\u2014sekali. Jika anda siap, kamu bisa. Kamu juga.\n", profile, code=1)
        self.assertIn('"Anda" is on the avoid list of the profile, found 1 time(s)', output)
        self.assertIn('"\u2014" is on the avoid list', output)
        self.assertIn('"Kamu" is written with other capitals 1 time(s)', output)

    def test_stock_phrase_is_a_warning(self):
        self.assertIn('Stock phrase "di era digital"', self.check("Di era digital, semua cepat.\n"))

    def test_canonical_and_faq_must_match(self):
        profile = {"site": {"url": "https://example.com", "article_path": "/blog/{slug}"}}
        output = self.check(profile=profile, canonical="https://example.com/blog/other",
                            faqs=[{"question": "Not in the text?", "answer": "No."}], code=1)
        self.assertIn("https://example.com/blog/make-slow-page-fast", output)
        self.assertIn('not in article.md: "Not in the text?"', output)

    def test_broken_input_explains_itself(self):
        self.assertIn('Unknown limit "titel"', self.check(profile={"limits": {"titel": [1, 2]}}, code=2))
        self.assertIn('"tags" in meta.json must be a list', self.check(tags="one", code=2))
        self.assertIn("does not exist", self.run_script(SKILL / "nowhere", code=2))

    def test_bundled_example_and_profiles(self):
        example = SKILL / "examples/meta-keywords"
        output = self.run_script(example, "--profile", SKILL / "assets/profile.example.json", code=0)
        self.assertNotIn("Warnings", output)
        output = self.run_script(example, "--profile", SKILL / "assets/profile.strict.example.json", code=1)
        self.assertIn("minimum 800", output)


if __name__ == "__main__":
    unittest.main()
