# SEO and GEO metadata

GEO (generative engine optimization) means being easy to find, understand, and quote for AI answers. For Google the basis is the same as for search. Its [AI optimization guide](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide) says that no special schema.org markup is needed, that Google Search ignores `llms.txt`, and that content does not have to be cut into small pieces. Other AI services publish less about how they choose sources, so do not present tricks as fact.

What helps people and machines alike:

- A direct answer near the top and under each heading, complete enough to be quoted alone
- Exact names, versions, units, dates, and places instead of "the tool" or "recently"
- Original facts with the method behind them
- A named author, a visible date, and linked primary sources

## Fields

Lengths are practical defaults, because results get cut to fit the screen. Google states [no limit for titles](https://developers.google.com/search/docs/appearance/title-link) or [descriptions](https://developers.google.com/search/docs/appearance/snippet) and may show other text. Put the important words first.

| Field | Default | Craft |
|---|---|---|
| `title` | up to 70 characters | The promise in plain words. Specific beats clever |
| `meta_title` | 30 to 60 | Main keyword early, different from other pages on the site |
| `meta_description` | 70 to 160 | What the reader gets and why here. One or two real sentences |
| `slug` | up to 6 words | Lowercase, hyphens, no year unless the year is the subject |
| `excerpt` | up to 200 | Makes someone on the blog index want to open it |
| `og_title`, `og_description` | up to 70 and 200 | For a person scrolling a feed. May be warmer than the search title |
| `categories`, `tags` | up to 2 and 6 | Reuse the ones the site has |
| `featured_image` | 1200 x 630 | Google Discover asks for [at least 1200 px wide](https://developers.google.com/search/docs/appearance/google-discover) and more than 300,000 pixels, and names 16:9 |
| `featured_image.alt` | up to 125 | What the image shows, for someone who cannot see it. No keyword list |
| `meta_keywords` | leave out | [Google Search does not use it](https://developers.google.com/search/docs/fundamentals/seo-starter-guide). Fill it only if the profile's CMS asks |

Use the main keyword where it reads naturally: title, opening, a heading, the slug. There is no density to reach. If a sentence sounds odd because of a keyword, change the sentence.

Change the update date only when the content really changed.

## JSON-LD

Add `Article`, `BlogPosting`, or `NewsArticle` when the CMS does not produce it. Google has [no required properties](https://developers.google.com/search/docs/appearance/structured-data/article) for it and recommends the author, dates, headline, and image. Include only what is true and visible on the page:

```json
{
  "@context": "https://schema.org",
  "@type": "BlogPosting",
  "headline": "<title>",
  "description": "<meta description>",
  "inLanguage": "<language>",
  "author": { "@type": "Person", "name": "<author>", "url": "<author page>" },
  "image": ["<absolute image URL>"],
  "datePublished": "<ISO 8601, set when published>",
  "dateModified": "<ISO 8601, set when changed>",
  "mainEntityOfPage": "<canonical URL>"
}
```

Leave out unknown properties. Do not add a rating or review that does not exist.

A FAQ helps readers, but do not sell it as a way to a bigger search result: Google [stopped showing FAQ rich results](https://developers.google.com/search/updates) in May 2026.

## Outside the article

Mention these once if they matter, because text alone cannot solve them: the page must be indexable, and `max-image-preview:large` allows large images in Discover. For the site's code, suggest an SEO audit with whatever audit skill is installed.

Search rules change. If a rule decides something important, open the source again.
