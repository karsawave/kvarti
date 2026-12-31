# Output

One folder per article, in `output.folder` of the profile, default `articles/<slug>/`:

- `article.md`: the body only, ready to paste. No front matter. Headings start at H2, because the CMS prints the title as H1.
- `meta.json`: every other field.

```json
{
  "title": "",
  "slug": "",
  "language": "id",
  "author": "",
  "status": "draft",
  "excerpt": "",
  "categories": [],
  "tags": [],
  "canonical": "",
  "noindex": false,
  "meta_title": "",
  "meta_description": "",
  "og_title": "",
  "og_description": "",
  "twitter_card": "summary_large_image",
  "featured_image": { "url": "", "width": 1200, "height": 630, "alt": "", "idea": "" },
  "type": "explainer",
  "main_keyword": "",
  "search_intent": "",
  "summary": "",
  "key_facts": [],
  "faqs": [{ "question": "", "answer": "" }],
  "entities": [],
  "facts": [{ "claim": "", "source": "https://", "time_sensitive": true, "checked": "2026-12-31" }],
  "json_ld": {}
}
```

- Required: `title`, `slug`, `language`, `meta_title`, `meta_description`. Leave out what the site does not use.
- `facts` is the editor's list of claims that need proof. `source` is a URL, or a note such as "author's own test, 2026-12-20". `checked` is the day you opened the source, or `null` if you could not.
- `summary` answers the main question in two or three sentences. `key_facts` are single facts that stay true when quoted alone.
- Each FAQ question must also be in `article.md`.
- An unknown value is a placeholder, or left out. The author is never guessed.
- The site needs front matter (Astro, Hugo, Jekyll)? Ask for one existing post or read it, and add a copy in that format. Keep `article.md` clean.

## Status and score

`ready` means the checker found no errors: no placeholder left, and every fact has a source and every time-sensitive fact a check date. Otherwise the status is `needs input`.

The freshness score is 100, minus 10 per time-sensitive fact that was not checked and minus 20 per placeholder. It is an internal editing aid. No search engine uses it.

## CMS fields

If the profile has `output.cms_fields`, show the result grouped by those tabs with those labels, for easy copying. Each entry maps a label to a key in `meta.json`, to `article.md`, or to a fixed text that starts with `=`. Without it, group as: Content, Search, Social, Structure, Settings.
