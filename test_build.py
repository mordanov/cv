import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent


class BuildTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        work = cls.enterClassContext(tempfile.TemporaryDirectory())
        root = Path(work)
        shutil.copytree(ROOT / "content", root / "content")
        for name in ("build.py", "template.html", "pdf_template.html"):
            shutil.copyfile(ROOT / name, root / name)
        shutil.copytree(ROOT / "assets", root / "assets")
        cls.build = subprocess.run(
            [sys.executable, str(root / "build.py")],
            capture_output=True, text=True, check=True,
        )
        cls.html = (root / "outputs/index.html").read_text(encoding="utf-8")
        cls.pdf = root / "outputs/Aleksandr-Mordanov-CV.pdf"
        cls.css = root / "assets/style.css"

    def test_site_exposes_each_section_and_download(self):
        self.assertRegex(self.html, r'href="Aleksandr-Mordanov-CV\.pdf\?v=\w+" download')
        for section in ("experience", "ai-engineering", "skills", "certifications", "education", "projects"):
            with self.subTest(section=section):
                self.assertIn(f'href="#{section}"', self.html)
                self.assertIn(f'id="{section}"', self.html)
        self.assertNotIn("TODO:", self.html)
        self.assertEqual(self.html.count('class="project-card"'), 6)

    def test_cached_files_are_versioned_by_content(self):
        # Deploy serves non-HTML files as immutable for a year, so URLs must change with content.
        for path, prefix in ((self.css, "assets/style.css"), (self.pdf, "Aleksandr-Mordanov-CV.pdf")):
            with self.subTest(file=prefix):
                digest = hashlib.sha256(path.read_bytes()).hexdigest()[:12]
                self.assertIn(f'{prefix}?v={digest}"', self.html)
        self.assertIsNone(re.search(r'href="assets/style\.css"', self.html))

    @unittest.skipUnless(shutil.which("pdftotext"), "Poppler is required for PDF extraction")
    def test_pdf_extracts_in_reading_order(self):
        self.assertTrue(self.pdf.is_file(), self.build.stdout + self.build.stderr)
        self.assertLess(self.pdf.stat().st_size, 2_500_000)
        text = subprocess.check_output(["pdftotext", str(self.pdf), "-"], text=True)
        headings = ["Summary", "Experience", "AI-Assisted Engineering", "Skills", "Certifications", "Education", "Portfolio"]
        lines = [line.strip() for line in text.splitlines()]
        for heading in headings:
            self.assertIn(heading, lines)
        positions = [lines.index(heading) for heading in headings]
        self.assertEqual(positions, sorted(positions))
        self.assertRegex("\n".join(lines[:positions[0]]), r"\b[\w.+-]+@[\w.-]+\.[a-z]+\b")
        for version in (self.html, text):
            self.assertRegex(version, r"30[–-]40\s+TB")
            self.assertRegex(version, r"p95\s+(?:of\s+)?2\s+minutes")
            self.assertRegex(version, r"6[–-]7\s+million")
            self.assertRegex(version, r"SLO of 20\s+minutes")
            self.assertIn("English — C1, Spanish — A2", version)
            self.assertRegex(version, r"Spec-driven\s+development")
            self.assertRegex(version, r"(?i)up\s+to\s+80%")
        self.assertNotIn("Family Archive", text)


if __name__ == "__main__":
    unittest.main()
