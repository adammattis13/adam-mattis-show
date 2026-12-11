"""Render the podcast homepage and copy the allowlisted static assets."""
from datetime import date
from html import escape
import json
import os
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "dist"
BASE = "https://www.theadammattisshow.com/"
SHORT_SERIES = "Car Talk"
EXTERNAL = 'target="_blank" rel="noopener noreferrer"'
STRUCTURED_DATA = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)


def date_label(episode):
    day = date.fromisoformat(episode["date"])
    return f"{day:%B} {day.day}, {day.year}"


def platform_links(episode, featured=False):
    spotify = escape(episode["spotify"])
    apple = escape(episode["apple"])
    if featured:
        return f'''<div class="actions">
            <a class="button dark" href="{spotify}" {EXTERNAL}><span class="play-icon" aria-hidden="true">▶</span> Listen on Spotify</a>
            <a class="text-link" href="{apple}" {EXTERNAL}>Apple Podcasts</a>
        </div>'''
    return f'''<div class="episode-choices" aria-label="Listen to {escape(episode["title"])}">
        <a href="{spotify}" {EXTERNAL}>Spotify</a>
        <a href="{apple}" {EXTERNAL}>Apple Podcasts</a>
    </div>'''


def featured_card(episode, label, art, card_class=""):
    anchor = escape(episode["id"])
    return f'''<article class="featured-grid{card_class}" id="{anchor}" aria-labelledby="{anchor}-title">
        {art}
        <div class="featured-copy">
            <p class="episode-meta"><span class="pill">{label}</span><span>{episode["minutes"]} min</span><span>{date_label(episode)}</span></p>
            <h2 id="{anchor}-title">{escape(episode["title"])}</h2>
            <p>{escape(episode["summary"])}</p>
            {platform_links(episode, featured=True)}
        </div>
    </article>'''


def conversation_card(episode, label):
    art = f'<img class="interview-cover" src="{escape(episode["cover"])}" loading="lazy" alt="{escape(episode["title"])} episode cover">'
    return featured_card(episode, label, art, " interview")


def short_card(episode):
    title = escape(episode["title"])
    apple = escape(episode["apple"])
    return f'''<article class="episode-row" id="{escape(episode["id"])}">
        <span class="episode-number" aria-hidden="true">{escape(episode["number"])}</span>
        <div class="episode-detail">
            <p class="episode-meta">{escape(SHORT_SERIES)} <span>{episode["minutes"]} min · {date_label(episode)}</span></p>
            <h3><a href="{apple}" {EXTERNAL}>{title}</a></h3>
            <p>{escape(episode["summary"])}</p>
            {platform_links(episode)}
        </div>
        <a class="episode-play" href="{apple}" {EXTERNAL} aria-label="Listen to {title} on Apple Podcasts"><span aria-hidden="true">▶</span></a>
    </article>'''


def episode_schema(episode, prefix=""):
    url = BASE + "#" + episode["id"]
    return {
        "@type": "PodcastEpisode",
        "@id": url,
        "url": url,
        "name": f'{prefix}{episode["number"]}: {episode["title"]}',
        "description": episode["summary"],
        "datePublished": episode["date"],
        "timeRequired": f'PT{episode["minutes"]}M',
        "inLanguage": "en",
        "partOfSeries": {"@id": BASE + "#podcast"},
        "author": {"@id": BASE + "#adam-mattis"},
        "sameAs": [episode["spotify"], episode["apple"]],
    }


def signup_section():
    endpoint = os.environ.get("PODCAST_SIGNUP_ENDPOINT", "").strip()
    if not endpoint:
        return "", "'none'"
    url = urlsplit(endpoint)
    if url.scheme != "https" or not url.hostname or url.username or url.password or url.fragment:
        raise SystemExit("PODCAST_SIGNUP_ENDPOINT must be an HTTPS form URL")
    origin = f"https://{url.netloc}"
    return f'''<section class="signup" id="signup" aria-labelledby="signup-title">
        <div class="shell">
            <h2 id="signup-title">Get the next conversation in your inbox.</h2>
            <form method="post" action="{escape(endpoint)}">
                <label for="signup-email">Email address</label>
                <div class="signup-fields">
                    <input type="email" id="signup-email" name="email" autocomplete="email" required>
                    <button class="button" type="submit">Sign up</button>
                </div>
            </form>
        </div>
    </section>''', origin


def render_homepage():
    data = json.loads((ROOT / "episodes.json").read_text())
    conversations = sorted(data["conversations"], key=lambda episode: episode["date"], reverse=True)
    featured_short = data["featured_short"]
    shorts = data["shorts"]
    signup, form_source = signup_section()
    html = (ROOT / "index.html").read_text()
    # Use the same brand metadata and font request on both pages.
    privacy = (ROOT / "privacy.html").read_text()
    for marker in ('<meta name="theme-color"', '<link href="https://fonts.googleapis.com/css2'):
        source = next(line for line in privacy.splitlines() if marker in line)
        original = next(line for line in html.splitlines() if marker in line)
        html = html.replace(original, source, 1)
    hero = (ROOT / "templates/hero.html").read_text()
    start = html.index('        <section class="hero"')
    end = html.index('        <section class="signature-question"', start)
    html = html[:start] + hero + html[end:]
    html = html.replace("{short_series}", escape(SHORT_SERIES))
    html = html.replace("{latest_conversation}", escape(conversations[0]["id"]))
    html = html.replace("{conversation_cards}", "\n".join(
        conversation_card(episode, "Latest interview" if index == 0 else "Conversation")
        for index, episode in enumerate(conversations)
    ))
    short_art = f'''<div class="episode-art" aria-hidden="true">
        <span class="art-label">The Adam Mattis Show / {escape(SHORT_SERIES)}</span>
        <span class="art-number">{escape(featured_short["number"])}</span>
        <span class="art-title">{escape(featured_short["art_title"])}</span>
        <span class="art-footer">A thought for the road <span>↗</span></span>
    </div>'''
    html = html.replace("{featured_short}", featured_card(featured_short, escape(SHORT_SERIES), short_art))
    html = html.replace("{short_cards}", "\n".join(map(short_card, shorts)))
    html = html.replace("{signup}", signup).replace("form-action 'none'", "form-action " + form_source)
    script = STRUCTURED_DATA.search(html)
    data = json.loads(script[2])
    episodes = [episode_schema(episode) for episode in conversations]
    episodes.extend(episode_schema(episode, "CT") for episode in [featured_short, *shorts])
    series = next(node for node in data["@graph"] if node["@type"] == "PodcastSeries")
    series["episode"] = [{"@id": episode["@id"]} for episode in episodes]
    data["@graph"].extend(episodes)
    structured_data = json.dumps(data, indent=2, ensure_ascii=False).replace("<", "\\u003c")
    return html[:script.start(2)] + structured_data + html[script.end(2):]


def main():
    html = render_homepage()
    if OUTPUT.is_symlink():
        raise SystemExit("Refusing to replace a symlinked output directory")
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir()
    (OUTPUT / "index.html").write_text(html)
    for name in ("privacy.html", "_headers", "robots.txt", "sitemap.xml"):
        shutil.copy2(ROOT / name, OUTPUT / name)
    shutil.copytree(ROOT / "assets", OUTPUT / "assets")
    print("Built static site in", OUTPUT)


if __name__ == "__main__":
    main()
