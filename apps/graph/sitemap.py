"""robots.txt and the sitemaps of id.confref.org: the landing pages of all current series and events, at their canonical
address (<IRI>.html), from the index. /sitemap.xml is a sitemap index naming one file per part of at most PART
addresses (the protocol allows 50,000): /sitemaps/series-<n>.xml and /sitemaps/events-<n>.xml. Merged, split and
retired identifiers are not listed (they are not in the entity table). lastmod is the date the index was built.
"""

import json
import re

import config
from common import Response, db, error_page

PART = 40000
KINDS = {"series": "series", "events": "event"}
NAME = re.compile(r"^/sitemaps/(series|events)-([1-9][0-9]*)\.xml$")
XML = "application/xml; charset=utf-8"
HEAD = '<?xml version="1.0" encoding="utf-8"?>\n'
NS = 'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'


def built():
    """The date the index was built (YYYY-MM-DD), or None."""
    row = db().execute("SELECT value FROM meta WHERE key = 'build'").fetchone()
    try:
        return json.loads(row["value"])["built"][:10] if row else None
    except (ValueError, KeyError, TypeError):
        return None


def robots():
    return Response(200, f"User-agent: *\nDisallow:\n\nSitemap: {config.ID}/sitemap.xml\n", "text/plain; charset=utf-8")


def index():
    lastmod = built()
    mod = f"<lastmod>{lastmod}</lastmod>" if lastmod else ""
    items = []
    for name, kind in KINDS.items():
        n = db().execute("SELECT count(*) FROM entity WHERE kind = ?", (kind,)).fetchone()[0]
        for i in range(1, (n + PART - 1) // PART + 1):
            items.append(f"  <sitemap><loc>{config.ID}/sitemaps/{name}-{i}.xml</loc>{mod}</sitemap>")
    return Response(200, f"{HEAD}<sitemapindex {NS}>\n" + "\n".join(items) + "\n</sitemapindex>\n", XML)


def part(path):
    """/sitemaps/<series|events>-<n>.xml, or None when path is no such part."""
    m = NAME.match(path)
    if not m:
        return None
    kind, i = KINDS[m.group(1)], int(m.group(2))
    rows = db().execute("SELECT id FROM entity WHERE kind = ? ORDER BY id LIMIT ? OFFSET ?",
                        (kind, PART, (i - 1) * PART)).fetchall()
    if not rows:
        return error_page(404, "Not found", "No such sitemap.")
    urls = "\n".join(f"  <url><loc>{config.ID}/{kind}/{r['id']}.html</loc></url>" for r in rows)
    return Response(200, f"{HEAD}<urlset {NS}>\n{urls}\n</urlset>\n", XML)


def route(path):
    """The response for path on id.confref.org, or None when it is not one of these files."""
    if path == "/robots.txt":
        return robots()
    if path == "/sitemap.xml":
        return index()
    if path.startswith("/sitemaps/"):
        return part(path) or error_page(404, "Not found", "No such sitemap.")
    return None
