# CV refresh design

## Goal

Make the English-language CV easy to scan for Data Platform Engineer / Architect roles. Keep the official Lead Data Engineer title under EPAM rather than presenting the target role as an employment title.

## Content

- Lead with a short platform engineering summary and a prominent PDF download. The opening should show architectural scope and operational ownership, not a list of tools. On the site, surface the 2026 converter's throughput and latency as a proof point and label them as results for that workload. Keep existing contact, location, education, and employment information unless superseded by confirmed updates.
- Under EPAM, lead with the 2026 JSON-to-Delta converter and the 2025 retail CDC data product. In the 2026 case, distinguish the team's system from the candidate's contributions: co-designed the architecture, designed and implemented observability and SLO measurement, built Grafana dashboards and alerts, and contributed to rollout and documentation. Show 30–40 TB/day of compressed JSON across 6–7 million files per day, with a 20-minute SLO and observed p95 of 2 minutes measured from JSON availability in S3 to data availability in Delta. For 2025, describe ownership of the event-to-gold architecture, SCD Type 2, and PII pseudonymization under organizational data-handling policies.
- Write experience bullets around ownership, technical decisions, scale, and outcomes. Use role-relevant terms where the experience supports them, such as schema evolution, observability, SLOs, change data capture (CDC), and data governance. Do not invent baselines, savings, adoption, or team-wide contributions.
- Group skills around platform architecture, data processing, languages, infrastructure, and observability. Surface the most relevant terms first within Skills. Retain spoken languages; avoid time-sensitive years-of-use counters.
- List the four confirmed 2026 certifications with issue dates. Keep older certifications under Previously earned without asserting current validity.
- Replace legacy project cards with Family Archive, Math Racers, Solfège Exercises, Label System, Portuguese Expenses, and Fuel & Weather Bot. Each card covers the problem, implementation, and intended audience based on local source, with a repository link. Keep employer projects distinct from personal portfolio work and omit private details.

## Site, PDF, and build

- Retain the Python static build and Markdown source files. Use the approved light, single-column site design with a clear section hierarchy, section navigation, and responsive project cards.
- Render the same profile, employment history, skills, education, and certifications in a single-column, selectable-text PDF with conventional section headings. Place contact information in the document body, without an image, sidebar, or layout table. Link to the portfolio instead of reproducing all six cards. Keep all résumé text visible to readers.
- Keep the AWS deployment workflow and infrastructure out of scope. Do not deploy.

## Acceptance

- Site and PDF agree on titles, dates, certifications, and the wording and scope of the conversion metrics.
- The site has six complete project cards without placeholders, working section links, and a working PDF download.
- Verify the static build and mobile readability. Extract the PDF text and check that contact information, section headings, employment dates, and metrics appear in reading order. Keep the PDF below 2.5 MB for Greenhouse's documented parser limit; do not claim compatibility with every ATS.

## Recruiting evidence

- [Greenhouse parsing guidance](https://support.greenhouse.io/hc/en-us/articles/200989175-Unsuccessful-resume-parse) identifies columns, graphics, tables, headers and footers, and contact information in text boxes as potential parsing problems. This supports a simple layout and a local text-extraction check, not a claim that the PDF will pass every parser.
- [Greenhouse recruiter guidance](https://www.greenhouse.com/blog/get-hired-a-recruiters-advice-for-job-seekers) recommends foregrounding skills and experience relevant to the position. The base CV targets data platform roles; application-specific versions can emphasize different verified strengths.
- Direct postings from [LawZero](https://job-boards.greenhouse.io/lawzero/jobs/4401056009), [Astranis](https://job-boards.greenhouse.io/astranis/jobs/4713723006), and [Pattern](https://jobs.lever.co/pattern/f771a1f8-08ed-4fe7-969a-7b11a75687a5) illustrate recurring signals: throughput and reliability, architecture and governance, and observability and ownership. The two EPAM cases provide distinct evidence for these signals.
