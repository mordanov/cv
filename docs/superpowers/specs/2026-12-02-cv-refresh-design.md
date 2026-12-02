# CV refresh design

## Goal

Make the English-language CV easy to scan for Data Platform Engineer / Architect roles. Keep the official Lead Data Engineer title under EPAM rather than presenting the target role as an employment title.

## Content

- Lead with a short platform engineering summary and a prominent PDF download. Keep existing contact, location, education, and employment information unless superseded by confirmed updates.
- Under EPAM, lead with the 2026 JSON-to-Delta converter and the 2025 retail CDC data product. In the 2026 case, distinguish the team's system from the candidate's contributions: co-designed the architecture, designed and implemented observability and SLO measurement, built Grafana dashboards and alerts, and contributed to rollout and documentation. Show 30–40 TB/day of compressed JSON across 6–7 million files per day, with a 20-minute SLO and observed p95 of 2 minutes measured from JSON availability in S3 to data availability in Delta. For 2025, describe ownership of the event-to-gold architecture, SCD Type 2, and PII pseudonymization under organizational data-handling policies.
- Group skills around platform architecture, data processing, languages, infrastructure, and observability. Retain spoken languages; avoid time-sensitive years-of-use counters.
- List the four confirmed 2026 certifications with issue dates. Keep older certifications under Previously earned without asserting current validity.
- Replace legacy project cards with Family Archive, Math Racers, Solfège Exercises, Label System, Portuguese Expenses, and Fuel & Weather Bot. Each card covers the problem, implementation, and intended audience based on local source, with a repository link. Keep employer projects distinct from personal portfolio work and omit private details.

## Site, PDF, and build

- Retain the Python static build and Markdown source files. Use the approved light, single-column site design with a clear section hierarchy, section navigation, and responsive project cards.
- Render the same profile, employment history, skills, and certifications in a plain, selectable-text PDF. Link to the portfolio from the PDF instead of reproducing all six cards.
- Keep the AWS deployment workflow and infrastructure out of scope. Do not deploy.

## Acceptance

- Site and PDF agree on titles, dates, certifications, and the wording and scope of the conversion metrics.
- The site has six complete project cards without placeholders, working section links, and a working PDF download.
- Verify the static build, mobile readability, and PDF text extraction and reading order.
