# kvarti

[![check](https://github.com/karsawave/kvarti/actions/workflows/check.yml/badge.svg)](https://github.com/karsawave/kvarti/actions/workflows/check.yml)
[![release](https://img.shields.io/github/v/release/karsawave/kvarti)](https://github.com/karsawave/kvarti/releases)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**English** · [Bahasa Indonesia](README.id.md)

kvarti (Karsa Wave Article) plans, writes, and checks articles for any blog or website, in any language. It looks for the thing your article can say that others do not, writes it like a professional copywriter, and prepares every field your CMS needs: title, excerpt, tags, slug, meta title and description, Open Graph, FAQ, and JSON-LD.

It never invents experiences, numbers, or quotes. What is missing becomes a visible placeholder, and the article is not `ready` until you fill it. It does not promise rankings, AdSense approval, or AI citations.

## Install

Claude Code, with the `kvarti-writer` subagent:

```
/plugin marketplace add karsawave/kvarti
/plugin install kvarti@kvarti
```

From a clone, or for another agent, copy `skills/kvarti` into the folder your agent reads (`~/.claude/skills/`, `~/.agents/skills/`). For Claude Code, also copy `agents/kvarti-writer.md` to `~/.claude/agents/`.

For Claude.ai, download `kvarti.skill` from [Releases](https://github.com/karsawave/kvarti/releases) and upload it in Settings, Skills.

Web search is needed for the market check and fact checks. The checker needs Python 3.8 or newer, with no packages.

## Usage

```
/kvarti how to choose hosting for a small shop    from idea to finished article
/kvarti meta post.md                              only the metadata of an existing article
/kvarti refresh post.md                           check and update an old article
/kvarti check articles/my-post                    check before publishing
/kvarti setup                                     save the voice and rules of your site
```

Plain requests work too. By default kvarti stops once, to show you a brief with the angle and outline. Say "write it straight away" to skip that.

The result is `article.md` and `meta.json` in `articles/<slug>/`. See the [example](skills/kvarti/examples/meta-keywords/article.md) (in Indonesian).

## Make it yours

`.kvarti.json` in your working folder is optional. It holds your site, voice, words to avoid, limits, house rules, stops, and CMS tabs. Start from the [light](skills/kvarti/assets/profile.example.json) or the [strict](skills/kvarti/assets/profile.strict.example.json) example. A limit you set there blocks `ready`; the built-in limits only warn.

| Setting | Effect |
|---|---|
| `voice.avoid` | Words or characters that may not appear |
| `voice.exact_case` | Words that always keep these capitals |
| `limits` | `[minimum, maximum]` per field, `null` for no limit |
| `rules` | House rules in your own words, followed by the writer |
| `checkpoints` | `[]` never stops, `["market", "outline"]` stops twice |
| `output.cms_fields` | Your CMS tabs and labels, for copying field by field |

The checker also runs on its own:

```
python -I skills/kvarti/scripts/check_article.py <article folder> [--profile FILE]
```

## Related skills

kvarti works on its own. These skills from the same family are optional, and each has its own repo:

| Skill | Use it for |
|---|---|
| [kwav](https://github.com/karsawave/kwav) | Audit a whole project or one area, including the SEO of a site's code |
| [kvidi](https://github.com/karsawave/kvidi) | Videos, app demos, and tutorials |
| [GuShot](https://github.com/karsawave/gushot) | Screenshots for user guides and tutorials |
| [kvgate](https://github.com/karsawave/kvgate) | Verdict on a change before a merge or deploy |
| [kvemo](https://github.com/karsawave/kvemo) | History of audit findings |
| [kvmap](https://github.com/karsawave/kvmap) | What a change to a function or file can touch |

## Contributing

Read [AGENTS.md](AGENTS.md) for the working rules and test commands. Bugs and ideas go in [issues](https://github.com/karsawave/kvarti/issues/new/choose). Changes per version: [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE)
