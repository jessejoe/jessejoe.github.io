# Resume generator

The source for [jessejoe.com](https://jessejoe.com): one set of YAML content builds the
website, a 2-page resume PDF, and a complete career-history PDF.

**Why:** after 20+ years, a complete record is far too long for employers, but cutting it
down means losing history. Each bullet has a tier instead. *Highlight* bullets appear
everywhere, *standard* bullets sit behind "show more" on the site, and *archive* bullets
keep the original wording and appear only in the career-history PDF. Targets
(`targets/*.yaml`) build tailored variants for specific job types.

**How it was built:** designed and directed by me, implemented with Claude Code. The
design choices are mine: the tier model, the content structure, and what to keep or cut.
I used AI for implementation and for working through WeasyPrint's PDF quirks.

**Stack:** Python, Jinja2, PyYAML, WeasyPrint, Pillow.

> **TODO:** move this generator into its own repository, separate from the
> `jessejoe.github.io` site. It would get a clean history and its own README, could be
> pinned on my GitHub profile, and links to it would land directly on the project.
> Then update the GitHub link in `content/projects.yaml`.

## Developer notes

This replaces the old Grunt/`grunt-bake` toolchain in `../src/` (untouched for now; see
"Swapping this in" below).

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

WeasyPrint (the PDF engine) needs a few system libraries. On Debian/Ubuntu:

```bash
sudo apt-get install libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf-2.0-0 libcairo2 libffi-dev
```

On macOS: `brew install pango gdk-pixbuf libffi cairo`.

Favicons (`favicon.ico`, the various PNG sizes, `site.webmanifest`) aren't checked-in
static files — `favicon.py` generates them from `personal_info.photo` on every build
(center-cropped to square, resized to each size), so changing the photo is enough;
there's nothing to regenerate by hand.

## Building

```bash
python build.py                      # site + BOTH PDFs -> dist/JesseJarzynkaResume.pdf (2-page summary) and ...CareerHistory.pdf (full)
python build.py --mode=summary       # build only the highlights-only PDF
python build.py --mode=full          # build only the full PDF
python build.py --target=acme-corp   # tailored variant -> dist/acme-corp/ (both PDFs, unless the target sets `mode`)
python build.py --target=all         # rebuild every file in targets/
python build.py --list-targets
python build.py --no-pdf             # skip WeasyPrint, just the HTML (faster iteration)
python build.py --page-size=A4       # override the PDF page size (default Letter)
```

`dist/index.html` always renders the *full* site with expand/collapse — `--mode` only
changes which PDF variant(s) get built (the website always ships everything, with
older roles and lower-priority sections previewed a few items at a time behind a
fading "show more" reveal). The page footer links to whichever PDFs were built.

Open `dist/index.html` directly in a browser to preview, or `python -m http.server`
from inside `dist/`.

## Editing your content

Everything lives in `content/*.yaml`. A few things worth knowing:

- **`sections.yaml`** controls section order/column, and whether a section is
  included at all in `--mode=summary` (`summary: true`) or only ever shown on the
  full website behind a click-to-expand toggle (`summary: false`).
- **`experiences.yaml`** bullets and entries can carry a `tier`: `highlight` (always
  shown) or `standard` (tucked behind a "show more" toggle on the web, dropped
  entirely from `--mode=summary` PDFs). Give a bullet as a plain string to default it
  to `standard`, or `{text: "...", tier: highlight}` to promote it.
- A bullet can also be `tier: archive`: the original, uncondensed wording, kept as a
  permanent record. Archive bullets never appear on the website or in the summary
  PDF. In the full PDF ("Complete career history"), an entry with any archive bullets
  shows *only* those, in place of its curated highlight/standard bullets -- so when
  you condense a role, move every original bullet to `archive` (including any you
  kept unchanged) and write the curated versions alongside.
- **`experiences.yaml`** entries can carry `acquired_by: <Company>`, shown as a small "(acquired by ...)" note after the company name.
- **`skills.yaml`** items can carry `summary: false` to stay on the website and full
  PDF but drop out of the summary PDF. The summary PDF also leaves out GitHub/Stack
  Overflow links, the photo, and earlier roles' descriptions.
- **`tags`** on experiences/projects/certificates are used by the tailoring tool
  (see below) — add whatever tags are useful to you, there's no fixed vocabulary.
- **`theme.yaml`** has the handful of colors actually used site-wide.

## Tailoring a resume for a specific role

Copy `targets/_example.yaml` to `targets/<name>.yaml` and edit it — it can override
the profession/summary text, filter experiences/projects by tag or id, reorder
entries, replace a role's description and highlight bullets, reorder skill groups,
or exclude a section entirely. Then:

```bash
python build.py --target=<name>
```

produces `dist/<name>/index.html` + `dist/<name>/resume.pdf`, without touching the
base site.

## Swapping this in as the live site

When you're happy with the output: copy `dist/` into `../docs/` (GitHub Pages serves
from there), leaving out any `dist/<target>/` folders unless you want the tailored
versions public, and keeping `docs/CNAME` and `docs/other/` as they are, then delete
`../src/`, `../Gruntfile.js`, `../package.json`, `../package-lock.json`, and
`../node_modules/`. Nothing here does that automatically — do it yourself, in one
commit, whenever you're ready.
