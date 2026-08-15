#!/usr/bin/env python3
"""
build.py — converts the markdown files in content/ into index.html
using template.html.

Usage:
    pip install markdown pyyaml --break-system-packages
    python3 build.py

Edit the .md files in content/ and re-run to regenerate the site.
Drop your background image at assets/background.png (or update the
url() in assets/style.css if you use a different name/format).
"""

import os
import re
import sys
import datetime
import subprocess
import tempfile
from pathlib import Path

import markdown

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
OUTPUT = ROOT / "outputs"
OUTPUT.mkdir(exist_ok=True)


def read(name):
    return (CONTENT / name).read_text(encoding="utf-8")


def parse_frontmatter(text):
    """Very small YAML-ish frontmatter parser: key: value lines
    between --- markers. Good enough for flat string/int values."""
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.DOTALL)
    if not m:
        return {}, text
    fm_raw, body = m.groups()
    data = {}
    for line in fm_raw.splitlines():
        if not line.strip() or ":" not in line:
            continue
        key, val = line.split(":", 1)
        val = val.strip()
        if val.isdigit():
            val = int(val)
        data[key.strip()] = val
    return data, body.strip()


def md_to_html(text):
    return markdown.markdown(text, extensions=["extra"])


# ---------- about.md (has frontmatter with hero fields) ----------

about_raw = read("about.md")
about_meta, about_body_md = parse_frontmatter(about_raw)
about_body_html_full = md_to_html(about_body_md)
# use plain text (first paragraph) for the hero summary, no markup
about_body_plain = re.sub(r"<[^>]+>", "", about_body_html_full).strip()
about_body_plain = re.sub(r"\s+", " ", about_body_plain)

# ---------- experience.md -> pipeline nodes ----------
# split on "## " headings (role), keep sub-content per node

experience_raw = read("experience.md")
nodes = re.split(r"\n(?=## )", experience_raw.strip())
experience_html_parts = []
for node in nodes:
    lines = node.strip().splitlines()
    role = lines[0].replace("## ", "").strip()
    rest = "\n".join(lines[1:])
    meta_match = re.search(r"\*\*(.+?)\*\*", rest)
    meta = meta_match.group(1) if meta_match else ""
    date_match = re.search(r"`(.+?)`", rest)
    date = date_match.group(1) if date_match else ""
    body_md = re.sub(r"\*\*.+?\*\*", "", rest)
    body_md = re.sub(r"`.+?`", "", body_md)
    body_html = md_to_html(body_md.strip())
    experience_html_parts.append(f"""
    <div class="pipeline-node">
      <p class="pipeline-role">{role}</p>
      <p class="pipeline-meta">{meta}</p>
      <span class="pipeline-date mono">{date}</span>
      {body_html}
    </div>""")
experience_html = "".join(experience_html_parts)

# ---------- skills.md -> skills-grid ----------

skills_raw = read("skills.md")
skill_blocks = re.split(r"\n(?=### )", skills_raw.strip())
skills_html_parts = []
for block in skill_blocks:
    lines = block.strip().splitlines()
    title = lines[0].replace("### ", "").strip()
    body = " ".join(lines[1:]).strip()
    skills_html_parts.append(f"""
    <div>
      <h3>{title}</h3>
      <p>{body}</p>
    </div>""")
skills_html = "".join(skills_html_parts)

# ---------- certifications.md -> cert-grid ----------

certs_raw = read("certifications.md")
cert_blocks = re.split(r"\n(?=### )", certs_raw.strip())
cert_html_parts = []
for block in cert_blocks:
    lines = block.strip().splitlines()
    title = lines[0].replace("### ", "").strip()
    body = " ".join(lines[1:]).strip()
    cert_html_parts.append(f"""
    <div class="cert-card">
      <h3>{title}</h3>
      <p>{body}</p>
    </div>""")
certifications_html = "".join(cert_html_parts)
cert_count = len(cert_blocks)

# ---------- projects.md -> project-grid ----------

projects_raw = read("projects.md")
project_blocks = re.split(r"\n(?=### )", projects_raw.strip())
project_html_parts = []
for block in project_blocks:
    lines = block.strip().splitlines()
    name = lines[0].replace("### ", "").strip()
    body_lines = [l for l in lines[1:] if l.strip()]
    meta_line = body_lines[0] if body_lines else ""
    lang_match = re.search(r"`(.+?)`", meta_line)
    lang = lang_match.group(1) if lang_match else ""
    link_match = re.search(r"\((https?://[^\s)]+)\)", meta_line)
    link = link_match.group(1) if link_match else "#"
    desc = " ".join(body_lines[1:]).strip()
    project_html_parts.append(f"""
    <a class="project-card" href="{link}" target="_blank" rel="noopener">
      <div class="project-head">
        <span class="project-name">{name}</span>
        <span class="project-lang mono">{lang}</span>
      </div>
      <p class="project-desc">{desc}</p>
    </a>""")
projects_html = "".join(project_html_parts)
project_count = len(project_blocks)

# ---------- avatar ----------

_ava_candidates = [ROOT / "ava.JPG", ROOT / "ava.jpg", ROOT / "ava.png"]
_ava_src = next((p for p in _ava_candidates if p.exists()), None)
if _ava_src:
    import shutil
    shutil.copy2(_ava_src, OUTPUT / _ava_src.name)
    hero_avatar_html = (
        f'<img class="hero-avatar" src="{_ava_src.name}"'
        f' alt="{about_meta.get("name", "Profile photo")}">'
    )
else:
    hero_avatar_html = ""

# ---------- assemble ----------

template = (ROOT / "template.html").read_text(encoding="utf-8")

replacements = {
    "{{ name }}": about_meta.get("name", ""),
    "{{ role }}": about_meta.get("role", ""),
    "{{ location }}": about_meta.get("location", ""),
    "{{ email }}": about_meta.get("email", ""),
    "{{ linkedin }}": about_meta.get("linkedin", ""),
    "{{ github }}": about_meta.get("github", ""),
    "{{ status }}": about_meta.get("status", ""),
    "{{ years_experience }}": str(about_meta.get("years_experience", "")),
    "{{ years_data }}": str(about_meta.get("years_data", "")),
    "{{ about_body }}": about_body_plain,
    "{{ experience_html }}": experience_html,
    "{{ skills_html }}": skills_html,
    "{{ certifications_html }}": certifications_html,
    "{{ cert_count }}": str(cert_count),
    "{{ projects_html }}": projects_html,
    "{{ project_count }}": str(project_count),
    "{{ year }}": str(datetime.date.today().year),
    "{{ hero_avatar_html }}": hero_avatar_html,
}

html = template
for key, val in replacements.items():
    html = html.replace(key, val)

out_file = OUTPUT / "index.html"
out_file.write_text(html, encoding="utf-8")
print(f"Built {out_file}")

# ---------- PDF generation (requires WeasyPrint) ----------

PDF_NAME = "Aleksandr-Mordanov-CV.pdf"
PDF_FILE = OUTPUT / PDF_NAME

try:
    import importlib.util
    if importlib.util.find_spec("weasyprint") is None:
        raise ImportError("weasyprint not installed")

    # Avatar: root-level ava.JPG / ava.jpg / ava.png
    ava_candidates = [ROOT / "ava.JPG", ROOT / "ava.jpg", ROOT / "ava.png"]
    ava_path = next((p for p in ava_candidates if p.exists()), None)
    pdf_avatar_html = f'<img src="{ava_path.name}" alt="photo">' if ava_path else ""
    pdf_avatar_class = "" if ava_path else "no-avatar"

    pdf_template = (ROOT / "pdf_template.html").read_text(encoding="utf-8")
    pdf_replacements = {
        **replacements,
        "{{ pdf_avatar_html }}": pdf_avatar_html,
        "{{ pdf_avatar_class }}": pdf_avatar_class,
    }
    pdf_html = pdf_template
    for key, val in pdf_replacements.items():
        pdf_html = pdf_html.replace(key, val)

    # Write rendered HTML to a temp file, then convert via WeasyPrint in a
    # subprocess so DYLD_LIBRARY_PATH can be injected on macOS (Homebrew pango).
    with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False, encoding="utf-8") as fh:
        fh.write(pdf_html)
        tmp_html = fh.name

    env = os.environ.copy()
    brew_lib = "/opt/homebrew/lib"
    if os.path.isdir(brew_lib):
        existing = env.get("DYLD_LIBRARY_PATH", "")
        env["DYLD_LIBRARY_PATH"] = f"{brew_lib}:{existing}" if existing else brew_lib

    wp_script = (
        "from weasyprint import HTML; "
        f"HTML(filename={tmp_html!r}, base_url={str(ROOT)!r}).write_pdf({str(PDF_FILE)!r})"
    )
    result = subprocess.run(
        [sys.executable, "-c", wp_script],
        env=env, capture_output=True, text=True, timeout=120,
    )
    Path(tmp_html).unlink(missing_ok=True)

    if result.returncode != 0:
        print(f"PDF generation failed:\n{result.stderr[:600]}")
    else:
        print(f"Built {PDF_FILE}")

except ImportError:
    print("WeasyPrint not installed — skipping PDF (pip install weasyprint)")
except Exception as exc:
    print(f"PDF generation failed: {exc}")
