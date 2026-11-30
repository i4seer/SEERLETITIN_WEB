# Let It In website

Independent static website for B. Carter's adult science fiction horror series.
Inspired by the Seer Fairies website's book browsing, author pages, series guidance,
and collection links. Let It In has its own charcoal, ivory, and burnt-orange theme,
the Alfa Slab One lettering used on the actual covers, and original book artwork.

All seven books are **coming soon**, confirmed by the author November 30, 2026.
No release dates, prices, Amazon links, or review claims have been invented.

## Local files and deployment

The site is built directly into this project root. It is ready for a static host
such as GitHub Pages, with `.nojekyll`, a custom 404, sitemap, robots file, and CNAME.
The configured address is `https://letitin.i4seer.com`, following the existing
i4Seer collection subdomains. Change `data/site.json` and rebuild if another address
is wanted. DNS, GitHub, deployment, and validation are handled by the owner.
No branches, commits, pushes, hosting registration, or deployments were made.

## Rebuild

Run `python scripts/build_site.py` from any directory. Only Python's standard
library is needed. Page content is generated from the data files and that script;
edit those sources instead of editing generated HTML.

To refresh covers, scenes, and descriptions from the book project,
run `python scripts/sync_content.py --source C:/SEERLETITIN`, then rebuild. Refreshing
images requires Pillow. The source book folders are read only. The import preserves
publication statuses and edition links already set in `data/books.json`.

## Publication updates

Each entry in `data/books.json` owns its `status`, `kindle`, and `paperback` fields.
When a book is published, set its status to `published` and add the confirmed Amazon
edition URLs. Update the coming-soon introductions and news in `scripts/build_site.py`
to match the actual announcement, then rebuild. The builder refuses a published book
without a confirmed Amazon edition link. ISBNs come from the supplied metadata.

## Content and artwork

Book titles, taglines, descriptions, and ISBNs come from `C:/SEERLETITIN/bookNN`.
Reading samples are handled by Amazon after publication. The full manuscripts
and production files are not copied into this website. Cover imports use the latest numbered front-cover previews;
wide scenes use the original text-free background masters. Source hashes and asset
dimensions are recorded in `docs/source-inventory.json`.

The seven novels appear in their source reading order. All six existing collection
websites and i4Seer Home are linked in the publisher bar, footer, and collection page.
Changes to those other websites are outside this project's scope.

Fonts and their licenses are included under `assets/fonts`. The menu works with
keyboard focus, Escape, outside clicks, and reduced-motion preferences. Links and
all content remain available without JavaScript; the mobile navigation also has
a no-script fallback.
