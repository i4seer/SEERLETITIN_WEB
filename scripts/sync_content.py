"""Refresh Let It In website assets and public text from the local book project.

Requires Pillow for image conversion. Never modifies the book project.
Usage: python scripts/sync_content.py --source C:/SEERLETITIN
Then:  python scripts/build_site.py
"""
from pathlib import Path
import argparse, hashlib, json, re, shutil
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SCENES = ['background-concept-03-master.png', 'background-window-master.png',
          'background-care-master.png', 'background-kennel-master.png',
          'background-waiting-room-master.png', 'background-crossing-master.png',
          'background-larch-field-master.png']


def sync(source):
    source = Path(source)
    existing_path = ROOT / 'data/books.json'
    existing = {b['number']: b for b in json.loads(existing_path.read_text(encoding='utf-8'))} if existing_path.exists() else {}
    books, inventory = [], []
    for number in range(1, 8):
        folder = source / f'book{number:02}'
        metadata = (folder / 'metadata.yaml').read_text(encoding='utf-8')
        title = re.search(r'text:\s*"([^"]+)"', metadata)[1]
        slug = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')
        copy_text = (folder / 'images-print/cover-copy.txt').read_text(encoding='utf-8')
        copy = {m[1].strip(): m[2].strip() for m in re.finditer(r'^## ([^\n]+)\n(.*?)(?=^## |\Z)', copy_text, re.M | re.S)}
        old = existing.get(number, {})
        book = {**old, 'number': number, 'title': title, 'slug': slug,
                'isbn': re.search(r'scheme: ISBN-13\s+text:\s*"([0-9]+)"', metadata)[1],
                'status': old.get('status', 'forthcoming'),
                'kindle': old.get('kindle', ''), 'paperback': old.get('paperback', ''),
                'cover': f'/assets/covers/{slug}.webp',
                'scene': f'/assets/scenes/{slug}.webp',
                'tagline': copy['FRONT TAGLINE'], 'hook': copy['BACK HOOK'],
                'blurb': copy['BACK BLURB'], 'closing': copy['BACK CLOSING'],
                'source': f'book{number:02}/images-print/cover-copy.txt'}
        cover = folder / 'images-print/cover-front.png'
        if not cover.exists():
            cover = folder / 'cover-concepts/cover-front-preview.png'
        scene = folder / 'images-print' / SCENES[number - 1]
        for path, url, size in [(cover, book['cover'], (800, 1280)), (scene, book['scene'], (1920, 1320))]:
            destination = ROOT / url.lstrip('/')
            destination.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(path) as original:
                image = ImageOps.exif_transpose(original).convert('RGB')
                image.thumbnail(size, Image.Resampling.LANCZOS)
                image.save(destination, 'WEBP', quality=88, method=6)
                dimensions = list(image.size)
            if path == cover:
                book['cover_size'] = dimensions
            inventory.append({'source': path.relative_to(source).as_posix(), 'asset': url,
                              'source_sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'dimensions': dimensions})
        books.append(book)
    for name in ['AlfaSlabOne-Regular.ttf', 'AlfaSlabOne-OFL.txt', 'Charter-Regular.ttf',
                 'Charter-Bold.ttf', 'Charter-Italic.ttf', 'Charter-LICENSE.txt']:
        shutil.copy2(source / 'fonts' / name, ROOT / 'assets/fonts' / name)
    (ROOT / 'data/books.json').write_text(json.dumps(books, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (ROOT / 'docs/source-inventory.json').write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Refreshed {len(books)} books, {len(inventory)} cover/scene assets, and local fonts.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    sync(parser.parse_args().source)
