# Aleksandr Mordanov — CV site

A static personal card site. Content lives in `content/*.md`;
`build.py` assembles it into `outputs/index.html` using the template
`template.html` + `assets/style.css`.

## Quick start

```bash
pip install markdown --break-system-packages
python3 build.py
```

Open `outputs/index.html` in a browser — or upload the entire `outputs/`
folder (plus `assets/`) to any static host (GitHub Pages, Netlify, S3, a
plain shared host — no server required).

## How to edit content

Edit the relevant `.md` file and re-run `python3 build.py`.

- `content/about.md` — name, role, contacts, stats in the hero block
  (frontmatter between `---`), plus the summary text
- `content/experience.md` — work history; format: `## Role` /
  `**Company**` / `` `dates` `` / bullet list
- `content/skills.md` — sections `### Heading` + one-line skill list
- `content/certifications.md` — sections `### Issuer` + cert list
- `content/projects.md` — sections `### repo-name`, second line
  `` `Language` `` + `[text](link)`, followed by a description

`projects.md` has six selected repositories with `TODO:` placeholders —
fill in a single line describing what each project does (GitHub API does not
return a description when you haven't set one).

## Background image (ultra-hi-tech style)

Generate an image with any AI image tool and place it at
`assets/background.png` (same filename — it will replace the current
placeholder). Landscape orientation, 1920×1080 or higher works best.
A dark or muted background reads better — the panels are semi-transparent
(glass effect), not opaque.

To use a different format (`.png`, `.webp`) change the path in
`assets/style.css`, property `.bg-layer { background-image: url(...) }`.

## Design

- Fonts: Space Grotesk (headings), Inter (body), JetBrains Mono
  (labels/dates/tags) — loaded from Google Fonts; for a fully offline
  version you can self-host them.
- Accent colours: cyan `#00e5ff` (data/status), amber `#ffb020`
  (dates/role).
- Signature element — a vertical "pipeline" line in the Experience block
  (git-log / ETL-graph style), replacing a plain timeline.
- Responsive layout and `prefers-reduced-motion` support included.

## Deploy to GitHub Pages (fastest option)

1. Create a repository, e.g. `mordanov/cv`
2. Push the contents of `outputs/` (index.html + assets/) to the root
   or to a `gh-pages` branch
3. Settings → Pages → Source → choose branch / folder
4. Site will be live at `https://mordanov.github.io/cv/`

To use a custom domain, add a `CNAME` file to the same repository.

## AWS deployment (S3 + CloudFront + Route53)

A ready-to-deploy CloudFormation template lives at
`cloudformation/site.yaml`. It creates:

- An **S3 bucket** (private) that stores the site files
- A **CloudFront distribution** with HTTPS, HTTP/2, and gzip/brotli
  compression
- An **ACM TLS certificate** (auto-validated via Route53 DNS)
- A **Route53 A record** pointing `aleksandr-mordanov.click` to
  CloudFront

> **Important:** deploy the stack to **us-east-1** — ACM certificates
> used by CloudFront must live in that region.

**Required parameters:**

| Parameter | Description |
| --- | --- |
| `DomainName` | Apex domain (default: `aleksandr-mordanov.click`) |
| `HostedZoneId` | Route53 hosted zone ID for the domain |

**Required GitHub secrets for CI/CD:**

| Secret | Value |
| --- | --- |
| `AWS_ACCESS_KEY_ID` | IAM user access key with S3 + CloudFront + CloudFormation permissions |
| `AWS_SECRET_ACCESS_KEY` | Corresponding secret |
| `HOSTED_ZONE_ID` | Route53 hosted zone ID for the domain (e.g. `Z0123456ABCDEFG`) |

The pipeline creates or updates the CloudFormation stack on every push to
`main`, then reads the S3 bucket name and CloudFront distribution ID from
the stack outputs — no extra secrets needed for those.

> **First push to `main`** will take ~15 minutes while AWS provisions the
> ACM certificate (DNS-validated via Route53) and the CloudFront distribution.

The GitHub Actions pipeline (`.github/workflows/pipeline.yml`) runs on
every push to `main`: lints markdown, builds the site, syncs `outputs/`
and `assets/` to S3, then invalidates the CloudFront cache.
