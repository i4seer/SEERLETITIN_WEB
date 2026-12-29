# Let It In website

Independent static website for B. Carter's adult science fiction horror series.
Inspired by the Seer Fairies website's book browsing, author pages, series guidance,
and collection links. Let It In has its own charcoal, ivory, and burnt-orange theme,
the Alfa Slab One lettering used on the actual covers, and original book artwork.

Let It In is **complete**. All seven novels are published, confirmed by the author on December 29, 2026. The World They Kept (Book 7) is the published finale. Its Kindle and paperback links use the author-supplied Amazon series listings; readers choose Book 7 there. Existing edition links for Books 1–6 are preserved.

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
publication statuses, edition links, release-window fields and finale flags already set in `data/books.json`.

## Publication updates

Each entry in `data/books.json` owns its `status`, `kindle`, and `paperback` fields.
When a book is published, set its status to `published` and add the confirmed Amazon
edition URLs. Update the publication introductions and news in `scripts/build_site.py`
to match the actual announcement, then rebuild. The builder refuses a published book
without a confirmed Amazon edition link. ISBNs come from the supplied metadata.

## Content and artwork

Book titles, taglines, descriptions, and ISBNs come from `C:/SEERLETITIN/bookNN`.
Reading samples are handled by Amazon after publication. The full manuscripts
and production files are not copied into this website. Cover imports prefer current production `images-print/cover-front.png` exports, falling back to a numbered preview only when a production front is absent;
wide scenes use the original text-free background masters. Source hashes and asset
dimensions are recorded in `docs/source-inventory.json`.

The seven novels appear in their source reading order. All six existing collection
websites and i4Seer Home are linked in the publisher bar, footer, and collection page.
Changes to those other websites are outside this project's scope.

Fonts and their licenses are included under `assets/fonts`. The menu works with
keyboard focus, Escape, outside clicks, and reduced-motion preferences. Links and
all content remain available without JavaScript; the mobile navigation also has
a no-script fallback.

## December 13, 2026 publication and cover refresh

All seven production fronts and their text-free background scenes are refreshed from `C:/SEERLETITIN`. The author confirmed Books 1–6 published. The supplied Amazon series views show six Kindle entries despite a stale four-book heading. Paperback ASINs are listed for Books 1–5, with Add to cart for 1–4 and buying options for 5. Book 6 links to its Kindle ASIN in the paperback view, and the individual page exposes only Kindle; no Book 6 paperback link is invented. Evidence and exact URLs are saved in `docs/amazon-editions.json`.

Book 7, *The World They Kept*, remains forthcoming. Its `release_window_end` is `2026-12-20`, interpreting the author's “end of next week” on Sunday, December 13. Reader-facing copy says “Expected by December 20, 2026.” An exact release day is not claimed in structured data. Its refreshed cover is featured separately on Home, Books, The Story and News, and the individual book page states that it is the seventh and final novel and concludes the series. The six published books have edition links. The site is not labeled complete already; Book 7 is the announced conclusion.

The existing dark theme, author biography and seven-collection navigation are retained. Reading samples remain on Amazon after publication. All work is local; the owner handles GitHub, deployment and validation.


## Current cover refresh — December 29, 2026

Books now live under `C:/SeerPress`; this website is in `C:/SeerPress_Web/SEERLETITIN_WEB`. Run `python scripts/refresh_covers.py` (Pillow required) to import the current KDP front JPEGs and `images-print/background.png` paintings. This artwork-only command keeps reader copy, publication status, Amazon links, navigation and the existing theme. It records exact source paths, hashes and retained editions in `data/cover-refresh.json`; books without new exports retain their earlier artwork. The new command supersedes the older source-refresh paths below. A normal page build still uses saved local artwork. No Git or deployment actions.

## Shared author section

The About author section matches https://i4seer.com/about/#author, including its scarecrow image, caption, four-paragraph note, typography and responsive layout. Local artwork, font and stylesheet copies are in `assets/author-note/`; the content snapshot is `data/author-note.json`. `scripts/author_section.py` refreshes only this section. The available page builders call the renderer and refresh helper automatically.
