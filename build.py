#!/usr/bin/env python3
"""
build.py — converts the markdown files in content/ into index.html
using template.html.

Usage:
    python3 -m pip install markdown weasyprint
    python3 build.py

Edit the .md files in content/ and re-run to regenerate the site.
"""

import os
import re
import sys
import datetime
import hashlib
import subprocess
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
# Use the same plain-text summary on the site and in the PDF.
about_body_plain = re.sub(r"<[^>]+>", "", about_body_html_full).strip()
about_body_plain = re.sub(r"\s+", " ", about_body_plain)

# ---------- experience.md -> employment and education ----------

experience_raw = read("experience.md")
nodes = re.split(r"\n(?=## )", experience_raw.strip())
experience_html_parts = []
education_html = ""
for node in nodes:
    lines = node.strip().splitlines()
    role = lines[0].removeprefix("## ").strip()
    details = [line for line in lines[1:] if line.strip()]
    meta = details[0].replace("**", "")
    date = details[1].strip("`")
    body_md = "\n".join(lines[lines.index(details[1]) + 1:]).strip()
    body_html = md_to_html(re.sub(r"^### ", "#### ", body_md, flags=re.MULTILINE))
    if role == "Education":
        education_html = f'<h3>{meta}</h3><p class="entry-date">{date}</p>{body_html}'
        continue
    experience_html_parts.append(f"""
    <article class="entry">
      <h3>{role}</h3>
      <p class="entry-meta">{meta}</p>
      <p class="entry-date">{date}</p>
      {body_html}
    </article>""")
experience_html = "".join(experience_html_parts)

# ---------- ai-engineering.md ----------

ai_engineering_html = md_to_html(read("ai-engineering.md"))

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
    body = "\n".join(lines[1:]).strip()
    cert_html_parts.append(f"""
    <div class="cert-card">
      <h3>{title}</h3>
      {md_to_html(body)}
    </div>""")
certifications_html = "".join(cert_html_parts)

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
        <h3 class="project-name">{name}</h3>
        <p class="project-lang">{lang}</p>
      </div>
      <p class="project-desc">{desc}</p>
    </a>""")
projects_html = "".join(project_html_parts)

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
    "{{ linkedin_display }}": about_meta.get("linkedin", "").removeprefix("https://www.").rstrip("/"),
    "{{ github_display }}": about_meta.get("github", "").removeprefix("https://").rstrip("/"),
    "{{ status }}": about_meta.get("status", ""),
    "{{ portfolio }}": about_meta.get("portfolio", ""),
    "{{ proof_volume }}": about_meta.get("proof_volume", ""),
    "{{ proof_latency }}": about_meta.get("proof_latency", ""),
    "{{ about_body }}": about_body_plain,
    "{{ experience_html }}": experience_html,
    "{{ ai_engineering_html }}": ai_engineering_html,
    "{{ skills_html }}": skills_html,
    "{{ certifications_html }}": certifications_html,
    "{{ projects_html }}": projects_html,
    "{{ education_html }}": education_html,
    "{{ year }}": str(datetime.date.today().year),
    "{{ hero_avatar_html }}": hero_avatar_html,
}

# ---------- PDF generation (requires WeasyPrint) ----------

PDF_NAME = "Aleksandr-Mordanov-CV.pdf"
PDF_FILE = OUTPUT / PDF_NAME

pdf_html = (ROOT / "pdf_template.html").read_text(encoding="utf-8")
for key, val in replacements.items():
    pdf_html = pdf_html.replace(key, val)

# WeasyPrint loads Pango from Homebrew's library directory on macOS.
env = os.environ.copy()
brew_lib = "/opt/homebrew/lib"
if os.path.isdir(brew_lib):
    existing = env.get("DYLD_LIBRARY_PATH", "")
    env["DYLD_LIBRARY_PATH"] = f"{brew_lib}:{existing}" if existing else brew_lib

subprocess.run(
    [sys.executable, "-m", "weasyprint", "-", str(PDF_FILE)],
    input=pdf_html.encode("utf-8"), env=env, check=True, timeout=120,
)
print(f"Built {PDF_FILE}")

# ---------- site ----------


def content_version(path):
    """The deploy caches non-HTML files as immutable, so their URLs must change with content."""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


html = template
for key, val in {
    **replacements,
    "{{ css_version }}": content_version(ROOT / "assets/style.css"),
    "{{ pdf_version }}": content_version(PDF_FILE),
}.items():
    html = html.replace(key, val)

out_file = OUTPUT / "index.html"
out_file.write_text(html, encoding="utf-8")
print(f"Built {out_file}")
