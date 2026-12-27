"""Sync available KDP fronts, print paintings and jacket text into the static site.

Run python scripts/sync_warns_artwork.py (Pillow and beautifulsoup4 required).
Use --pages-only to rebuild readers' pages from the saved records.
"""
import argparse
from datetime import date
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / '.runtime'), str(ROOT.parent / 'SEERWORLDS_WEB/.runtime')]
from bs4 import BeautifulSoup
from warns_publication import refresh_publication

DINER_ALT = 'A man alone in a lighted diner, seen from a rain-darkened Harmon street.'
IMAGE_PATH = re.compile(r'(/images/[\w/.-]+\.(?:webp|jpg|png))(?:\?v=\w+)?')


def read_json(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))


def save_json(name, data):
    (ROOT / name).write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')


def digest(path):
    data = path.read_bytes()
    if path.suffix in {'.css', '.js'}:
        data = data.replace(b'\r\n', b'\n')
    return hashlib.sha256(data).hexdigest()


def version(url):
    path = ROOT / url.lstrip('/')
    return url + '?v=' + digest(path)[:12] if path.is_file() else url


def output_image(url, image):
    target = ROOT / url.lstrip('/')
    if target.suffix == '.png':
        image.save(target)
    else:
        image.save(target, quality=90, method=6)


def read_jacket(path):
    parts = re.split(r'^(?:# ([A-Z][A-Z ]*)|([A-Z][A-Z_]*):)[ \t]*', path.read_text(encoding='utf-8-sig'), flags=re.M)
    fields = {(parts[i] or parts[i+1]): parts[i+2].strip() for i in range(1, len(parts), 3)}
    return {key.lower(): fields[key] for key in ('TAGLINE', 'HOOK', 'SUBHEAD', 'BODY', 'CLOSING')}


def sync_sources(source):
    pub = read_json('publication-sources.json')
    catalog = read_json('data/warns-catalog.json')
    copy_by_slug = {entry['slug']: entry for entry in catalog}
    manifest = read_json('data/warns-artwork.json')
    records = {entry['number']: entry for entry in manifest['books']}
    globals_by_url = {entry['asset']: entry for entry in manifest['images']}
    collection = read_json('data/seer-collections.json')
    identity = next(item for item in collection['collections'] if item['slug'] == 'seer-warns')
    original_books = list(manifest["books"])
    updated = []
    for book in pub['books']:
        number, slug = book['number'], book['slug']
        directory = source / f'book{number:02}'
        front = directory / 'kdp-export' / f'{slug}-cover-front.jpg'
        if not front.is_file():
            continue
        painting = directory / 'images-print/background.png'
        copy_path = directory / 'images-print/cover-copy.txt'
        jacket = read_jacket(copy_path)
        scene = f'/images/web/scene-{slug}.webp'
        full_url = f'/images/cover-{slug}-front.jpg'
        shutil.copyfile(front, ROOT / full_url.lstrip('/'))
        with Image.open(front) as original:
            cover = original.convert('RGB')
            cover.thumbnail((1280, 2048), Image.Resampling.LANCZOS)
            output_image(book['cover'], cover)
        with Image.open(painting) as original:
            landscape = original.convert('RGB')
            def render(url, size, center=(0.5, 0.63)):
                output_image(url, ImageOps.fit(landscape, size, Image.Resampling.LANCZOS, centering=center))
                return {'asset': url, 'source': painting.relative_to(source).as_posix(),
                        'source_sha256': scene_digest, 'size': list(size)}
            scene_digest = digest(painting)
            render(scene, (1600, 900))
            if number == 1:
                for url, size in [('/images/hero-home.webp', (1920, 1080)), ('/images/hero-home.png', (1920, 1080)),
                                  ('/images/about-scene.webp', (1400, 920)), (identity['image'], (1200, 750)),
                                  ('/assets/seer-collections/seer-warns-20261022.webp', (1200, 750))]:
                    globals_by_url[url] = render(url, size)
                identity.update(width=1200, height=750, alt=DINER_ALT)
                badge = cover.copy()
                badge.thumbnail((400, 640), Image.Resampling.LANCZOS)
                output_image(identity['cover'], badge)
                identity.update(cover_width=badge.width, cover_height=badge.height)
            elif number == 3:
                globals_by_url['/images/hero-sub.webp'] = render('/images/hero-sub.webp', (1920, 750))
        book.update(source_art=front.relative_to(source).as_posix(), source_copy=copy_path.relative_to(source).as_posix(),
                    web_cover_size=list(cover.size))
        records[number] = {'number': number, 'cover': book['cover'], 'size': list(cover.size),
                           'source_cover': book['source_art'], 'source_cover_sha256': digest(front),
                           'full_cover': full_url, 'scene': scene, 'source_scene': painting.relative_to(source).as_posix(),
                           'source_scene_sha256': scene_digest}
        copy_by_slug[slug].update(warning=jacket['tagline'], blurb=jacket['body'].split('\n\n')[0], jacket=jacket)
        updated.append(number)
    if not updated:
        raise ValueError(f'No matching KDP front covers under {source}')
    if manifest['source'] != str(source.resolve()):
        manifest.setdefault('legacy_source', manifest['source'])
    manifest.update(source=str(source.resolve()), books=list(records.values()), images=list(globals_by_url.values()))
    manifest.pop('theme_signature', None)
    if manifest['books'] != original_books:
        pub['artwork_updated'] = date.today().isoformat()
    pub['notes'] = re.sub(r'Artwork:.*?Reader copy:', 'Artwork: KDP fronts and print paintings where supplied. Reader copy:', pub['notes'])
    save_json('data/warns-artwork.json', manifest)
    save_json('publication-sources.json', pub)
    save_json('data/warns-catalog.json', catalog)
    save_json('data/seer-collections.json', collection)
    print('Updated artwork for books', ', '.join(map(str, updated)), flush=True)


def sync_pages():
    refresh_publication()
    css = ROOT / 'style.css'
    css.write_text(IMAGE_PATH.sub(lambda m: version(m[1]), css.read_text(encoding='utf-8')), encoding='utf-8', newline='\n')
    for path in ROOT.rglob('*.html'):
        if any(part.startswith('.') for part in path.relative_to(ROOT).parts):
            continue
        page = BeautifulSoup(path.read_text(encoding='utf-8'), 'html.parser')
        for image in page.select('img[src^="/images/"]'):
            url = urlsplit(image['src']).path
            with Image.open(ROOT / url.lstrip('/')) as art:
                image['width'], image['height'] = art.size
            if url == '/images/about-scene.webp' or url == '/images/hero-home.webp':
                image['alt'] = DINER_ALT
        for tag, attr in [('img', 'src'), ('link', 'href'), ('a', 'href')]:
            for el in page.select(f'{tag}[{attr}]'):
                url = el[attr].split('?')[0]
                if url.startswith('/images/') or url == '/style.css':
                    el[attr] = version(url)
        for el in page.select('[style*="/images/"]'):
            el['style'] = IMAGE_PATH.sub(lambda m: version(m[1]), el['style'])
        for el in page.select('meta[property="og:image"],meta[name="twitter:image"]'):
            url = urlsplit(el['content'])
            if url.path.startswith('/images/') and url.hostname in (None, 'warns.i4seer.com'):
                el['content'] = 'https://warns.i4seer.com' + version(url.path)
        if (theme := page.select_one('meta[name="theme-color"]')):
            theme['content'] = '#1a1e24'
        path.write_text(str(page), encoding='utf-8', newline='\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=Path('C:/SeerPress/SEERWARNS'))
    parser.add_argument('--pages-only', action='store_true')
    args = parser.parse_args()
    if not args.pages_only:
        sync_sources(args.source)
    sync_pages()
