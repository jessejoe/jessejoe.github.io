# Working on this resume

Notes for anyone (person or AI assistant) picking this project up later. How the
generator works is in [README.md](README.md); this file covers the editorial rules,
the checks to run, and what's still open. **This repo is public:** everything here,
and everything committed, is visible to strangers and potential employers.

## What it produces

One set of YAML in `content/` builds three things:

- the website (`dist/index.html`): curated highlight and standard bullets
- the **resume**, a 2-page PDF (`JesseJarzynkaResume.pdf`, `--mode=summary`): the
  version sent with applications
- the **complete career history** PDF (`JesseJarzynkaCareerHistory.pdf`,
  `--mode=full`): archive-tier bullets, the original wording kept as a record

Tailored versions of the 2-page resume live in `targets/` (`infra-security`,
`ai-infra`, `platform-sre`); see `targets/_example.yaml` for the options.

## Writing content

- **Tiers:** `highlight` bullets appear in the 2-page PDF and on the website,
  `standard` only on the website (behind "show more"), and `archive` only in the career
  history. Roles with a `summary_line` collapse into the one-line "Earlier:" sentence
  in the 2-page PDF.
- **Bold** (`**...**`) only key results: dollar figures, before/after times, counts.
  Four or five on the resume at most, or it stops working.
- **Every bullet must stand on its own.** Readers skim and applicant tracking systems
  parse bullets one at a time, so no "it", "this", or "behind it" pointing at another
  bullet. (The bootc archive bullets are a deliberate sequence and the exception.)
- **Lead with a strong verb and the result.** Say "Led" where the record supports it.
  Leave out status words like "planned" or "in testing"; status gets explained in
  interviews.
- **Don't repeat a phrase** between the summary and the role description right under
  it, or between a role's description and its first bullet.
- **Use the title held for most of the tenure** (Disney: Lead Software Engineer).

## Never publish

- **An employer's security setup in detail:** specific configurations, credentials or
  recovery mechanisms, or the exact tools in a security chain. Describe hardening at
  the level of "TPM-bound encryption tied to Secure Boot, signed images"; that shows the
  skill without a blueprint.
- **Internal names:** coworkers, internal tools, links, repos, ticket IDs, vendors,
  site or data center codes.
- **Figures that aren't defensible:** use rounded, conservative floors ("500+",
  "$3M+") that would hold up in an interview or background check, never exact
  internal numbers.
- **Job-specific application material:** targets tailored to a particular company or
  posting, and anything naming where the resume was sent. `.gitignore` ignores every
  target except the generic role targets it lists, so a new target stays local unless
  it is deliberately added there. Never copy `dist/<target>/` into `../docs/`.
  Records of each application (submitted resume, job listing, notes) go in
  `applications/<company>/`, which is also ignored, and `applications/README.md`
  tracks every role and its status. `dist/` is rebuilt, so copy the
  submitted PDF into that folder when applying.
- **Performance reviews or anything taken from them verbatim.** Keep source material
  outside the repo or in an ignored folder, and never commit it.

Git history is public too. Scrub a mistake from history before pushing, not after.

## Checks after every change

```bash
python build.py --target=all   # base site, both PDFs, and every target
```

- The resume and each target PDF are **exactly 2 pages** (`pdfinfo <file> | grep Pages`).
- **No widows:** no line holding only a word or two, in bullets, the summary, or
  skills (resume and targets; the career history keeps its original wording). Reword
  to fix; don't shrink the type.
- **Targets copy bullet text.** After editing a base bullet, update or re-check the
  matching bullet in each `targets/*.yaml`.
- Building a single target (`--target=<name>`) clears the other targets' output, so
  build with `--target=all` before comparing.
- Look at the rendered pages, not only the extracted text: wrapping depends on the
  bundled font.

## Publishing

The live site is `../docs/`, a copy of the base build. After content changes, run
`python build.py` (no `--target`), copy `dist/.` into `../docs/`, and check the diff
contains no `dist/<target>/` folders. Copying never deletes files that were dropped
from the build, so remove those from `../docs/` by hand. See README "Publishing".

## Design decisions

- **Legibility first:** the PDFs bundle Source Sans 3 (`static/fonts/`) at a 16.8px
  root size, so they look the same on any machine. Don't shrink text to fit; cut words.
- **One column**, no photo in the PDFs, no skill bars or graphics; they break applicant
  tracking systems and add nothing.
- **Website** content width stays capped at 960px.
- **Skills order:** core infrastructure and security groups first, AI third.

## Open items

- **New photo:** replaces `static/img/photo.png`; rebuild and publish so
  `../docs/img/photo.png` (the link-preview image) updates too.
- Measurable results for the Carbon Black and Hudl bullets, if any turn up.
- Move the generator into its own repo (TODO in README).
