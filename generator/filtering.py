"""Tier filtering (feature B: summary vs. full) and target filtering (feature C: tailoring)."""

import copy

# Sections whose items carry an entry-level `tier` (highlight/standard) that
# summary mode filters on. Everything else is small enough to always show in
# full once its section is included at all.
TIERED_SECTIONS = {"experiences"}


def apply_tier_mode(content, sections_meta, mode):
    """Returns a deep copy of `content` filtered for the given --mode.

    mode == "full": nothing is dropped, but an entry that has any archive-tier
    bullets shows only those -- they're its complete original record, and the
    curated highlight/standard bullets are condensed rewrites of them, so
    showing both would repeat the same work twice.
    mode == "summary": sections marked summary:false in sections.yaml are
    dropped entirely. Within a TIERED_SECTIONS section, every entry is kept
    (so the full career timeline still reads top to bottom) but a standard-
    tier entry's bullets are dropped -- it condenses to a one-line role/
    company/date mention -- while a highlight-tier entry keeps only its
    highlight-tier bullets. Archive-tier bullets never appear in summary.
    """
    content = copy.deepcopy(content)
    if mode == "full":
        for key in TIERED_SECTIONS & content.keys():
            for e in content[key]:
                archive = [b for b in e["description_bullets"] if b["tier"] == "archive"]
                if archive:
                    e["description_bullets"] = archive
        return content

    summary_sections = {s["section"] for s in sections_meta if s.get("summary")}
    summary_sections.add("personal_info")  # always keep the header, it isn't a listed section
    for key in list(content.keys()):
        if key not in summary_sections:
            del content[key]

    for key in TIERED_SECTIONS & content.keys():
        for e in content[key]:
            if e.get("tier") == "highlight":
                e["description_bullets"] = [b for b in e["description_bullets"] if b["tier"] == "highlight"]
            else:
                # earlier roles condense to just the role/company/date line
                e["description_bullets"] = []
                e.pop("description", None)

    # The summary PDF keeps only the first (personal) GitHub profile; the work
    # accounts and Stack Overflow stay on the website and full PDF.
    info = content["personal_info"]
    info.pop("stackoverflow", None)
    if info.get("github"):
        info["github"] = info["github"][:1]

    # The oldest roles (those with a `summary_line`) collapse into one
    # undated "Earlier:" sentence after the dated roles, rendered by experience.html.
    if "experiences" in content:
        earlier = [e for e in content["experiences"] if e.get("summary_line")]
        content["experiences"] = [e for e in content["experiences"] if not e.get("summary_line")]
        content["earlier_roles"] = [e["summary_line"] for e in earlier]

    # Graduation years add nothing for an experienced hire, so the 2-page resume omits them.
    for e in content.get("education", []):
        e.pop("date", None)

    # A skill marked `summary: false` is kept everywhere except the summary PDF,
    # which also drops proficiency levels to keep each group to a line or two.
    if "skills" in content:
        for group in content["skills"]:
            group["skills"] = [s for s in group["skills"] if s.get("summary", True)]
            for s in group["skills"]:
                s.pop("level", None)
        content["skills"] = [g for g in content["skills"] if g["skills"]]

    return content


def apply_target(content, target):
    """Returns a deep copy of `content` filtered/reordered per a targets/*.yaml config."""
    content = copy.deepcopy(content)

    overrides = target.get("personal_info_overrides") or {}
    if overrides and "personal_info" in content:
        content["personal_info"].update(overrides)

    for section, rules in (target.get("sections") or {}).items():
        if section not in content:
            continue
        if rules.get("exclude_all"):
            content[section] = []
            continue

        items = content[section]

        include_tags = rules.get("include_tags")
        if include_tags:
            items = [i for i in items if set(i.get("tags", [])) & set(include_tags)]

        exclude_ids = set(rules.get("exclude_ids") or [])
        if exclude_ids:
            items = [i for i in items if i.get("id") not in exclude_ids]

        if section == "experiences":
            # `descriptions` / `highlights` re-pitch a role for this target, keyed by
            # entry id. Replacement highlights take the place of the entry's
            # highlight-tier bullets (standard and archive bullets are kept), so the
            # 2-page PDF shows exactly the listed bullets, in the listed order.
            for i in items:
                if i.get("id") in (rules.get("descriptions") or {}):
                    i["description"] = rules["descriptions"][i["id"]]
                new_highlights = (rules.get("highlights") or {}).get(i.get("id"))
                if new_highlights:
                    rest = [b for b in i["description_bullets"] if b.get("tier") != "highlight"]
                    i["description_bullets"] = [{"text": t, "tier": "highlight"} for t in new_highlights] + rest

        order = rules.get("order")
        if order:
            by_id = {i["id"]: i for i in items}
            ordered = [by_id.pop(oid) for oid in order if oid in by_id]
            items = ordered + list(by_id.values())

        content[section] = items

    # `skills_order` lists skill categories to put first; the rest follow in their usual order.
    skills_order = target.get("skills_order")
    if skills_order and "skills" in content:
        rank = {name: n for n, name in enumerate(skills_order)}
        content["skills"] = sorted(content["skills"], key=lambda g: rank.get(g["category"], len(rank)))

    # `skills_overrides` replaces a category's skills for this target only, keyed by
    # category name, so a target can surface a skill without changing the base resume.
    for group in content.get("skills", []):
        names = (target.get("skills_overrides") or {}).get(group["category"])
        if names:
            group["skills"] = [{"name": n} for n in names]

    return content
