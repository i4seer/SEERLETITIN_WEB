"""Build the independent Let It In static website. Standard library only.

Run: python scripts/build_site.py
Reads the local data files and assets. Never deploys or accesses GitHub.
"""
from pathlib import Path
from urllib.parse import urlsplit
import hashlib, html, json, re

ROOT = Path(__file__).resolve().parents[1]
SITE = json.loads((ROOT / 'data/site.json').read_text(encoding='utf-8'))
BOOKS = json.loads((ROOT / 'data/books.json').read_text(encoding='utf-8'))
COLLECTIONS = json.loads((ROOT / 'data/collections.json').read_text(encoding='utf-8'))
NAVIGATION = json.loads((ROOT / 'data/seer-family.json').read_text(encoding='utf-8'))
PUBLICATION = json.loads((ROOT / 'docs/amazon-editions.json').read_text(encoding='utf-8'))
PUBLISHED = [book for book in BOOKS if book['status'] == 'published']
FINALE = next(book for book in BOOKS if book.get('is_series_finale'))
BASE = SITE['base_url'].rstrip('/')
ROUTES = []
e = lambda value: html.escape(str(value), quote=True)


def save(path, text):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8', newline='\n')


def version(path):
    return path + '?v=' + hashlib.sha256((ROOT / path.lstrip('/')).read_bytes()).hexdigest()[:12]


def paras(text):
    return ''.join('<p>' + e(part) + '</p>' for part in re.split(r'\n\s*\n', text.strip()))


def book_url(book):
    return '/books/' + book['slug'] + '/'


def image(path, alt, size=None, eager=False, cls=''):
    dimensions = f' width="{size[0]}" height="{size[1]}"' if size else ''
    loading = ' fetchpriority="high"' if eager else ' loading="lazy"'
    return f'<img src="{version(path)}" alt="{e(alt)}"{dimensions}{loading}' + (f' class="{cls}"' if cls else '') + '>'


def cover(book, eager=False, cls=''):
    return image(book['cover'], book['title'] + ' — Let It In, Book ' + str(book['number']), book['cover_size'], eager, cls)


def status(book):
    labels = {'forthcoming': 'Coming soon', 'published': 'Available now', 'review': 'In review', 'writing': 'In development'}
    label = labels[book['status']]
    if book.get('is_series_finale'):
        label = ('Series finale · ' + book['release_window_label']) if book['status'] != 'published' else 'Series finale · Available now'
    return '<span class="status">' + e(label) + '</span>'


def brand():
    return '<a class="brand" href="/" aria-label="Let It In home"><small>Seer Press</small><strong>LET <span>IT IN</span></strong></a>'


def family():
    names = {'seer-worlds': 'Worlds', 'journey': 'Journey', 'seer-frights': 'Frights',
             'seer-warns': 'Warns', 'seer-fairies': 'Fairies', 'seer-stories': 'Stories',
             'let-it-in': 'Let It In', 'seer-after-dark': 'After Dark'}
    links = ''.join('<a href="' + e('/' if item['slug'] == 'let-it-in' else item['website']) + '"' +
                    (' aria-current="true"' if item['slug'] == 'let-it-in' else '') +
                    '>' + e(names[item['slug']]) + '</a>' for item in NAVIGATION)
    return '<nav class="sp-family-nav" aria-label="Seer Press websites"><div class="sp-family-inner"><a class="sp-family-home" href="https://i4seer.com/">i4Seer Home</a><div class="sp-family-links">' + links + '</div><details class="sp-family-mobile"><summary>Collections</summary><div class="sp-family-menu">' + links + '</div></details></div></nav>'


def header(active):
    items = [('/', 'Home'), ('/books/', 'Books'), ('/series/', 'The Story'), ('/about/', 'About'), ('/news/', 'News')]
    links = ''.join('<a href="' + url + '"' + (' aria-current="page"' if url == active else '') + '>' + label + '</a>' for url, label in items)
    return family() + '<header class="site-header"><div class="shell header-inner">' + brand() + '<button class="menu-btn" type="button" aria-controls="main-nav" aria-expanded="false" aria-label="Open navigation">Menu</button><nav class="main-nav" id="main-nav" aria-label="Main navigation">' + links + '</nav></div></header>'


def footer():
    others = ''.join('<a href="' + e(c['website']) + '">' + e(c['name']) + '</a>' for c in COLLECTIONS)
    return '<footer class="footer"><div class="shell"><div class="footer-grid"><div>' + brand() + '<p>Ordinary families. Unfamiliar intentions. Connected science fiction horror by B. Carter, published by Seer Press.</p><a class="text-link" href="https://i4seer.com/">Visit i4Seer</a></div><div><h2>Explore Let It In</h2><nav class="footer-links" aria-label="Let It In pages"><a href="/books/">The books</a><a href="/series/#reading-order">Reading order</a><a href="/series/">The story</a><a href="/about/">About B. Carter</a><a href="/news/">Publication news</a><a href="/contact/">Contact</a></nav></div><div><h2>Other Seer collections</h2><nav class="footer-links" aria-label="Other collections">' + others + '<a href="/other-series/">Explore all collections</a></nav></div></div><div class="footer-base"><span>© 2026 Institute for Seer LLC. All rights reserved.</span><span>Let It In · A Seer Press series</span></div></div></footer>'


def page(route, title, description, content, active='', art=None, schema=None, track=True):
    art = art or BOOKS[0]['scene']
    canonical = BASE + route
    schema = schema or {'@context': 'https://schema.org', '@type': 'WebPage', 'name': title,
                        'description': description, 'url': canonical,
                        'isPartOf': {'@type': 'WebSite', 'name': 'Let It In', 'url': BASE + '/'}}
    social_type = 'book' if schema.get('@type') == 'Book' else 'website'
    markup = '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#080e11"><title>' + e(title) + '</title><meta name="description" content="' + e(description) + '"><link rel="canonical" href="' + canonical + '"><meta property="og:type" content="' + social_type + '"><meta property="og:site_name" content="Let It In"><meta property="og:title" content="' + e(title) + '"><meta property="og:description" content="' + e(description) + '"><meta property="og:url" content="' + canonical + '"><meta property="og:image" content="' + BASE + version(art) + '"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="' + e(title) + '"><meta name="twitter:description" content="' + e(description) + '"><meta name="twitter:image" content="' + BASE + version(art) + '"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="manifest" href="/site.webmanifest"><link rel="stylesheet" href="' + version('/assets/site.css') + '"><link rel="stylesheet" data-seer-family href="' + version('/assets/seer-family.css') + '"><noscript><link rel="stylesheet" href="' + version('/assets/no-script.css') + '"></noscript><script type="application/ld+json">' + json.dumps(schema, ensure_ascii=False).replace('</', '<\\/') + '</script></head><body><a class="skip" href="#main">Skip to content</a>' + header(active) + '<main id="main">' + content + '</main>' + footer() + '<script src="' + version('/assets/site.js') + '" defer></script></body></html>\n'
    save('index.html' if route == '/' else (route.strip('/') + '/index.html' if route.endswith('/') else route.lstrip('/')), markup)
    if track:
        ROUTES.append(route)


def subhero(eyebrow, title, description, crumbs=''):
    return '<section class="subhero"><div class="shell">' + ('<p class="crumbs">' + crumbs + '</p>' if crumbs else '') + '<p class="eyebrow">' + e(eyebrow) + '</p><h1>' + title + '</h1><p class="lede">' + e(description) + '</p></div></section>'


def card(book, heading='h3', tagline=False):
    editions = '<div class="book-editions">' + ''.join('<a href="' + e(book[key]) + '" target="_blank" rel="noopener">' + label + '</a>' for key, label in [('kindle', 'Kindle'), ('paperback', 'Paperback')] if book.get(key)) + '</div>' if book['status'] == 'published' else ''
    return '<article class="book-card"><a class="book-art" href="' + book_url(book) + '">' + cover(book) + '</a><p class="book-number">Book ' + str(book['number']) + '</p><' + heading + '><a href="' + book_url(book) + '">' + e(book['title']) + '</a></' + heading + '>' + ('<p class="tagline">' + e(book['tagline']) + '</p>' if tagline else '') + status(book) + editions + '</article>'


def series_links():
    return '<div class="actions">' + ''.join('<a class="btn btn-outline" href="' + e(url) + '" target="_blank" rel="noopener">Amazon ' + label + ' series</a>' for label, url in [('Kindle', PUBLICATION['series_links']['kindle']), ('paperback', PUBLICATION['series_links']['paperback'])]) + '</div>'


def finale_feature():
    return '<section class="section section-panel" id="series-finale"><div class="shell series-finale"><a class="finale-art" href="' + book_url(FINALE) + '">' + cover(FINALE, cls='finale-cover') + '</a><div><p class="eyebrow">Book 7 · The series finale</p><h2>' + e(FINALE['title']) + '</h2><p class="finale-date">' + e(FINALE['release_window_label']) + '</p><p class="lede">The seventh and final novel concludes the Let It In series.</p><p>' + e(FINALE['tagline']) + '</p><p>Read Books 1–6 now, then follow the story to its conclusion in The World They Kept.</p><a class="btn btn-primary" href="' + book_url(FINALE) + '">Explore the final book</a></div></div></section>'


def collections(items):
    return '<div class="collection-grid">' + ''.join('<article class="collection-card"><a class="collection-image" href="' + e(c['website']) + '">' + image(c['image'], c['alt'], (c['width'], c['height'])) + '</a><p class="eyebrow">' + e(c['category']) + '</p><h3><a href="' + e(c['website']) + '">' + e(c['name']) + '</a></h3><p>' + e(c['description']) + '</p><a class="text-link" href="' + e(c['website']) + '">' + e(c['cta']) + '</a></article>' for c in items) + '</div>'


def buy_links(book):
    if book['status'] != 'published':
        if book.get('is_series_finale'):
            return '<p class="finale-date">' + e(book['release_window_label']) + '.</p><p>The seventh and final novel concludes the Let It In series. Edition links will be added when available.</p>'
        return '<p class="muted">Coming soon. Publication details will appear here when the book is available.</p>'
    urls = [(label, book.get(key)) for label, key in [('Kindle', 'kindle'), ('Paperback', 'paperback')] if book.get(key)]
    if not urls or any(urlsplit(url).hostname not in {'amazon.com', 'www.amazon.com'} for _, url in urls):
        raise ValueError('Published books require confirmed Amazon edition links: ' + book['title'])
    return '<div class="actions">' + ''.join('<a class="btn btn-primary" href="' + e(url) + '" target="_blank" rel="noopener">' + label + '</a>' for label, url in urls) + '</div>'


def build():
    # Bust cached local fonts whenever the source typefaces change.
    css = (ROOT / 'assets/site.css').read_text(encoding='utf-8')
    css = re.sub(r"url\(['\"]?(/assets/fonts/[^'\"()]+)['\"]?\)", lambda m: 'url("' + version(m[1].split('?')[0]) + '")', css)
    save('assets/site.css', css)
    first, second = BOOKS[:2]
    home = '<section class="hero"><div class="hero-art">' + image(first['scene'], 'An empty field where Alder High School should be, beneath a storm-dark sky', (1511, 1041), True) + '</div><div class="shell hero-content"><div class="hero-copy"><p class="eyebrow">Adult science fiction horror</p><h1 class="hero-title">The school<br>came back.<br><em>One classroom<br>did not.</em></h1><p class="lede">A father goes to collect his daughter. He finds an empty field. She can see him from inside the school.</p><div class="actions"><a class="btn btn-primary" href="/books/">Discover the books</a><a class="btn btn-outline" href="/series/">The story</a></div><p class="hero-byline">LET IT IN · A connected series by B. Carter</p></div></div></section>'
    home += '<div class="premise-strip"><div class="shell"><span><strong>Seven connected novels</strong> · Read in order</span><span>Books 1–6 available now</span><span>Book 7 concludes the series · ' + e(FINALE['release_window_label']) + '</span></div></div>'
    home += '<section class="section"><div class="shell editorial"><div class="editorial-copy"><p class="eyebrow">Welcome to Alder</p><h2>It started with<br>a better life.</h2><p class="lede">The companies brought jobs, better homes, and equipment the hospital needed. People had good reasons to trust them.</p><p>By the time anyone understood what else they were building, their work was already part of the town’s schools, medical care, and private lives.</p><a class="text-link" href="/series/">Inside the story</a></div><ul class="story-list"><li><h3>At the school</h3><p>A missing classroom. Eleven students and their teacher. A father who recognizes the machinery keeping them out of reach.</p></li><li><h3>At home</h3><p>A man trapped on another world. Someone with his face sitting at his family’s table.</p></li><li><h3>In the system</h3><p>Care that genuinely helps. Records that can be used against you. A world being prepared for someone else.</p></li></ul></div></section>'
    home += '<section class="section section-panel"><div class="shell"><div class="section-top"><div><p class="eyebrow">Books 1–6 · Available now</p><h2>What did we let in?</h2></div><a class="text-link" href="/books/">Explore the published books</a></div><div class="cover-shelf">' + ''.join(card(b) for b in PUBLISHED) + '</div>' + series_links() + '</div></section>'
    home += finale_feature()
    home += '<section class="section"><div class="shell scene-feature"><figure>' + image(second['scene'], 'A chair beside an observation window overlooking an unfamiliar industrial world', (1516, 1037)) + '<figcaption>From the cover artwork for Someone Else Is Home.</figcaption></figure><div><p class="eyebrow">Someone Else Is Home · Book 2</p><h2>He wants to go home.<br>Someone already has.</h2><p>Mark Ellery promised his daughter a driving lesson. Now he is in a room he cannot leave, answering questions about the life he wants back.</p><p>His wife and daughter believe he has already returned. Every ordinary thing he remembers could help the man who took his place.</p><a class="text-link" href="' + book_url(second) + '">Meet Mark Ellery</a></div></div></section>'
    by_slug = {c['slug']: c for c in COLLECTIONS}
    chosen = [by_slug[slug] for slug in ('seer-warns', 'seer-stories', 'seer-fairies')]
    home += '<section class="section"><div class="shell"><div class="section-top"><div><p class="eyebrow">More from Seer Press</p><h2>There’s more beyond this door.</h2></div><a class="text-link" href="/other-series/">All Seer collections</a></div>' + collections(chosen) + '</div></section>'
    page('/', 'Let It In — Science Fiction Horror by B. Carter', 'Books 1–6 of Let It In are available now. The World They Kept, Book 7, concludes the series and is expected by December 20, 2026.', home, '/')

    catalog = subhero('Seven connected novels', 'The books.', 'Start with What We Asked For. Follow the crossing, the people left behind, and the world their choices make possible.')
    catalog += '<section class="section"><div class="shell"><div class="book-status-note"><p><strong>Books 1–6 are published.</strong> Start the series now. The World They Kept, Book 7, is the final novel and is expected by December 20, 2026.</p></div><div class="catalog-grid">' + ''.join(card(b, 'h2', True) for b in PUBLISHED) + '</div></div></section>'
    catalog += finale_feature()
    catalog += '<section class="section rule" id="amazon-series" aria-labelledby="amazon-series-title"><div class="shell"><div class="section-intro"><p class="eyebrow">Let It In on Amazon</p><h2 id="amazon-series-title">Choose your edition.</h2><p>Browse the available Kindle and paperback books in the series.</p></div>' + series_links() + '</div></section>'
    page('/books/', 'The Books — Let It In', 'Explore published Let It In Books 1–6 and the concluding seventh novel, The World They Kept, expected by December 20, 2026.', catalog, '/books/')

    for index, book in enumerate(BOOKS):
        url = book_url(book)
        content = subhero('Let It In · Book ' + str(book['number']), e(book['title']), book['tagline'], '<a href="/">Home</a> / <a href="/books/">Books</a> / ' + e(book['title']))
        content += '<section class="section"><div class="shell book-layout"><aside class="book-media">' + cover(book, True, 'book-cover') + status(book) + '</aside><article class="book-description"><p class="eyebrow">A science fiction horror novel by B. Carter</p><h2>' + e(book['hook'].splitlines()[0].capitalize()) + '</h2>' + paras(book['blurb']) + '<p class="book-closing">' + e(book['closing']) + '</p><div class="actions"><a class="btn btn-primary" href="/series/#reading-order">View reading order</a></div><dl class="book-facts"><div><dt>Series</dt><dd>Let It In · Book ' + str(book['number']) + '</dd></div><div><dt>Audience</dt><dd>Adult</dd></div><div><dt>Genre</dt><dd>Science fiction horror</dd></div><div><dt>ISBN-13</dt><dd>' + book['isbn'] + '</dd></div></dl>' + buy_links(book) + '<nav class="book-navigation" aria-label="Books in reading order">'
        if index:
            previous = BOOKS[index - 1]
            content += '<a href="' + book_url(previous) + '"><span class="small-label">Previous book</span><br>' + e(previous['title']) + '</a>'
        else:
            content += '<span></span>'
        if index + 1 < len(BOOKS):
            following = BOOKS[index + 1]
            content += '<a href="' + book_url(following) + '"><span class="small-label">Next book</span><br>' + e(following['title']) + '</a>'
        else:
            content += '<a href="/books/">Return to all books</a>'
        content += '</nav></article></div></section><section class="section section-panel"><div class="shell scene-feature"><figure>' + image(book['scene'], 'Original cover artwork for ' + book['title']) + '<figcaption>Original artwork from ' + e(book['title']) + '.</figcaption></figure><div><p class="eyebrow">Let It In · Book ' + str(book['number']) + '</p><h2>' + e(book['tagline']) + '</h2><a class="text-link" href="/books/">Explore the other books</a></div></div></section>'
        schema = {'@context': 'https://schema.org', '@type': 'Book', 'name': book['title'], 'isbn': book['isbn'], 'position': book['number'], 'author': {'@type': 'Person', 'name': 'B. Carter'}, 'publisher': {'@type': 'Organization', 'name': 'Seer Press'}, 'genre': 'Science fiction horror', 'inLanguage': 'en', 'url': BASE + url, 'image': BASE + version(book['cover']), 'description': book['tagline'], 'isPartOf': {'@type': 'BookSeries', 'name': 'Let It In'}}
        availability = ' Available now.' if book['status'] == 'published' else ' The series finale. ' + book['release_window_label'] + '.' if book.get('is_series_finale') else ' Coming soon.'
        page(url, book['title'] + ' — Let It In, Book ' + str(book['number']), book['tagline'] + ' A science fiction horror novel by B. Carter.' + availability, content, '/books/', book['cover'], schema)

    story = subhero('The story behind Let It In', 'The help was real.<br>So was the cost.', 'Alien contact, AI-driven manipulation, and family suspense. A connected series about the price of accepting a better life without asking who is building it.')
    story += '<section class="section"><div class="shell two-col"><article class="prose"><h2>A town with reasons to be grateful.</h2><p>The companies brought jobs back to Alder. They helped equip its hospital, offered families better homes, and built technology that made ordinary life easier. By the time anyone understood what else they were building, their work was already part of the town’s schools, medical care, and private lives.</p><p>Behind the helpful AI systems and familiar corporate names are people with access to worlds beyond our own. Some of those people are not human. They have competing plans for Earth, and the machinery needed to carry them out is already running.</p><h2>The people who keep things working.</h2><p>A maintenance worker. A delivery driver. A family running a kennel. A bus driver trying to get through her shift. Let It In follows people who notice practical details, test the ordinary explanation, and make mistakes while trying to keep the people they love safe.</p><p>Their choices reach from kitchens and hospital rooms to places built for lives very different from ours. Cutting power could stop a crossing or kill someone who depends on the equipment. A comfortable room can provide everything a person needs except permission to leave.</p><h2>The crossing is only the beginning.</h2><p>The first two novels follow different families caught in the crisis in Alder. Later books move into its aftermath: the people left on Earth, care systems built on old records, survivors whose experiences become someone else’s instructions, and bodies learning to need a different world.</p><p>The stories are told in close, conversational first person. The larger threat keeps coming closer to something the narrator thought was theirs.</p></article><aside class="aside-note"><p class="eyebrow">Before you begin</p><h2>Read in order.</h2><p>These novels follow connected events, with consequences that carry into later books. Begin with What We Asked For, then Someone Else Is Home.</p><p>Written for adult readers, with psychological horror, alien contact, and threats to family and identity.</p><a class="text-link" href="#reading-order">View the reading order</a></aside></div></section>'
    story += '<section class="section section-panel" id="reading-order"><div class="shell"><div class="section-intro"><p class="eyebrow">Your way into the series</p><h2>The reading order.</h2><p class="lede">Seven novels. One connected story. Books 1–6 are available now. The World They Kept, Book 7, finishes the series and is expected by December 20, 2026.</p></div><ol class="reading-order">' + ''.join('<li><a href="' + book_url(b) + '"><span class="order">Book ' + str(b['number']) + '</span><span><strong>' + e(b['title']) + '</strong><small>' + e(b['tagline']) + '</small>' + status(b) + '</span></a></li>' for b in BOOKS) + '</ol></div></section>'
    story += finale_feature()
    page('/series/', 'The Story & Reading Order — Let It In', 'Discover Alder, the crossing, and the family stories behind Let It In. Find the recommended reading order for all seven science fiction horror novels.', story, '/series/')

    about = subhero('B. Carter · Seer Press', 'About Let It In.', 'Science fiction horror about ordinary people, familiar routines, and the things they did not knowingly invite into their lives.')
    about += '<section class="section"><div class="shell two-col"><article class="prose"><h2>The series.</h2><p>Let It In is a connected adult science fiction horror series by B. Carter. It begins in Alder, where the same technology that helped a town prosper is doing work its residents never agreed to.</p><p>Its horror grows from things that matter: a missing child, a familiar face, a treatment that genuinely helps, and the practical difficulty of refusing someone who controls what your family needs.</p><p>Read the seven novels in their numbered order. Books 1–6 are available now. The World They Kept, Book 7, concludes the series and is expected by December 20, 2026. Explore each book’s cover and premise on this site.</p><h2>About B. Carter.</h2><p>B. Carter writes science fiction horror about ordinary people whose work, families, and choices become entangled with forces they did not invite into their lives knowingly.</p><p>A Native American computer engineer, veteran, rock collector, hiker, and lifelong reader, B. Carter holds a PhD in Computer Engineering and Computer Science.</p><p>He lives with too many books, not enough shelves, and a strong policy of leaving the hall light on.</p><p class="author-signature">B. Carter</p><h2>Seer Press.</h2><p>Let It In is published by Seer Press, an imprint of Institute for Seer LLC. Find the broader collection of books at <a href="https://i4seer.com/">i4Seer</a>.</p></article><aside class="aside-note"><p class="eyebrow">A place to begin</p><h2>What We Asked For</h2><p>The school came back. One classroom did not.</p><p>The first novel follows Tom Bellamy, a maintenance worker trying to reach the children still missing from his daughter’s school.</p><div class="actions"><a class="btn btn-primary" href="' + book_url(first) + '">About the first book</a></div></aside></div></section>'
    page('/about/', 'About B. Carter & the Series — Let It In', 'Meet B. Carter, author of Let It In, a connected adult science fiction horror series published by Seer Press.', about, '/about/')

    news = subhero('From Seer Press', 'Publication news.', 'Six books available now. One final novel to come.')
    news += '<section class="section"><div class="shell"><article class="news-entry"><p class="news-date"><time datetime="2026-12-13">December 13, 2026</time><br>Publication update</p><div><p class="eyebrow">Books 1–6 · Available now</p><h2>Six books. The finale is next.</h2><p>The first six Let It In novels are published, from What We Asked For through Better Every Day. Begin with Book 1 and follow the story in order.</p><p>The World They Kept is Book 7 and the final novel. It concludes the seven-book Let It In series and is expected by December 20, 2026.</p><p>Find the available Kindle and paperback editions on Amazon, or explore each published book for its edition links.</p>' + series_links() + '<div class="actions"><a class="btn btn-primary" href="/books/">Explore the published books</a></div></div></article></div></section>'
    news += finale_feature()
    news += '<section class="section"><div class="shell"><article class="news-entry"><p class="news-date"><time datetime="2026-11-30">November 30, 2026</time><br>Series introduction</p><div><h2>Welcome to Let It In.</h2><p>Seven connected science fiction horror novels by B. Carter, beginning with What We Asked For and Someone Else Is Home. Explore the people at the center of each story, then follow the reading order to the concluding seventh novel.</p><a class="text-link" href="/series/#reading-order">See the reading order</a></div></article></div></section>'
    page('/news/', 'Publication News — Let It In', 'Books 1–6 are published. The World They Kept, Book 7, concludes Let It In and is expected by December 20, 2026.', news, '/news/')

    contact = subhero('Get in touch', 'Contact Seer Press.', 'Questions about Let It In, review copies, interviews, or rights?')
    contact += '<section class="section"><div class="shell two-col"><article class="prose"><h2>Press & publishing.</h2><p>For review-copy requests, interviews, permissions, and rights inquiries, contact Seer Press.</p><p><a class="contact-link" href="mailto:press@i4seer.com">press@i4seer.com</a></p><h2>For B. Carter.</h2><p>For author correspondence, use:</p><p><a class="contact-link" href="mailto:authors@i4seer.com">authors@i4seer.com</a></p></article><aside class="aside-note"><p class="eyebrow">Stay with the story</p><h2>Publication updates.</h2><p>Books 1–6 are available now. The seventh and final novel, The World They Kept, is expected by December 20, 2026. Follow the news and book pages for the series conclusion and edition details.</p><a class="text-link" href="/news/">Visit publication news</a></aside></div></section>'
    page('/contact/', 'Contact — Let It In & Seer Press', 'Contact Seer Press and B. Carter about Let It In, review copies, interviews, and publishing rights.', contact)

    others = subhero('The Seer Press collection', 'Other worlds.<br>Other ways in.', 'Explore more stories by B. Carter, from dark folklore and psychological drama to fantasy and adventure.')
    others += '<section class="section"><div class="shell">' + collections(COLLECTIONS) + '</div></section>'
    page('/other-series/', 'Other Seer Collections — Let It In', 'Explore Seer Fairies, Seer Frights, Seer Warns, Seer Worlds, Journey, and Seer Stories from B. Carter and Seer Press.', others)
    missing = subhero('Page not found', 'This door leads nowhere.', 'The page you’re looking for could not be found.')
    missing += '<section class="section"><div class="shell actions"><a class="btn btn-primary" href="/">Return home</a><a class="btn btn-outline" href="/books/">Explore the books</a></div></section>'
    page('/404.html', 'Page Not Found — Let It In', 'Return to the Let It In series website.', missing, track=False)
    save('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join('  <url><loc>' + BASE + route + '</loc></url>\n' for route in ROUTES) + '</urlset>\n')
    save('robots.txt', 'User-agent: *\nAllow: /\nSitemap: ' + BASE + '/sitemap.xml\n')
    save('routes.json', json.dumps(ROUTES, indent=2) + '\n')
    save('CNAME', urlsplit(BASE).hostname + '\n')
    save('.nojekyll', '')
    save('site.webmanifest', json.dumps({'name': 'Let It In', 'short_name': 'Let It In', 'start_url': '/', 'display': 'standalone', 'background_color': '#080e11', 'theme_color': '#080e11', 'icons': [{'src': '/assets/favicon.svg', 'sizes': 'any', 'type': 'image/svg+xml'}]}, indent=2) + '\n')
    print(f'Built {len(ROUTES)} pages plus a custom 404, using {len(BOOKS)} books and their original covers.')


if __name__ == '__main__':
    build()
