---
name: prospect-list-builder
description: "Researches the web and builds a sourced, scored Prospect List (target-account database) plus an entry-channel map from one free-text brief describing what the user sells and to whom. Use whenever the user asks for prospect lists, target lists, lead lists, lead research, buyer mapping, account research, or who to approach, even if they never say 'prospect list'. Also use for Arabic requests such as قاعدة بيانات أهداف, قوائم عملاء محتملين, بحث عن عملاء مستهدفين, تحديد الجمهور المستهدف وقنوات الوصول. Not for sending outreach, scraping private personal data, buying lead databases, or writing ad copy."
---

# Prospect List Builder

One prompt in, one workbook out. The user describes the offer and the market once. Research it yourself; do not run an interview.

Tooling scope:

- Web search and fetch for research.
- Scout CLI (`tools/scout/run_scout.py`) for multi-platform profile extraction and public business email enrichment.
- `crawl4ai` (`requirements.txt`) for website content and evidence verification.
- Python (`openpyxl` / `csv`) to write workbooks to `data/prospects/`.

## 1. Read the brief

Extract from the prompt: what is sold, who buys it, geographies in priority order, language(s), list size (default 40), constraints (budget, season, deadline), and exclusions.

Fill every gap with a sensible default and record it in the README sheet as an assumption. Ask a question only when the offer itself is unclear, and ask one question at most.

## 2. Map the buying system before naming accounts

In many B2B niches the end user is not the buyer. Work out who decides, who influences, who gatekeeps, and who resells or installs (contractors, consultants, foundations, associations, procurement platforms). Prospect the roles with the most leverage first, because one intermediary can bring repeat orders.

For each geography, find the entry routes: supplier pre-qualification lists, tender portals, association directories, certifications. Note eligibility barriers for foreign suppliers (registration, licensing, local-content rules). Present barriers as "verify locally", never as settled legal fact.

## 3. Research & Discovery

- Use web search in standard mode. Run separate searches per segment and country. For Arab markets search in Arabic and English. Start broad, then narrow with names and places.
- For repeated discovery or lists above 40 rows, use the staging workflow in [prospect-pipeline](../prospect-pipeline/SKILL.md). Save raw search output before normalization; never treat a search snippet as final verification.
- For Oman and Libya, include local variants such as جمعية، مؤسسة، وقف، مبرة، مسجد، عمارة المساجد، رعاية المساجد, plus English equivalents.
- Use Playwright (`tools/discover_prospects.py`) for public result pages and Scout for public social profiles. LinkedIn may require an existing authorized session; do not bypass login or CAPTCHA and record blocked sources.
- Verify websites with Python `crawl4ai` (`AsyncWebCrawler`) or `crwl <URL> -o markdown` to inspect offerings and claims.
- For verified accounts with known official social profiles (LinkedIn, YouTube, Instagram, GitHub), enrich public organization channels using:

  ```bash
  python tools/scout/run_scout.py --platform linkedin --target <username_or_url> --no-enrich
  ```

- Prefer sources in this order: government and association directories, the organization's own website, reputable press.
- Every prospect needs at least one evidence URL showing it exists and is relevant. Facts you did not see on a page stay blank.
- Store source type, first-seen time, last-seen time, and verification state.
- Separate `candidate` (discovered), `review` (website reachable), and `verified` (identity plus public contact confirmed). Do not inflate verified counts with candidates.
- Date-sensitive facts (events, tenders, seasons, deadlines) get a verified-on date. When sources conflict, record both values.

## 4. Record schema (Prospects sheet)

ID, Tier, Fit score, Organization, Segment, Role in buying system (Decider / Influencer / Gatekeeper / Channel partner), Country, City, Why it fits (one evidence-based line), Evidence URL, Best first channel, Public business contact (official form, listed business phone or WhatsApp Business, company LinkedIn page), Named contact and title (only if publicly listed in a professional capacity), Outreach hook (one line built from a verified fact), Timing note, Status (default New), Verified on, Confidence (High / Medium / Low).

Privacy rules, which protect both the user and the people listed:

- List organizations, not private individuals. Private donors, homeowners and similar people are never rows.
- Never guess or construct email addresses. Never use data behind a login.
- Keep to business contact details that the organization published itself.
- Remind the user that outreach must follow local data-protection and anti-spam rules (for example Saudi PDPL) and offer an opt-out. This is not legal advice.

## 5. Score

Give 1 point for each: relevance (buys what is sold), authority or budget, reachable through a public channel, proximity (same market or similar prior work), timing (active project or seasonal window). Tier A is 4 to 5, B is 3, C is 2 or lower. Keep Tier C rows only when the list would otherwise be too short.

## 6. Output

Create one Excel workbook (`.xlsx`) and an accompanying CSV:

- README: brief, assumptions, method, date, known gaps
- Prospects: the schema above, sorted by tier then fit score
- Entry Routes: route, country, what it requires, barrier, source
- Channels: where each segment gathers (platforms, directories, associations, events) and how to reach it
- Calendar: events and seasonal windows with lead-time notes
- Search Log: queries run and what each yielded

Save to:

- `data/prospects/prospect-list-<slug>-<YYYY-MM-DD>.xlsx`
- `data/prospects/prospect-list-<slug>-<YYYY-MM-DD>.csv`

The chat reply stays short: counts per tier and country, the top five prospects, the main entry-route findings, caveats, and one suggested next step. Reply in the language the user wrote in, and cite claims that rest on search results.

Be honest about volume. Report verified rows against the requested size, never pad the list, and name uncovered segments or countries with ways the user can fill them.

## Validation checklist

- [ ] Every row has an evidence URL and a verified-on date
- [ ] No invented emails, phones or names; unseen facts are blank
- [ ] No private individuals in the list
- [ ] Duplicates removed (organization plus city)
- [ ] Assumptions and gaps listed in README
- [ ] Verified count reported honestly against the requested size
- [ ] Foreign-supplier barriers flagged for local verification
- [ ] Raw discovery artifacts and a run ID are retained for repeated jobs
- [ ] LinkedIn/social enrichment is attached to an organization, not a private person
- [ ] Workbook and CSV saved to data/prospects/
