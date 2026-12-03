# Aleksandr Mordanov — CV site

A static CV and portfolio. `build.py` renders the Markdown in `content/`
into `outputs/index.html` and a single-column PDF using `template.html`
and `pdf_template.html`.

## Quick start

```bash
python3 -m pip install markdown weasyprint
python3 build.py
mkdir -p outputs/assets
cp assets/style.css outputs/assets/
```

Open `outputs/index.html` in a browser or upload the bundled `outputs/`
directory to a static host. WeasyPrint needs Pango on the build machine
(`brew install pango` on macOS).

## How to edit content

Edit the relevant `.md` file and re-run `python3 build.py`.

- `content/about.md` — target role, contacts, portfolio URL, and headline
  metrics in the frontmatter between `---`, followed by the shared summary
- `content/experience.md` — work history; format: `## Role` /
  `**Company**` / `` `dates` `` / project headings and bullet lists.
  Keep education under `## Education`
- `content/ai-engineering.md` — Markdown bullet list for the
  AI-Assisted Engineering section
- `content/skills.md` — sections `### Heading` + one-line skill list
- `content/certifications.md` — sections with Markdown bullet lists
- `content/projects.md` — sections `### repo-name`, second line
  `` `Language` `` + `[text](link)`, followed by a description

The website shows all portfolio cards. The PDF uses the same CV text and
links to the portfolio instead of duplicating the cards.

Run `python3 -m unittest -v test_build` to check the generated documents.
Install Poppler to enable the PDF text-extraction check.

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
