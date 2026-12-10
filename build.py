"""Build the static redesign from the reviewed clinic content snapshot."""
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'
DATA = json.loads((ROOT / 'content.json').read_text(encoding='utf-8'))

def versioned_asset(filename):
    source = DIST / 'assets' / filename
    content = source.read_bytes()
    version = sha256(content).hexdigest()[:12]
    output = source.with_stem(f'{source.stem}-{version}')
    output.write_bytes(content)
    return f'/assets/{output.name}'

STYLE_URL = versioned_asset('style.css')
SCRIPT_URL = versioned_asset('site.js')
ORIGINAL = 'https://smolensk.vet-centre.ru'
BOOK_URL = ORIGINAL + '/contacts/#zapis'
BOOKING_PATH = '/booking/'
LOGIN_PATH = '/login/'
DOCUMENTS_PATH = '/documents/'
BRAND = 'Ветеринарный центр доктора Базылевского'
SECTIONS = {
    '/services/': 'Услуги', '/price/': 'Цены', '/team/': 'Врачи',
    '/about-us/': 'О центре', '/stock/': 'Новости и акции',
    '/news/': 'Полезно знать', '/otzyvy/': 'Отзывы', '/contacts/': 'Контакты',
}
BRANCHES = {
    'smolensk': ('Смоленск', 'ул. 25 Сентября, 30В', 'Круглосуточно', '+7 (920) 300-04-00', '+79203000400'),
    'novoseltsy': ('Новосельцы', 'ул. Юбилейная, 16', 'Ежедневно, 10:00–19:00', '+7 (920) 301-22-00', '+79203012200'),
}
GROUPS = {
    'Приём и профилактика': ('obshchaya-terapiya', 'vakcinaciya', 'chipirovanie', 'ekzoticheskie-zhivotnye', 'evtanaziya'),
    'Диагностика': ('kompleksnaya-diagnostika', 'issledovaniya-i-diagnostika', 'magnitno-rezonansnaya-tomografiya', 'rentgenodiagnostika', 'uzi-dlya-zhivotnyh'),
    'Узкие специалисты': ('dermatologiya', 'kardiologiya', 'nevrologiya', 'onkologiya', 'ortopediya-i-travmatologiya', 'oftalmologiya', 'stomatologiya', 'urologiya-i-nefrologiya'),
    'Хирургия и стационар': ('anesteziologiya', 'hirurgiya', 'stacionar-orit'),
}
CATEGORY = {
    'obshchaya-terapiya': ('stethoscope', 'Первичный осмотр, профилактика и план лечения.'),
    'vakcinaciya': ('syringe', 'Подбор вакцины и графика прививок для питомца.'),
    'chipirovanie': ('chip', 'Установка микрочипа и регистрация животного.'),
    'ekzoticheskie-zhivotnye': ('paw', 'Приём птиц, грызунов, рептилий и других экзотических питомцев.'),
    'evtanaziya': ('heart', 'Консультация врача и обсуждение возможных решений.'),
    'kompleksnaya-diagnostika': ('scan', 'Обследование питомца по нескольким направлениям за один визит.'),
    'issledovaniya-i-diagnostika': ('flask', 'Анализы крови и мочи, исследования по назначению врача.'),
    'magnitno-rezonansnaya-tomografiya': ('scan', 'Магнитно-резонансная томография по предварительной записи.'),
    'rentgenodiagnostika': ('scan', 'Рентгенологические исследования для уточнения диагноза.'),
    'uzi-dlya-zhivotnyh': ('scan', 'Ультразвуковое исследование органов и тканей.'),
    'dermatologiya': ('paw', 'Обследование и лечение заболеваний кожи и шерсти.'),
    'kardiologiya': ('pulse', 'Обследование сердца и наблюдение у ветеринарного кардиолога.'),
    'nevrologiya': ('brain', 'Консультация и обследование при нарушениях работы нервной системы.'),
    'onkologiya': ('heart', 'Диагностика новообразований и подбор тактики лечения.'),
    'ortopediya-i-travmatologiya': ('bone', 'Помощь при травмах и заболеваниях суставов, костей и связок.'),
    'oftalmologiya': ('eye', 'Осмотр глаз, диагностика и лечение офтальмологических заболеваний.'),
    'stomatologiya': ('tooth', 'Осмотр, санация полости рта и лечение зубов.'),
    'urologiya-i-nefrologiya': ('flask', 'Диагностика заболеваний почек и мочевыводящих путей.'),
    'anesteziologiya': ('pulse', 'Оценка состояния питомца и сопровождение процедур под анестезией.'),
    'hirurgiya': ('cross', 'Плановые и экстренные операции, послеоперационное наблюдение.'),
    'stacionar-orit': ('heart', 'Наблюдение и интенсивная терапия под контролем специалистов.'),
}
ICONS = {
    'pin': '<path d="M20 10c0 5-8 11-8 11s-8-6-8-11a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'phone': '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.7 19.7 0 0 1-8.6-3.1 19.4 19.4 0 0 1-6-6A19.7 19.7 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7l.6 2.8a2 2 0 0 1-.5 2.1L7.9 9.9a16 16 0 0 0 6.1 6.2l1.3-1.3a2 2 0 0 1 2.1-.5l2.9.6a2 2 0 0 1 1.7 2Z"/>',
    'calendar': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18m-12 5 2 2 4-4"/>',
    'search': '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 4 4"/>',
    'user': '<circle cx="12" cy="8" r="3.5"/><path d="M5 20v-1a5 5 0 0 1 5-5h4a5 5 0 0 1 5 5v1"/>',
    'close': '<path d="m6 6 12 12M6 18 18 6"/>',
    'chevron': '<path d="m9 18 6-6-6-6"/>',
    'down': '<path d="m6 9 6 6 6-6"/>',
    'mouse': '<rect x="6" y="2.5" width="12" height="19" rx="6"/><path d="M12 6v3"/>',
    'stethoscope': '<path d="M5 3H3v6a5 5 0 0 0 10 0V3h-2m-3 11v2a5 5 0 0 0 10 0v-2"/><circle cx="18" cy="11" r="3"/>',
    'syringe': '<g transform="rotate(-45 12 12)"><path d="M2 12h5m9 0h5m0-3.7v7.4"/><rect x="7" y="8.8" width="9" height="6.4" rx="1"/><path d="M10 9v2.2M13 9v2.2"/></g>',
    'chip': '<rect x="6" y="6" width="12" height="12" rx="2"/><rect x="10" y="10" width="4" height="4" rx="1"/><path d="M10 3v3m4-3v3m-4 12v3m4-3v3M3 10h3m-3 4h3m12-4h3m-3 4h3"/>',
    'paw': '<ellipse cx="5" cy="10" rx="2" ry="2.6" transform="rotate(-28 5 10)"/><ellipse cx="9.5" cy="6" rx="2" ry="2.7" transform="rotate(-12 9.5 6)"/><ellipse cx="14.5" cy="6" rx="2" ry="2.7" transform="rotate(12 14.5 6)"/><ellipse cx="19" cy="10" rx="2" ry="2.6" transform="rotate(28 19 10)"/><path d="M12 13c2.2 0 2.7 2.2 4.8 3.4 2.8 1.6 1.4 5.1-1.6 4.6-1.3-.2-2.1-.8-3.2-.8s-1.9.6-3.2.8c-3 .5-4.4-3-1.6-4.6C9.3 15.2 9.8 13 12 13Z"/>',
    'heart': '<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0l-1 1-1-1a5.5 5.5 0 0 0-7.8 7.8l1 1L12 21l7.8-7.6 1-1a5.5 5.5 0 0 0 0-7.8Z"/>',
    'scan': '<path d="M4 8V4h4m8 0h4v4m0 8v4h-4m-8 0H4v-4m3-4h10"/><circle cx="12" cy="12" r="3"/>',
    'flask': '<path d="M10 2h4m-4 0v6.4L4.6 18a2 2 0 0 0 1.7 3h11.4a2 2 0 0 0 1.7-3L14 8.4V2M7 15h10"/>',
    'pulse': '<path d="M2 12h4l3-7 4 14 3-7h6"/>',
    'brain': '<path d="M12 5a3 3 0 0 0-5.8-1 4 4 0 0 0-2.5 5.9 4 4 0 0 0 1.3 7A3.5 3.5 0 0 0 12 18V5Zm0 0a3 3 0 0 1 5.8-1 4 4 0 0 1 2.5 5.9 4 4 0 0 1-1.3 7A3.5 3.5 0 0 1 12 18m-5-6c2 0 3-1 3-3m7 3c-2 0-3-1-3-3"/>',
    'bone': '<path d="M17 3a2.8 2.8 0 0 0-2.5 4.1l-7.4 7.4A2.8 2.8 0 1 0 4 19a2.8 2.8 0 1 0 5-1.1l7.5-7.4A2.8 2.8 0 1 0 20 6a2.8 2.8 0 0 0-3-3Z"/>',
    'eye': '<path d="M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12Z"/><circle cx="12" cy="12" r="2.7"/>',
    'tooth': '<path d="M12 5c-2.3-1.6-4.2-2-6-1C2 6.3 4.9 12.4 6 17c.5 2 1.2 3 2.3 3 1.8 0 1.5-6 3.7-6s1.9 6 3.7 6c1.1 0 1.8-1 2.3-3 1.1-4.6 4-10.7 0-13-1.8-1-3.7-.6-6 1Z"/>',
    'cross': '<path d="M10 3h4a1 1 0 0 1 1 1v5h5a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1h-5v5a1 1 0 0 1-1 1h-4a1 1 0 0 1-1-1v-5H4a1 1 0 0 1-1-1v-4a1 1 0 0 1 1-1h5V4a1 1 0 0 1 1-1Z"/>',
    'info': '<circle cx="12" cy="12" r="9"/><path d="M12 11v5m0-8h.01"/>',
    'star': '<path d="m12 3 2.8 5.7 6.2.9-4.5 4.4 1.1 6.2-5.6-2.9-5.6 2.9 1.1-6.2L3 9.6l6.2-.9L12 3Z"/>',
}

def icon(name, extra=''):
    return f'<svg class="icon {extra}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'

def button(label, href, style='primary', glyph='', extra=''):
    graphic = icon(glyph) if glyph else ''
    return f'<a class="button button--{style}" href="{escape(href)}" {extra}>{graphic}{escape(label)}</a>'

def book(style='primary', label='Записаться на приём'):
    return button(label, BOOKING_PATH, style, 'calendar', 'data-book')

def brand(show_location=True):
    location = '<small>Смоленск и Новосельцы</small>' if show_location else ''
    return f'<a class="brand" href="/"><img src="/assets/brand.png" width="52" height="52" alt=""><span><strong>Ветцентр Базылевского</strong>{location}</span></a>'

def nav(current, urls):
    def link(url):
        active = current == url or current.startswith(url)
        state = ' aria-current="page"' if active else ''
        return f'<a href="{url}"{state}>{SECTIONS[url]}</a>'
    return ''.join(link(url) for url in urls)

def messenger_links():
    phone = BRANCHES['smolensk'][4]
    return f'''
    <div class="messenger-links" role="group" aria-label="Мессенджеры">
      <a class="icon-button messenger-link messenger-link--max" href="https://web.max.ru/" aria-label="MAX" title="MAX" aria-haspopup="dialog" data-max-open><img src="/assets/messengers/max.svg" width="22" height="22" alt=""></a>
      <a class="icon-button messenger-link messenger-link--whatsapp" href="https://wa.me/{phone.lstrip('+')}" aria-label="WhatsApp" title="WhatsApp" target="_blank" rel="noopener"><span class="messenger-mark" aria-hidden="true"></span></a>
      <a class="icon-button messenger-link messenger-link--telegram" href="https://t.me/{phone}" aria-label="Telegram" title="Telegram" target="_blank" rel="noopener"><span class="messenger-mark" aria-hidden="true"></span></a>
    </div>'''

def header(current):
    login_state = ' aria-current="page"' if current == LOGIN_PATH else ''
    return f'''
<a class="skip" href="#main">Перейти к содержанию</a>
<header class="header"><div class="wrap header__inner">
    {brand(show_location=False)}
    <div class="header__actions">
      <a class="icon-button header-search" href="/search/" aria-label="Поиск по сайту" data-search-open>{icon('search')}</a>
      <a class="icon-button header-login" href="{LOGIN_PATH}" aria-label="Вход в личный кабинет"{login_state}>{icon('user')}</a>
      <button class="icon-button menu-button" type="button" aria-controls="site-menu" aria-expanded="false" aria-haspopup="dialog" aria-label="Меню" data-menu-open><span class="menu-glyph" aria-hidden="true"></span><span class="menu-button__label">Меню</span></button>
    </div>
</div></header>'''

def menu_drawer(current):
    home_state = ' aria-current="page"' if current == '/' else ''
    return f'''
<dialog class="menu-drawer" id="site-menu" aria-labelledby="site-menu-title"><div class="menu-drawer__inner" data-dialog-backdrop>
  <div class="menu-drawer__top">
    <h2 id="site-menu-title" class="sr-only">Меню</h2>
    {brand(show_location=False)}
    <button class="icon-button dialog__close menu-close" type="button" aria-label="Закрыть меню" autofocus><span class="menu-glyph" aria-hidden="true"></span></button>
  </div>
  <nav class="menu-drawer__links" aria-label="Разделы меню"><a href="/"{home_state}>Главная</a>{nav(current, SECTIONS)}</nav>
  <div class="menu-drawer__actions">{book()}</div>
</div>
</dialog>'''

def footer():
    return f'''
<footer class="footer"><div class="wrap footer__grid">
    <div>{brand()}<p>Ветеринарная помощь в Смоленске и Новосельцах.</p></div>
    <nav aria-label="Разделы сайта">{nav('', ('/services/', '/price/', '/team/', '/about-us/'))}</nav>
    <nav aria-label="Информация">{nav('', ('/stock/', '/news/', '/otzyvy/', '/contacts/'))}</nav>
    <div class="footer__contacts"><a href="tel:+79203000400"><small>Смоленск · круглосуточно</small><strong>+7 (920) 300-04-00</strong></a><a href="tel:+79203012200"><small>Новосельцы · 10:00–19:00</small><strong>+7 (920) 301-22-00</strong></a>{messenger_links()}</div>
</div><div class="wrap footer__legal"><span>© 2026, ООО «ВетЭксперт»</span><a href="{DOCUMENTS_PATH}">Документы клиники</a></div></footer>'''

def booking_phones():
    links = ''.join(
        f'<a href="tel:{phone}"><span><strong>{name}</strong><small>{hours}</small></span><span>{display} {icon("phone")}</span></a>'
        for name, _, hours, display, phone in BRANCHES.values()
    )
    return f'<div class="booking-branches">{links}</div>'

def dialog():
    _, _, _, display_phone, phone = BRANCHES['smolensk']
    return f'''
<dialog id="booking" class="dialog" aria-labelledby="booking-title"><div class="dialog__body">
  <button class="icon-button dialog__close" type="button" aria-label="Закрыть">{icon('close')}</button>
  <h2 id="booking-title">Запись на приём</h2><p>Позвоните в нужный филиал или оставьте заявку на обратный звонок.</p>
  {booking_phones()}
  {button('Оставить заявку на сайте клиники', BOOK_URL, 'primary', 'calendar')}
</div></dialog>
<dialog id="search-dialog" class="dialog" aria-labelledby="search-title"><div class="dialog__body">
  <button class="icon-button dialog__close" type="button" aria-label="Закрыть">{icon('close')}</button>
  <h2 id="search-title">Поиск по сайту</h2><label class="search-field">{icon('search')}<span class="sr-only">Поисковый запрос</span><input type="search" placeholder="Услуга, врач или раздел" data-site-search autofocus></label>
  <div class="search-results" aria-live="polite"></div>
</div></dialog>
<dialog id="max-dialog" class="dialog" aria-labelledby="max-title"><div class="dialog__body">
  <button class="icon-button dialog__close" type="button" aria-label="Закрыть">{icon('close')}</button>
  <h2 id="max-title">Найти клинику в MAX</h2><p>Вставьте номер филиала в поиск MAX и выберите «Найти по номеру».</p>
  <div class="messenger-phone">
    <input aria-label="Номер клиники" type="tel" value="{display_phone}" readonly>
    <button class="button button--secondary" type="button" data-copy-phone="{phone}">Скопировать номер</button>
  </div>
  <div class="copy-status" role="status"></div>
  <div class="inline-actions">
    {button('Открыть MAX', 'https://web.max.ru/', extra='target="_blank" rel="noopener"')}
    {button('Позвонить в клинику', f'tel:{phone}', 'secondary', 'phone')}
  </div>
</div></dialog>'''

def layout(title, current, description, content, home=False):
    display = f'{BRAND} · Смоленск' if home else f'{title} | Ветцентр Базылевского'
    return f'''<!doctype html>
<html lang="ru"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{escape(description)}">
<meta name="theme-color" content="#f5f9ff">
<title>{escape(display)}</title><link rel="icon" href="/assets/brand.png">
<link rel="preload" href="/assets/golos-cyr.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{STYLE_URL}"><script src="{SCRIPT_URL}" defer></script>
</head><body>{header(current)}
<main id="main">{content}</main>{footer()}{menu_drawer(current)}{dialog()}
</body></html>'''

def write(url, content):
    file = DIST / url.strip('/') / 'index.html'
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(content, encoding='utf-8')

def intro(title, description='', parent=None, label=None):
    crumb = f'<a href="{parent}">{escape(SECTIONS[parent])}</a>{icon("chevron")}' if parent else ''
    current = escape(label or title)
    return f'''
<section class="page-intro"><div class="wrap"><nav class="breadcrumbs" aria-label="Путь к странице">
<a href="/">Главная</a>{icon('chevron')}{crumb}<span aria-current="page">{current}</span></nav>
<h1>{escape(title)}</h1>{f'<p>{escape(description)}</p>' if description else ''}</div></section>'''

def section_head(title, href='', label='', description=''):
    action = button(label, href, 'secondary') if href else ''
    detail = f'<p>{escape(description)}</p>' if description else ''
    return f'<div class="section-head"><div><h2>{escape(title)}</h2>{detail}</div>{action}</div>'

def picture(src, alt='', cls='', lazy=True, style=''):
    alt = escape(alt)
    loading = 'loading="lazy"' if lazy else 'fetchpriority="high"'
    if src:
        inline_style = f' style="{escape(style)}"' if style else ''
        return f'<img class="{cls}" src="{escape(src)}" alt="{alt}" {loading} decoding="async"{inline_style}>'
    return ''

def record_image(item):
    return item.get('image') or item.get('imageUrl', '').replace('/ ', '/%20')

def portrait(item):
    position = item.get('portraitLayout')
    style = ''
    if position:
        x, y, scale, *rotation = position
        style = f'--portrait-x:{x:g}%;--portrait-y:{y:g}%;--portrait-scale:{scale:g}'
        if rotation:
            style += f';--portrait-roll:{rotation[0]:g}deg'
    return picture(record_image(item), cls='portrait', style=style)

def cover_image(item):
    source = item.get('source', item['url'])
    if '/stock/' not in source and not source.endswith('/komanda-bazylevskogo-na-nvc-2021/'):
        return record_image(item)
    title = item['title'].lower().replace('ё', 'е')
    themes = (
        ('shelter', r'приют|благотворительн'),
        ('checkup', r'чекап|чек[ -]ап'),
        ('dermatology', r'дерматолог'),
        ('dental', r'стоматолог|санаци|ротовой полости'),
        ('branch', r'открыли новый филиал|новосельц|день открытых дверей'),
        ('contact', r'со связью|мессенджер'),
        ('hours', r'круглосут|режим[ае]? работ|график[ае]? работ'),
        ('prevention', r'вакцин|привив'),
        ('diagnostics', r'мрт|оборудован|анализ|диагностик'),
        ('offer', r'акци[яию]|скидк|специальн|лояльност|горячие цены'),
        ('specialist', r'прием|врач|стоматолог|партнер'),
    )
    theme = next((name for name, pattern in themes if re.search(pattern, title)), 'center')
    asset = f'/assets/covers/{theme}.webp'
    return asset if (DIST / asset.lstrip('/')).exists() else record_image(item)

def service_icon(glyph):
    variant = ' service-icon--vaccination' if glyph == 'syringe' else ''
    return f'<span class="service-icon{variant}">{icon(glyph)}</span>'

def service_card(title, href, glyph, description=''):
    return f'<a class="service-card" href="{href}">{service_icon(glyph)}<span><strong>{escape(title)}</strong>{f"<small>{escape(description)}</small>" if description else ""}</span><span class="service-chevron">{icon("chevron")}</span></a>'

def doctor_anchor(item):
    return 'doctor-' + item['url'].strip('/').rsplit('/', 1)[-1]

def doctor_card(item):
    branch = BRANCHES[item['branch']][0] if item['branch'] in BRANCHES else ''
    labels = f'<small class="doctor-branch">{branch}</small>' if branch else ''
    return f'''<article class="doctor-card" id="{escape(doctor_anchor(item))}">
        <div class="doctor-card__image">{portrait(item)}</div>
        <div class="doctor-card__body">{labels}<h3>{escape(item['title'])}</h3><p>{escape(item['role'])}</p></div>
    </article>'''

def post_card(item):
    date = f'<time>{escape(item["date"])}</time>' if item.get('date') else ''
    return f'''<article class="post-card" data-match="{escape(item['title'])}"><a href="{escape(item['url'])}">
      <div class="post-card__image">{picture(cover_image(item)) or icon('paw')}</div>
      <div class="post-card__body">{date}<h3>{escape(item["title"])}</h3></div></a></article>'''

def directions(key):
    query = {
        'smolensk': 'Смоленск, улица 25 Сентября, 30В',
        'novoseltsy': 'Смоленская область, деревня Новосельцы, Юбилейная улица, 16',
    }[key]
    return 'https://yandex.ru/maps/?' + urlencode({'mode': 'search', 'text': query})

def contact_cards():
    cards = []
    for key, (name, address, hours, display, phone) in BRANCHES.items():
        cards.append(f'''<article class="branch" id="{key}"><span class="service-icon">{icon('pin')}</span>
          <p class="branch__hours">{icon('clock')}{hours}</p><h3>{name}</h3><p>{address}</p>
          <a class="branch__tel" href="tel:{phone}">{display}</a>
          {button('Построить маршрут', directions(key), 'secondary', 'pin')}</article>''')
    return '<div class="branch-grid">' + ''.join(cards) + '</div>'

def filter_field(placeholder, label):
    return f'<label class="search-field">{icon("search")}<span class="sr-only">{escape(label)}</span><input type="search" data-filter placeholder="{escape(placeholder)}"></label><p class="filter-empty" hidden aria-live="polite">Совпадений нет. Попробуйте другой запрос.</p>'

services = DATA['services']
by_category = {}
for service in services:
    by_category.setdefault(service['category'], []).append(service)
team = DATA['team']
stock = DATA['stock']
news = DATA['news']
gallery = DATA['gallery']

featured = [
    ('Терапия', 'obshchaya-terapiya'), ('Вакцинация', 'vakcinaciya'),
    ('Диагностика', 'kompleksnaya-diagnostika'), ('Хирургия', 'hirurgiya'),
    ('Стоматология', 'stomatologiya'), ('Стационар', 'stacionar-orit'),
]
featured_services = ''.join(service_card(title, by_category[key][0]['url'], *CATEGORY[key]) for title, key in featured)
featured_team = [team[0]] + [doctor for doctor in team if any(name in doctor['title'] for name in ('Котов', 'Глушенок'))]
hero = f'''
<div class="hero-story" data-scroll-story>
 <div class="hero-stage">
  <section class="wrap hero">
    <div class="hero__media">
      {picture('/assets/hero-poster.webp', '', 'hero__poster', lazy=False)}
      <video data-scroll-video data-src="/assets/hero.mp4" muted playsinline preload="none" poster="/assets/hero-poster.webp" aria-hidden="true"></video>
    </div>
    <div class="hero__shade"></div>
    <div class="hero__copy">
      <p class="eyebrow hero__eyebrow"><span></span> Ветеринарный центр в Смоленске</p>
      <h1>Мы лечим<br>по-настоящему.</h1>
      <p class="hero__lead">От первого осмотра до сложной операции. Заботимся о питомцах в Смоленске и Новосельцах.</p>
      <div class="hero__actions">{book()}{button('Выбрать услугу', '/services/', 'glass')}</div>
    </div>
    <div class="hero__scrub" aria-hidden="true">{icon('mouse')}<span>Листайте, чтобы смотреть</span><span class="hero__track"><i></i></span></div>
  </section>
<div class="wrap essentials">
 <a href="tel:+79203000400"><span class="service-icon">{icon('clock')}</span><span><strong>Смоленск · круглосуточно</strong><small>ул. 25 Сентября, 30В</small></span>{icon('chevron', 'essentials__arrow')}</a>
 <a href="tel:+79203012200"><span class="service-icon">{icon('pin')}</span><span><strong>Филиал в Новосельцах</strong><small>Юбилейная, 16 · 10:00–19:00</small></span>{icon('chevron', 'essentials__arrow')}</a>
 <a href="/price/"><span class="service-icon">{icon('stethoscope')}</span><span><strong>Стоимость услуг</strong><small>Прайс с поиском по процедурам</small></span>{icon('chevron', 'essentials__arrow')}</a>
</div>
 </div>
</div>'''

home = f'''{hero}
<section class="section wrap" id="services">
 {section_head('Чем мы можем помочь', '/services/', 'Все услуги')}
 <div class="service-grid">{featured_services}</div>
</section>
<section class="section section--tinted"><div class="wrap about-feature">
 <div class="about-feature__image">{picture(gallery[0], 'Приём пациента в смоленском ветцентре')}</div>
 <div class="about-feature__copy">
   <p class="eyebrow">О центре</p><h2>Всё для лечения питомца в одном месте</h2>
   <p>В смоленском филиале можно пройти осмотр, лабораторные исследования, УЗИ, рентген или МРТ. Если питомцу нужно наблюдение, работает стационар.</p>
   {button('Подробнее о центре', '/about-us/', 'secondary')}
 </div>
</div></section>
<section class="section wrap">{section_head('Наши врачи', '/team/', 'Вся команда')}
 <div class="people-grid">{''.join(doctor_card(item) for item in featured_team)}</div>
</section>
<section class="section section--tinted"><div class="wrap">{section_head('Новости центра', '/stock/', 'Все новости и акции')}
 <div class="post-grid">{''.join(post_card(item) for item in stock[:3])}</div>
</div></section>
<section class="section wrap">{section_head('Как нас найти', '/contacts/', 'Контакты и запись')}{contact_cards()}</section>'''
write('/', layout('', '/', 'Круглосуточная ветеринарная помощь в Смоленске и приём в Новосельцах. Услуги, врачи, цены и запись.', home, home=True))

services_path = '/services/'
service_groups = []
for group, keys in GROUPS.items():
    cards = []
    for key in keys:
        if key not in by_category:
            continue
        service = by_category[key][0]
        category_url = f'/services/{key}/'
        title = DATA['categories'].get(category_url, service['title'])
        route = category_url if len(by_category[key]) > 1 else service['url']
        cards.append(service_card(title, route, *CATEGORY[key]))
    service_groups.append(f'<section class="filter-group directory-group"><h2>{group}</h2><div class="service-grid">{"".join(cards)}</div></section>')
all_services = ''.join(f'<li><a href="{item["url"]}">{escape(item["title"])}</a></li>' for item in services)
services_content = f'''{intro('Ветеринарные услуги', 'Приём, диагностика и лечение домашних животных.', label='Услуги')}
<div class="wrap page-body" data-filter-scope>
 {filter_field('Например, вакцинация', 'Найти ветеринарную услугу')}
 {''.join(service_groups)}
 <section class="filter-group directory-group"><details class="plain-details"><summary>Алфавитный список процедур</summary><ul class="service-list">{all_services}</ul></details></section>
</div>'''
write(services_path, layout('Ветеринарные услуги', services_path, 'Каталог ветеринарных услуг клиники в Смоленске.', services_content))

def clinic_callout(title='Нужна консультация?'):
    return f'<aside class="callout"><div><h2>{escape(title)}</h2><p>Администратор подскажет, в каком филиале доступна услуга, и предложит время приёма.</p></div>{book()}</aside>'

for key, group in by_category.items():
    category_url = f'/services/{key}/'
    label = DATA['categories'].get(category_url, group[0]['title'])
    glyph, summary = CATEGORY.get(key, ('cross', 'Уточните возможность записи у администратора клиники.'))
    cards = ''.join(service_card(item['title'], item['url'], glyph) for item in group)
    content = f'''{intro(label, summary, services_path)}
    <div class="wrap page-body"><div class="service-grid">{cards}</div>{clinic_callout()}</div>'''
    write(category_url, layout(label, category_url, summary, content))
    for item in group:
        title = item.get('heading') or item['title']
        related = ''.join(service_card(other['title'], other['url'], glyph) for other in group if item != other)
        specific = f'<section class="directory-group"><h2>Услуги направления</h2><div class="service-grid">{related}</div></section>' if related else ''
        body = f'''{intro(title, '', services_path, item['title'])}
         <div class="wrap page-body"><div class="detail-grid">
          <div class="prose">{service_icon(glyph)}<h2>{escape(label)}</h2>
          <p>{escape(summary)}</p>{button('Подробности на сайте клиники', ORIGINAL + item['url'], 'secondary')}</div>
          <aside class="detail-aside"><h2>Запись и цены</h2>{book()}{button('Посмотреть прайс', '/price/', 'secondary')}</aside>
         </div>{specific}</div>'''
        write(item['url'], layout(title, item['url'], summary, body))

team_path = '/team/'
team_content = f'''{intro('Ветеринарные врачи', label='Врачи')}
<div class="wrap page-body people-grid">{''.join(doctor_card(item) for item in team)}</div>'''
write(team_path, layout('Ветеринарные врачи', team_path, 'Ветеринарные врачи Смоленска и Новосельцев.', team_content))

price_path = '/price/'
price_groups = []
for index, group in enumerate(DATA['price']):
    rows = []
    for line in group['rows']:
        if 'note' in line:
            rows.append(f'<div class="price-note">{escape(line["note"])}</div>')
        else:
            rows.append(f'<div class="price-row" data-match><span>{escape(line["name"])}</span><strong>{escape(line["cost"])}</strong></div>')
    if rows:
        price_groups.append(f'<details class="price-group filter-group" {"open" if "Приемы" in group["title"] else ""}><summary>{escape(group["title"])}{icon("down")}</summary><div class="price-rows">{"".join(rows)}</div></details>')
price_content = f'''{intro('Цены на услуги', 'Прайс ветеринарного центра. Все суммы указаны в рублях.', label='Цены')}
 <div class="wrap page-body" data-filter-scope>
 <div class="notice">{icon('info')}<p>Цены справочные. Лекарства и расходные материалы обычно оплачиваются отдельно. Итоговую стоимость уточняйте в клинике.</p></div>
 {filter_field('Например, первичный приём или УЗИ', 'Найти цену на услугу')}
 <div class="price-list">{''.join(price_groups)}</div>
 <p class="source-note">{button('Прайс на сайте клиники', ORIGINAL + price_path, 'secondary')}</p></div>'''
write(price_path, layout('Цены на ветеринарные услуги', price_path, 'Прайс ветеринарного центра с поиском по услугам.', price_content))

contacts_path = '/contacts/'
contacts = f'''{intro('Контакты и запись', 'Выберите удобный филиал и свяжитесь с администратором.', label='Контакты')}
<div class="wrap page-body">{contact_cards()}
<section class="callout" id="zapis"><div><h2>Перезвоните мне</h2><p>Оставьте заявку на сайте клиники, чтобы администратор связался с вами и согласовал время.</p></div>{button('Открыть форму заявки', BOOK_URL, 'primary', 'calendar')}</section>
<details class="plain-details"><summary>Другие филиалы сети</summary><p>Адреса ветеринарных центров в России и Беларуси размещены на сайте сети.</p>{button('Посмотреть филиалы сети', ORIGINAL + contacts_path, 'secondary')}</details>
</div>'''
write(contacts_path, layout('Контакты и запись', contacts_path, 'Контакты ветеринарного центра в Смоленске и Новосельцах. Телефоны, часы работы, маршруты и запись.', contacts))

booking_title = 'Запись на приём'
booking_description = 'Позвоните в нужный филиал или оставьте заявку на обратный звонок.'
booking_page = f'''{intro(booking_title, booking_description)}
<div class="wrap page-body action-page">
  {booking_phones()}
  <div class="inline-actions">
    {button('Оставить заявку на сайте клиники', BOOK_URL, 'primary', 'calendar')}
    {button('Адреса филиалов', contacts_path, 'secondary')}
  </div>
</div>'''
write(BOOKING_PATH, layout(booking_title, BOOKING_PATH, booking_description, booking_page))

login_title = 'Вход в личный кабинет'
login_page = f'''{intro(login_title, label='Вход')}
<div class="wrap page-body action-page">
  <div class="login-panel">
    <p class="notice">{icon('info')}<span>Это демонстрационная страница. Вход пока недоступен.</span></p>
    <fieldset disabled aria-label="Данные для входа">
      <label>Электронная почта<input type="email" placeholder="name@example.com"></label>
      <label>Пароль<input type="password"></label>
      <button class="button button--primary" type="button">Войти</button>
    </fieldset>
  </div>
  <div class="inline-actions">
    {button('Записаться на приём', BOOKING_PATH, 'secondary')}
    {button('Связаться с клиникой', contacts_path, 'secondary')}
  </div>
</div>'''
write(LOGIN_PATH, layout(login_title, LOGIN_PATH, 'Демонстрационная страница входа в личный кабинет.', login_page))

documents_title = 'Документы клиники'
documents = (
    ('Политика конфиденциальности', ORIGINAL + '/policy/'),
    ('Пользовательское соглашение', ORIGINAL + '/agreement/'),
    ('Использование файлов cookie', ORIGINAL + '/aboutcookie/'),
    ('Публичный договор (PDF)', ORIGINAL + '/wp-content/uploads/folder2/06/%D0%9E%D1%84%D0%B5%D1%80%D1%82%D0%B0.pdf'),
)
documents_page = f'''{intro(documents_title)}
<div class="wrap page-body action-page">
  <ul class="document-list">
    {''.join(f'<li><a class="text-link" href="{href}">{title}</a></li>' for title, href in documents)}
  </ul>
</div>'''
write(DOCUMENTS_PATH, layout(documents_title, DOCUMENTS_PATH, 'Официальные документы ООО «ВетЭксперт».', documents_page))

about_path = '/about-us/'
about = f'''{intro('О ветеринарном центре', 'Ветеринарный центр доктора Алексея Александровича Базылевского.', label='О центре')}
<div class="wrap page-body"><div class="about-feature about-feature--plain">
<div class="about-feature__image">{picture(gallery[0], 'Врач с пациентом в ветеринарном центре', lazy=False)}</div>
<div class="about-feature__copy"><h2>Помощь на каждом этапе лечения</h2><p>В филиале «Смоленск» принимают круглосуточно. Здесь можно пройти первичный осмотр и диагностику, получить помощь узких специалистов и оставить питомца под наблюдением в стационаре.</p>{button('Познакомиться с врачами', team_path, 'secondary')}</div></div>
<section class="directory-group"><h2>Фотографии клиники</h2><div class="post-grid gallery">{''.join(picture(src, alt) for src, alt in zip(gallery[1:], ['Ультразвуковое обследование кошки', 'Стационар смоленского филиала', 'Холл смоленского филиала']))}</div></section>
{clinic_callout('Планируете визит?')}</div>'''
write(about_path, layout('О ветеринарном центре', about_path, 'О клинике, её специалистах и диагностике в смоленском филиале.', about))

def listing(kind, items, description, count):
    url = f'/{kind}/'
    title = SECTIONS[url]
    pages = [items[index:index+count] for index in range(0,len(items),count)]
    for index, entries in enumerate(pages, 1):
        page = url if index == 1 else f'{url}page/{index}/'
        links = ''.join(f'<a href="{url if n == 1 else f"{url}page/{n}/"}" {"aria-current=page" if n == index else ""}>{n}</a>' for n in range(1,len(pages)+1))
        pagination = f'<nav class="pagination" aria-label="Страницы раздела">{links}</nav>' if len(pages) > 1 else ''
        body = f'''{intro(title, description)}
        <div class="wrap page-body"><div class="post-grid">{''.join(post_card(item) for item in entries)}</div>{pagination}</div>'''
        write(page, layout(title if index == 1 else f'{title}, страница {index}', page, description, body))
    for item in items:
        if not item['url'].startswith(url):
            continue
        date = f'<p class="post-date">{escape(item["date"])}</p>' if item.get('date') else ''
        body = f'''{intro(item['title'], '', url, title)}
        <div class="wrap page-body post-detail">{date}{picture(cover_image(item), '', lazy=False)}
         {button('Читать публикацию на сайте клиники', item['source'], 'primary')}
         {button(f'Вернуться в раздел «{title}»', url, 'secondary')}</div>'''
        write(item['url'], layout(item['title'], item['url'], description, body))

listing('stock', stock, 'Объявления, события и предложения ветеринарного центра.', 20)
listing('news', news, 'Материалы ветеринарного центра об уходе за питомцами.', 20)

reviews_path = '/otzyvy/'
review_cards = []
for item in DATA['reviews']:
    stars = item['stars']
    rating = f'<div class="review-stars" aria-label="{stars} из 5">{icon("star") * stars}</div>' if 0 < stars <= 5 else ''
    review_cards.append(f'''<article class="review-card">{rating}
    <h2>{escape(item['title'])}</h2><p>{escape(item['name'])}{f' · {item["date"]}' if item['date'] else ''}</p>
    <a class="text-link" href="{escape(item['url'])}">Читать отзыв</a></article>''')
reviews = f'''{intro('Отзывы о клинике', 'Отзывы владельцев питомцев, опубликованные ветеринарным центром.')}
<div class="wrap page-body">
<div class="inline-actions">{button('Оставить отзыв на сайте клиники', ORIGINAL + reviews_path, 'primary')}</div>
<div class="post-grid review-grid">{''.join(review_cards)}</div></div>'''
write(reviews_path, layout('Отзывы о клинике', reviews_path, 'Отзывы владельцев питомцев и форма отправки отзыва.', reviews))

search_path = '/search/'
search_page = f'''{intro('Поиск по сайту', 'Найдите нужную услугу, врача или раздел.')}
<div class="wrap page-body search-page"><label class="search-field">{icon('search')}<span class="sr-only">Поисковый запрос</span><input type="search" placeholder="Например, стоматология" data-site-search></label><div class="search-results" aria-live="polite"></div><noscript><p>Для поиска включите JavaScript или воспользуйтесь каталогом <a href="/services/">услуг</a>.</p></noscript></div>'''
write(search_path, layout('Поиск', search_path, 'Поиск по услугам, врачам и разделам.', search_page))

search_index = [{'title': title, 'url': url, 'kind': 'Раздел'} for url, title in SECTIONS.items()]
search_index.extend([
    {'title': booking_title, 'url': BOOKING_PATH, 'kind': 'Раздел'},
    {'title': documents_title, 'url': DOCUMENTS_PATH, 'kind': 'Раздел'},
])
for records, kind in [(services, 'Услуга'), (team, 'Врач'), (stock, 'Новости и акции'), (news, 'Статья')]:
    for record in records:
        url = f'{team_path}#{doctor_anchor(record)}' if kind == 'Врач' else record['url']
        search_index.append({'title': record['title'], 'url': url, 'kind': kind, 'keywords': record.get('role', '')})
(DIST / 'assets' / 'search.json').write_text(json.dumps(search_index, ensure_ascii=False), encoding='utf-8')

missing = f'''{intro('Страница не найдена', 'Воспользуйтесь поиском или вернитесь на главную.')}
<div class="wrap page-body inline-actions">{button('На главную', '/', 'primary')}{button('Поиск по сайту', '/search/', 'secondary', 'search')}</div>'''
(DIST / '404.html').write_text(layout('Страница не найдена', '', '', missing), encoding='utf-8')
print(f'Created {len(list(DIST.rglob("index.html")))} pages.')
