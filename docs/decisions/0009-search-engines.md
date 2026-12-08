# 0009 Search engines

Status: accepted · Date: 2026-12-08

## Context

The landing pages of the series and events on id.confref.org could be crawled and indexed (no `noindex`, no
robots.txt that excludes them), but search engines found them only through the search pages of the labs, about 3,500
pages of 25 results each, all of which named `/search/` as their canonical address, and through the links between
series and events. Neither host had a sitemap.

## Decision

- **labs.confref.org:** `/sitemap.xml` lists the pages of the labs (those of the site, the search, the map, the
  dashboard), made by Hugo (`site/layouts/sitemap.xml`). `/robots.txt` (`site/layouts/robots.txt`) names it and the
  sitemap of id.confref.org, and keeps crawlers out of the search results with a query, filters or another order
  (`Disallow: /search/?`, with `Allow` for the plain lists `?page=`, `?kind=series`, `?kind=event` and their pages)
  and out of their JSON twins (`/api/search`): their combinations are endless (crawlers paged through them by the
  thousand), and the landing pages are in the sitemaps.
- **id.confref.org:** the application answers `/robots.txt` (everything allowed, the sitemap named) and `/sitemap.xml`,
  a sitemap index of `/sitemaps/series-<n>.xml` and `/sitemaps/events-<n>.xml` with at most 40,000 addresses each
  (`apps/graph/sitemap.py`). They list the landing page (`<IRI>.html`, the canonical address of the page) of every
  current series and event of the index, the merged, split and retired identifiers not; `lastmod` in the index is the
  date the index was built. Made from the index at each request, they follow every new load.
- **The search pages** name themselves with their parameters as canonical address. The plain lists (all, all series,
  all events, in pages) can be indexed; the results of a query, a filter or another order have
  `<meta name="robots" content="noindex, follow">` as well, for the crawlers that reach them all the same.
- The sitemaps are registered with the search engines (Google Search Console, Bing Webmaster Tools) by the owner of
  the domains.

## Consequences

The landing pages are found through the sitemaps, independent of the search. The documents in RDF (`.ttl`, `.jsonld`,
`.nt`, `.rdf`) and the records (`/data/…`) are not listed but not excluded either.
