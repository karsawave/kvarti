"""Checks an article folder (article.md and meta.json) before it is published.

Usage: python -I check_article.py <article folder> [--profile FILE]
Exit code: 0 = ready, 1 = needs input, 2 = the check could not run.
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

PROFILE_NAME = ".kvarti.json"
REQUIRED_FIELDS = ("title", "slug", "language", "meta_title", "meta_description")
# [minimum, maximum]. Practical defaults, so a miss is a warning. A limit set in
# the profile is a house rule, so a miss is an error.
DEFAULT_LIMITS = {
    "title": [None, 70],
    "excerpt": [None, 200],
    "categories": [None, 2],
    "tags": [None, 6],
    "meta_title": [30, 60],
    "meta_description": [70, 160],
    "meta_keywords": [None, None],
    "og_title": [None, 70],
    "og_description": [None, 200],
    "slug_words": [None, 6],
    "image_alt": [None, 125],
    "words": [None, None],
    "paragraph_sentences": [None, 6],
    "internal_links": [None, None],
    "key_facts": [None, None],
    "faqs": [None, None],
}
STOCK_PHRASES = (
    "in today's fast-paced", "in today's digital", "it's worth noting", "delve into",
    "game changer", "unlock the power", "di era digital", "di zaman sekarang",
    "tidak dapat dipungkiri", "penting untuk dicatat", "mari kita simak",
    "semoga bermanfaat", "demikian artikel",
)
UNCHECKED_FACT_PENALTY = 10
PLACEHOLDER_PENALTY = 20

PLACEHOLDER = re.compile(r"\[(?:FILL|ISI)\b[^\]]*\]")
FENCED_CODE = re.compile(r"^ {0,3}(`{3,}|~{3,})[^\n]*\n.*?(?:^ {0,3}\1[`~]*[ \t]*$|\Z)", re.M | re.S)
INLINE_CODE = re.compile(r"`[^`\n]+`")
HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$", re.M)
IMAGE = re.compile(r"!\[([^\]]*)\]\([^)]*\)")
LINK = re.compile(r"(?<!!)\[([^\]]+)\]\(\s*<?([^)\s>]+)[^)]*\)")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
SENTENCE_END = re.compile(r"[.!?]+(?=\s|$)")
NOT_PROSE = re.compile(r"\s*(?:#|>|\||[-*+]\s|\d+[.)]\s|!\[|<)")


class CheckError(Exception):
    """The input cannot be checked at all."""


def read_text(path):
    try:
        return path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        raise CheckError(f"{path} does not exist.")
    except (OSError, UnicodeDecodeError) as error:
        raise CheckError(f"Cannot read {path} as UTF-8 text: {error}")


def read_json_object(path):
    try:
        data = json.loads(read_text(path))
    except json.JSONDecodeError as error:
        raise CheckError(f"{path} is not valid JSON: {error}")
    if not isinstance(data, dict):
        raise CheckError(f"{path} must contain a JSON object.")
    return data


def find_profile(folder):
    for parent in (folder, *folder.parents):
        candidate = parent / PROFILE_NAME
        if candidate.is_file():
            return candidate
    return None


def profile_section(profile, name):
    section = profile.get(name, {})
    if not isinstance(section, dict):
        raise CheckError(f'"{name}" in the profile must be an object.')
    return section


def read_house_limits(profile):
    limits = profile_section(profile, "limits")
    for name, limit in limits.items():
        if name not in DEFAULT_LIMITS:
            raise CheckError(f'Unknown limit "{name}" in the profile. Known: {", ".join(DEFAULT_LIMITS)}.')
        is_pair = isinstance(limit, list) and len(limit) == 2
        if not is_pair or not all(value is None or type(value) is int for value in limit):
            raise CheckError(f'Limit "{name}" must be [minimum, maximum], with null for no limit.')
    return limits


def text_list(value, name):
    if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
        raise CheckError(f'"{name}" must be a list of texts.')
    return value


def remove_code(markdown):
    return INLINE_CODE.sub(" ", FENCED_CODE.sub("\n", markdown))


def plain_text(prose):
    """Text a reader sees, without image and link targets."""
    return LINK.sub(r"\1", IMAGE.sub(" ", prose))


def longest_paragraph(prose):
    counts = [0]
    for block in re.split(r"\n\s*\n", prose):
        if not NOT_PROSE.match(block):
            counts.append(len(SENTENCE_END.findall(block)))
    return max(counts)


def count_internal_links(prose, site_url):
    def is_internal(target):
        if target.startswith("/") and not target.startswith("//"):
            return True
        return bool(site_url) and (target == site_url or target.startswith(site_url + "/"))
    return sum(is_internal(target) for _, target in LINK.findall(prose))


def measure(meta, prose, site_url):
    """Returns the value of every limit. None means that the field is absent."""
    def size(value):
        return len(value) if value else None

    image = meta.get("featured_image")
    text = plain_text(prose)
    values = {name: size(meta.get(name)) for name in (
        "title", "excerpt", "categories", "tags", "meta_title", "meta_description",
        "meta_keywords", "og_title", "og_description", "key_facts", "faqs")}
    values["slug_words"] = size([part for part in meta.get("slug", "").split("-") if part])
    values["image_alt"] = size(image.get("alt")) if isinstance(image, dict) else None
    values["words"] = len(re.findall(r"\w+(?:[-'.,/]\w+)*", text))
    values["paragraph_sentences"] = longest_paragraph(text)
    values["internal_links"] = count_internal_links(prose, site_url)
    return values


def check_limits(values, limits, is_house_rule):
    problems = []
    for name, (minimum, maximum) in limits.items():
        value = values[name]
        if value is None:
            if is_house_rule and minimum:
                problems.append(f"{name} is missing; the profile asks for at least {minimum}.")
        elif minimum is not None and value < minimum:
            problems.append(f"{name} is {value}, minimum {minimum}.")
        elif maximum is not None and value > maximum:
            problems.append(f"{name} is {value}, maximum {maximum}.")
    return problems


def check_field_types(meta):
    texts = ("title", "slug", "language", "meta_title", "meta_description", "excerpt",
             "og_title", "og_description", "canonical", "author")
    lists = ("categories", "tags", "meta_keywords", "key_facts", "faqs", "facts")
    for name in texts:
        if not isinstance(meta.get(name, ""), str):
            raise CheckError(f'"{name}" in meta.json must be a text.')
    for name in lists:
        if not isinstance(meta.get(name, []), list):
            raise CheckError(f'"{name}" in meta.json must be a list.')
    for name in ("faqs", "facts"):
        if not all(isinstance(item, dict) for item in meta.get(name, [])):
            raise CheckError(f'Every item of "{name}" in meta.json must be an object.')


def check_headings(prose):
    errors, warnings = [], []
    previous_level = 1
    for marks, title in HEADING.findall(prose):
        level = len(marks)
        if level == 1:
            errors.append(f'H1 in the body: "{title}". The CMS prints the title as H1; start at H2.')
        elif level > previous_level + 1:
            warnings.append(f'Heading jumps from H{previous_level} to H{level}: "{title}".')
        previous_level = level
    return errors, warnings


def check_meta(meta, site):
    errors = [f"{name} is missing in meta.json." for name in REQUIRED_FIELDS if not meta.get(name, "").strip()]
    slug = meta.get("slug", "")
    if slug and not SLUG.fullmatch(slug):
        errors.append(f'slug "{slug}" may only have lowercase letters, numbers, and single hyphens.')
    canonical = meta.get("canonical", "")
    if canonical and slug and site.get("url") and site.get("article_path"):
        expected = site["url"].rstrip("/") + site["article_path"].replace("{slug}", slug)
        if canonical.rstrip("/") != expected.rstrip("/"):
            errors.append(f"canonical is {canonical}, but the profile and slug give {expected}.")
    return errors


def is_past_or_today(value):
    try:
        return date.fromisoformat(value) <= date.today()
    except (TypeError, ValueError):
        return False


def check_facts(facts):
    """Returns the errors and the number of time-sensitive facts that were not checked."""
    errors, unchecked = [], 0
    for fact in facts:
        claim = fact.get("claim") or "(no claim text)"
        if not fact.get("source"):
            errors.append(f'Fact without a source: "{claim}".')
        if fact.get("time_sensitive") and not is_past_or_today(fact.get("checked")):
            unchecked += 1
            errors.append(f'Time-sensitive fact without a valid check date: "{claim}".')
    return errors, unchecked


def normalize(text):
    return " ".join(re.sub(r"[*_`]", "", text).casefold().split())


def check_faqs(faqs, markdown):
    body = normalize(markdown)
    errors = []
    for faq in faqs:
        question = faq.get("question")
        if not isinstance(question, str) or not question.strip() or not faq.get("answer"):
            errors.append("A FAQ in meta.json has no question or no answer.")
        elif normalize(question) not in body:
            errors.append(f'FAQ question is not in article.md: "{question}".')
    return errors


def phrase_pattern(phrase):
    # A word boundary only makes sense next to a letter or digit, not next to a dash.
    start = r"(?<!\w)" if phrase[0].isalnum() else ""
    end = r"(?!\w)" if phrase[-1].isalnum() else ""
    return re.compile(start + re.escape(phrase) + end, re.IGNORECASE)


def count_phrases(text, phrases):
    counts = {phrase: len(phrase_pattern(phrase).findall(text)) for phrase in phrases}
    return {phrase: count for phrase, count in counts.items() if count}


def check_exact_case(text, words):
    problems = []
    for word in words:
        wrong = sum(found != word for found in phrase_pattern(word).findall(text))
        if wrong:
            problems.append(f'"{word}" is written with other capitals {wrong} time(s).')
    return problems


def published_text(meta, prose):
    names = ("title", "excerpt", "meta_title", "meta_description", "og_title", "og_description", "summary")
    parts = [str(meta.get(name) or "") for name in names]
    parts += [str(item) for item in meta.get("key_facts", [])]
    parts += [str(faq.get("answer") or "") for faq in meta.get("faqs", [])]
    return "\n".join([plain_text(prose), *parts])


def check_article(folder, profile):
    markdown = read_text(folder / "article.md")
    meta = read_json_object(folder / "meta.json")
    check_field_types(meta)
    site = profile_section(profile, "site")
    voice = profile_section(profile, "voice")
    house_limits = read_house_limits(profile)
    avoid = text_list(voice.get("avoid", []), "voice.avoid")
    exact_case = text_list(voice.get("exact_case", []), "voice.exact_case")

    prose = remove_code(markdown)
    text = published_text(meta, prose)
    values = measure(meta, prose, str(site.get("url") or "").rstrip("/"))
    default_limits = {name: limit for name, limit in DEFAULT_LIMITS.items() if name not in house_limits}

    errors = [] if prose.strip() else ["article.md has no text."]
    heading_errors, warnings = check_headings(prose)
    fact_errors, unchecked_facts = check_facts(meta.get("facts", []))
    errors += heading_errors + check_meta(meta, site) + fact_errors
    errors += check_faqs(meta.get("faqs", []), markdown)
    errors += check_limits(values, house_limits, is_house_rule=True)
    warnings += check_limits(values, default_limits, is_house_rule=False)

    if any(not alt.strip() for alt in IMAGE.findall(prose)):
        errors.append("An image in article.md has no alt text.")
    errors += [f'"{phrase}" is on the avoid list of the profile, found {count} time(s).'
               for phrase, count in count_phrases(text, avoid).items()]
    errors += check_exact_case(text, exact_case)
    warnings += [f'Stock phrase "{phrase}", found {count} time(s).'
                 for phrase, count in count_phrases(text, STOCK_PHRASES).items() if phrase not in avoid]

    placeholders = PLACEHOLDER.findall(markdown + "\n" + json.dumps(meta, ensure_ascii=False))
    errors += [f"Placeholder to fill: {placeholder}" for placeholder in placeholders]
    score = 100 - UNCHECKED_FACT_PENALTY * unchecked_facts - PLACEHOLDER_PENALTY * len(placeholders)
    return errors, warnings, values, max(score, 0)


def print_result(errors, warnings, values, score):
    print(f"Status: {'needs input' if errors else 'ready'}")
    print(f"Freshness score: {score}/100")
    print("Counts: " + ", ".join(f"{name} {value}" for name, value in values.items() if value is not None))
    for label, problems in (("Errors", errors), ("Warnings", warnings)):
        if problems:
            print(f"\n{label} ({len(problems)})")
            print("\n".join(f"- {problem}" for problem in problems))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Checks an article folder before it is published.")
    parser.add_argument("folder", type=Path, help="folder with article.md and meta.json")
    parser.add_argument("--profile", type=Path, help=f"site profile; default: the nearest {PROFILE_NAME}")
    options = parser.parse_args()
    try:
        folder = options.folder.resolve()
        profile_path = options.profile or find_profile(folder)
        profile = read_json_object(profile_path) if profile_path else {}
        errors, warnings, values, score = check_article(folder, profile)
    except CheckError as error:
        print(f"Cannot check: {error}", file=sys.stderr)
        return 2
    print(f"Profile: {profile_path or 'none, using defaults'}")
    print_result(errors, warnings, values, score)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
