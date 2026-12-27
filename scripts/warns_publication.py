"""Render the saved, verified Warns editions without inferring releases from artwork."""
from datetime import date
from html import escape
import json
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]


def fragment(markup):
    return BeautifulSoup(markup, 'html.parser')


def purchase_links(book, classes):
    links = []
    for edition, label in [('kindle', 'Kindle'), ('paperback', 'Paperback')]:
        if book.get(edition):
            links.append(
                f'<a class="{classes}" href="{escape(book[edition], quote=True)}" '
                f'target="_blank" rel="noopener" '
                f'aria-label="{escape(book["title"], quote=True)} — {label}">{label}</a>'
            )
    return ''.join(links)


def refresh_publication():
    data = json.loads((ROOT / 'publication-sources.json').read_text(encoding='utf-8'))
    copy = {b['slug']: b for b in json.loads((ROOT / 'data/warns-catalog.json').read_text(encoding='utf-8'))}
    published = [b for b in data['books'] if b['status'] == 'published']
    upcoming = len(data['books']) - len(published)
    count = len(published)
    verified = date.fromisoformat(data['verified_on'])
    verified_label = f'{verified:%B} {verified.day}, {verified.year}'

    home_path = ROOT / 'index.html'
    home = BeautifulSoup(home_path.read_text(encoding='utf-8'), 'html.parser')
    home.select_one('.warns-publication-band p:not(.eyebrow)').string = (
        f'{count} Seer Warns novels are available in Kindle and paperback. '
        'Each story stands alone, so you can start with any warning.'
    )
    shelf = home.select_one('.cover-showcase')
    shelf.clear()
    for book in published:
        title = escape(book['title'])
        width, height = book['web_cover_size']
        shelf.append(fragment(f"""<a class="cover-tile" href="/books/{book['slug']}/">
<img src="{book['cover']}" width="{width}" height="{height}" alt="" loading="lazy"/>
<small>Book {book['number']:02}</small><span>{title}</span></a>"""))
    home.select_one('.hero-copy .tagline').string = copy['the-good-father']['warning']
    for link in home.select('a[href="/books/"]'):
        if 'Browse all twenty' in link.get_text():
            link.string = 'Browse the published books'
    home_path.write_text(str(home), encoding='utf-8', newline='\n')

    catalog_path = ROOT / 'books/index.html'
    catalog = BeautifulSoup(catalog_path.read_text(encoding='utf-8'), 'html.parser')
    catalog.select_one('.page-hero .lede').string = (
        f'{count} published novels, one small town. Each is a self-contained warning '
        'and stands completely alone. The order below is a suggestion for a first '
        'journey through Harmon. Begin anywhere.'
    )
    note = catalog.select_one('.publication-note')
    note.select_one('.eyebrow').string = 'Available now'
    note.select_one('p:not(.eyebrow)').string = (
        f'All {count} published Seer Warns books are available in Kindle and paperback.'
    )
    book_list = catalog.select_one('.book-list')
    book_list.clear()
    for book in published:
        c = copy[book['slug']]
        title = escape(book['title'])
        book_list.append(fragment(f'''<article class="book-row">
<a class="book-card-link" href="/books/{book['slug']}/" aria-label="View details for {title}"></a>
<div class="cover"><img src="{book['cover']}" width="{book['web_cover_size'][0]}" height="{book['web_cover_size'][1]}" alt="{title} cover"/></div>
<div class="info"><p class="eyebrow">{escape(c['eyebrow'])}</p><h3>{title}</h3>
<p class="who">{escape(c['who'])}</p><p class="blurb">{escape(c['blurb'])}</p>
<p class="warning">{escape(c['warning'])}</p></div>
<div class="pills">{purchase_links(book, 'status-pill purchase')}</div></article>'''))
    old_placeholder = catalog.select_one('[data-development-placeholder]')
    if old_placeholder:
        old_placeholder.decompose()
    if upcoming:
        book_list.insert_after(fragment(f'''<div class="publication-note" data-development-placeholder="">
<div><p class="eyebrow">In development</p><h2>More lives in Harmon.</h2>
<p>{upcoming} more standalone novels are planned. New books will join this shelf as they are published.</p></div>
<a class="btn btn-primary" href="/news/">Publication news</a></div>'''))
    catalog_path.write_text(str(catalog), encoding='utf-8', newline='\n')

    for book in data['books']:
        path = ROOT / 'books' / book['slug'] / 'index.html'
        page = BeautifulSoup(path.read_text(encoding='utf-8'), 'html.parser')
        c = copy[book['slug']]
        jacket = c.get('jacket')
        cover = page.select_one('.warns-book-cover')
        if cover.parent.name != 'a':
            cover.wrap(page.new_tag('a', href=f'/images/cover-{book["slug"]}-front.jpg',
                                    attrs={'aria-label': f'View full cover of {book["title"]}'}))
        if jacket:
            hero = page.select_one('.warns-book-hero')
            hero['style'] = f"--warns-scene:url('/images/web/scene-{book['slug']}.webp')"
            hero.select_one('.lede').string = jacket['tagline']
            page.select_one('.warns-book-title').string = c['who'].split(' · ')[0]
            page.select_one('.warns-book-tagline').string = jacket['subhead']
            page.select_one('.warns-story-closing').string = jacket['closing']
            for selector, paragraphs in [('.warns-story-hook', jacket['hook'].splitlines()),
                                          ('.warns-story-copy', jacket['body'].split('\n\n'))]:
                section = page.select_one(selector)
                section.clear()
                for paragraph in filter(None, paragraphs):
                    element = page.new_tag('p')
                    element.string = paragraph
                    section.append(element)
            for meta in page.select('meta[name="description"],meta[property="og:description"],meta[name="twitter:description"]'):
                meta['content'] = book['title'] + '. ' + jacket['tagline']
        actions = page.select_one('.warns-book-actions')
        actions.clear()
        available = book['status'] == 'published'
        if available:
            for edition, label, classes in [
                ('kindle', 'Kindle on Amazon', 'btn btn-primary'),
                ('paperback', 'Paperback on Amazon', 'btn warns-btn-outline')
            ]:
                if book.get(edition):
                    link = page.new_tag('a', href=book[edition], attrs={
                        'class': classes, 'target': '_blank', 'rel': 'noopener'})
                    link.string = label
                    actions.append(link)
        else:
            release_note = page.new_tag('span', attrs={'class': 'warns-release-note'})
            release_note.string = 'Coming soon. Publication news will appear here when this book is available.'
            actions.append(release_note)
        link = page.new_tag('a', href='/books/', attrs={'class': 'warns-text-link'})
        link.string = 'All published books'
        actions.append(link)
        page.select_one('.warns-book-content > .eyebrow').string = (
            f'Book {book["number"]} · ' + ('Available now' if available else 'Coming soon')
        )
        for fact in page.select('.warns-book-facts > div'):
            if fact.select_one('dt').get_text(strip=True) == 'Availability':
                fact.select_one('dd').string = 'Kindle & paperback' if available else 'Forthcoming'
        if available:
            nav = page.select_one('.warns-book-nav')
            nav.clear()
            index = published.index(book)
            for adjacent in [published[index-1] if index else None,
                             published[index+1] if index+1 < count else None]:
                if adjacent:
                    link = page.new_tag('a', href=f'/books/{adjacent["slug"]}/')
                    link.string = f'Book {adjacent["number"]} · {adjacent["title"]}'
                    nav.append(link)
                else:
                    nav.append(page.new_tag('span'))
        path.write_text(str(page), encoding='utf-8', newline='\n')

    news_path = ROOT / 'news/index.html'
    news = BeautifulSoup(news_path.read_text(encoding='utf-8'), 'html.parser')
    intro = news.select_one('.warns-news-intro')
    intro.select_one('.eyebrow').clear()
    intro.select_one('.eyebrow').append(fragment(
        f'<time datetime="{data["verified_on"]}">{verified_label}</time> · Publication check'
    ))
    intro.select_one('h2').string = f'{count} books. Kindle and paperback.'
    intro.select_one('.lede').string = (
        f'The first {count} Seer Warns novels by B. Carter are available now, '
        f'from {published[0]["title"]} through {published[-1]["title"]}.'
    )
    update = intro.select_one('[data-cover-update]')
    if update is None:
        update = news.new_tag('p', attrs={'data-cover-update': ''})
        intro.append(update)
    update.string = (
        f'The Amazon series listings confirm {count} Kindle editions and {count} paperbacks.'
    )
    grid = news.select_one('.warns-release-grid')
    grid.clear()
    for book in published:
        title = escape(book['title'])
        grid.append(fragment(f'''<article class="warns-release-card">
<a class="warns-release-cover" href="/books/{book['slug']}/"><img src="{book['cover']}"
alt="{title} cover" width="{book['web_cover_size'][0]}" height="{book['web_cover_size'][1]}" loading="lazy"/></a>
<div><p class="eyebrow">Book {book['number']} · Published</p>
<h3><a href="/books/{book['slug']}/">{title}</a></h3><p>{escape(copy[book['slug']]['warning'])}</p>
<div class="warns-release-links">{purchase_links(book, '')}</div></div></article>'''))
    note = news.select_one('.publication-note')
    note.select_one('p:not(.eyebrow)').string = (
        f'{upcoming} more novels are planned. New releases and purchase links will appear as each book is published.'
    )
    note.select_one('a').string = 'Explore the published books'
    news_path.write_text(str(news), encoding='utf-8', newline='\n')
    print(f'Updated Warns publication pages: {count} published books, {upcoming} forthcoming.', flush=True)
