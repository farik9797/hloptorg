#!/usr/bin/env python3
"""Генератор страниц магазина из data/catalog.json: каталог, категории, товары, корзина, доставка, контакты.
Запуск: python3 build.py  (главная index.html правится вручную)."""
import json, html, os, re, shutil
from urllib.parse import quote
# версия ассетов против кеша браузера: меняется при каждой правке site.css / shop.js / popup.js
import hashlib
ASSET_V = hashlib.md5(b"".join(open(f"assets/{n}", "rb").read() for n in ("site.css", "shop.js", "popup.js"))).hexdigest()[:8]

D = json.load(open('data/catalog.json', encoding='utf-8'))
CATS = {c['id']: c for c in D['cats']}
PRODS = D['products']
PHONE, PHONE_T = '+7 (771) 510-50-26', '+77715105026'
EMAIL = 'kazstroitex@list.ru'
ADDR = 'г. Алматы, мкр. Сайран, д. 14, офис 203'
e = html.escape

def top(cid):
    while CATS[cid]['parent']: cid = CATS[cid]['parent']
    return cid

def tree_ids(cid):  # категория + все её потомки
    out = {cid}
    for c in D['cats']:
        if c['parent'] in out: out |= tree_ids(c['id'])
    return out

def price(n): return f'{n:,}'.replace(',', ' ') + ' ₸'

IMG_V = '3'  # 10.12.2026: водяной знак kht.kz снят со всех фото — версия против кеша
def img(p, root): return f'{root}img/p/{p["imgs"][0]}.webp?v={IMG_V}' if p['imgs'] else ''

for p in PRODS:
    p['all_cats'] = sorted({x for c in p['cats'] for x in (c, top(c))})
TOPS = [c for c in D['cats'] if c['parent'] == 0]
for c in TOPS:
    ids = tree_ids(c['id'])
    c['items'] = [p for p in PRODS if ids & set(p['cats'])]
TOPS = sorted([c for c in TOPS if c['items']], key=lambda c: -len(c['items']))

# ---------- общие куски ----------
def head(title, desc, root, extra=''):
    return f'''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<link rel="icon" href="{root}favicon.ico" sizes="any">
<link rel="icon" type="image/png" href="{root}img/favicon.png">
<link rel="apple-touch-icon" href="{root}img/apple-touch-icon.png">
<meta name="description" content="{e(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/lenis@1.3.30/dist/lenis.css">
<link rel="stylesheet" href="{root}assets/site.css?v={ASSET_V}">
<script src="https://cdn.tailwindcss.com"></script>
<script src="{root}assets/tw.js"></script>
{extra}</head>
<body class="page font-sans text-ink bg-sand">
'''

def nav_links(root):
    # разделы и порядок — по брифу клиента; корзина — иконкой в шапке
    return [('Главная', root or './'), ('О компании', f'{root}o-kompanii/'), ('Каталог', f'{root}catalog/'),
            ('Решения для бизнеса', f'{root}partneram/'), ('Производство', f'{root}proizvodstvo/'),
            ('Оплата и доставка', f'{root}dostavka/'), ('Контакты', f'{root}kontakty/')]

def search_box(root):
    # поиск по сайту = поиск по каталогу: форма уходит на /catalog/?q=, там shop.js подставляет запрос
    return f'''<details class="relative ml-auto md:ml-0">
      <summary class="flex h-10 w-10 shrink-0 cursor-pointer list-none items-center justify-center rounded-full border border-white/30 hover:bg-white/10 transition-colors [&::-webkit-details-marker]:hidden" aria-label="Поиск по сайту"><i data-lucide="search" class="h-[18px] w-[18px]"></i></summary>
      <form action="{root}catalog/" class="fixed inset-x-4 top-[78px] z-40 flex gap-2 sm:absolute sm:inset-x-auto sm:right-0 sm:top-12 sm:w-[340px] rounded-2xl bg-white p-2 text-ink shadow-2xl" role="search">
        <label class="flex-1"><span class="sr-only">Что найти</span><input name="q" type="search" required class="field" placeholder="Одеяло, полотенце, бязь…"></label>
        <button class="cursor-pointer rounded-xl bg-pine-700 px-4 text-[13px] font-bold text-white hover:bg-leaf">Найти</button>
      </form>
    </details>'''

def header(root, active=''):
    links = ''.join(f'<a href="{u}" class="{"text-white" if t == active else "text-white/85"} hover:text-white transition-colors">{t}</a>' for t, u in nav_links(root))
    mob = ''.join(f'<a href="{u}" class="rounded-lg px-4 py-3 hover:bg-white/10">{t}</a>' for t, u in nav_links(root))
    return f'''<header class="relative z-30 bg-pine-900 text-white">
  <div class="mx-auto flex max-w-[1200px] items-center gap-4 px-6 py-4 lg:gap-5 lg:px-12 xl:gap-4 xl:px-6">
    <a href="{root}" class="flex shrink-0 items-center gap-2.5" aria-label="KAZSTROITEX — на главную">
      <img src="{root}img/logo-light.png?v=2" alt="KazStroiTex — KAZSTROITEX INDUSTRIAL GROUP" width="841" height="240" class="h-10 w-auto">
    </a>
    <nav class="hidden items-center gap-4 whitespace-nowrap text-[13px] font-semibold xl:flex">{links}</nav>
    <a href="tel:{PHONE_T}" title="{PHONE}" aria-label="Позвонить: {PHONE}" class="ml-auto hidden items-center gap-2 whitespace-nowrap text-[13px] font-semibold hover:text-white/75 transition-colors md:flex"><i data-lucide="phone" class="h-4 w-4"></i><span class="xl:sr-only">{PHONE}</span></a>
    <a href="{root}kontakty/" data-popup="call" class="hidden whitespace-nowrap rounded-full bg-white px-5 py-2.5 text-[12px] font-bold text-ink hover:bg-sand transition-colors lg:inline-block">Обратный звонок</a>
    {search_box(root)}
    <a href="{root}cart/" class="relative flex h-10 w-10 shrink-0 items-center justify-center rounded-full border border-white/30 hover:bg-white/10 transition-colors" aria-label="Корзина">
      <i data-lucide="shopping-bag" class="h-[18px] w-[18px]"></i>
      <span data-cart-count hidden class="absolute -right-1 -top-1 min-w-[18px] rounded-full bg-leaf px-1 text-center text-[10px] font-bold leading-[18px]">0</span>
    </a>
    <details class="group xl:hidden">
      <summary class="flex h-10 w-10 shrink-0 cursor-pointer list-none items-center justify-center rounded-full border border-white/30 hover:bg-white/10 transition-colors [&::-webkit-details-marker]:hidden" aria-label="Меню">
        <i data-lucide="menu" class="h-5 w-5 group-open:hidden"></i><i data-lucide="x" class="hidden h-5 w-5 group-open:block"></i>
      </summary>
      <nav class="absolute inset-x-4 top-[76px] flex flex-col rounded-2xl bg-pine-900/95 p-3 text-[15px] font-semibold shadow-2xl backdrop-blur" onclick="if(event.target.closest('a'))this.parentElement.open=false">
        {mob}
        <a href="tel:{PHONE_T}" class="mt-2 flex items-center gap-2 border-t border-white/10 px-4 py-3"><i data-lucide="phone" class="h-4 w-4"></i>{PHONE}</a>
        <a href="{root}kontakty/" data-popup="call" class="mx-1 mb-1 rounded-full bg-white px-5 py-3 text-center text-[13px] font-bold text-ink">Обратный звонок</a>
      </nav>
    </details>
  </div>
</header>
'''

def footer(root):
    links = ''.join(f'<a href="{u}" class="hover:text-white/70 transition-colors">{t}</a>' for t, u in nav_links(root))
    return f'''<footer class="bg-pine-900 text-white">
  <div class="mx-auto max-w-[1200px] px-6 lg:px-10">
    <div class="flex flex-wrap items-center gap-x-10 gap-y-6 py-7 xl:flex-nowrap xl:gap-x-8">
      <a href="{root}" class="flex items-center gap-2.5" aria-label="KAZSTROITEX — на главную">
        <img src="{root}img/logo-light.png?v=2" alt="KazStroiTex — KAZSTROITEX INDUSTRIAL GROUP" width="841" height="240" class="h-10 w-auto">
      </a>
      <nav class="flex flex-wrap gap-x-6 gap-y-3 text-[12px] font-semibold xl:shrink-0 xl:flex-nowrap xl:gap-x-5 xl:whitespace-nowrap">{links}</nav>
      <div class="xl:ml-auto text-[12px] xl:text-right xl:whitespace-nowrap">
        <a href="tel:{PHONE_T}" class="inline-flex items-center gap-2 font-semibold hover:text-white/75 transition-colors"><i data-lucide="phone" class="h-4 w-4"></i>{PHONE}</a>
        <p class="mt-1.5 text-[11px] text-white/75">{ADDR}</p>
      </div>
    </div>
    <div class="flex flex-wrap justify-between gap-x-24 gap-y-2 border-t border-white/10 py-5 text-[11px] text-white/60">
      <span>© 2026 KAZSTROITEX INDUSTRIAL GROUP. Все права защищены.</span>
      <a href="#" class="hover:text-white transition-colors">Политика конфиденциальности</a>
    </div>
  </div>
</footer>
'''

def scripts(root, products_js=False):
    pj = f'<script src="{root}assets/products.js"></script>\n' if products_js else ''
    return f'''<script>window.ROOT = '{root}';</script>
{pj}<script src="https://unpkg.com/lucide@latest/dist/umd/lucide.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/lenis@1.3.30/dist/lenis.min.js"></script>
<script src="{root}assets/shop.js?v={ASSET_V}"></script>
<script src="{root}assets/popup.js?v={ASSET_V}"></script>
</body>
</html>
'''

def crumbs(root, items):
    parts = [f'<a href="{root}" class="hover:text-leaf transition-colors">Главная</a>']
    for t, u in items:
        parts.append(f'<a href="{u}" class="hover:text-leaf transition-colors">{e(t)}</a>' if u else f'<span class="text-ink/50">{e(t)}</span>')
    return '<nav aria-label="Хлебные крошки" class="flex flex-wrap items-center gap-2 text-[12px] text-ink/70">' + '<span class="text-ink/30">/</span>'.join(parts) + '</nav>'

def card(p, root, i=0):
    cat = CATS[top(p['cats'][0])]['name'] if p['cats'] else ''
    pic = (f'<img src="{img(p, root)}" alt="{e(p["name"])}" loading="lazy" class="h-full w-full object-cover">' if p['imgs']
           else '<span class="flex h-full items-center justify-center text-[12px] text-ink/40">Фото скоро</span>')
    return f'''<article class="p-card reveal group flex flex-col overflow-hidden rounded-2xl bg-white" data-name="{e(p['name'].lower())}" data-price="{p['price']}" data-cats="{' '.join(map(str, p['all_cats']))}" data-order="{i}" data-id="{p['id']}">
  <a href="{root}product/{p['slug']}/" class="block aspect-[4/3] overflow-hidden bg-sand-200">{pic}</a>
  <div class="flex flex-1 flex-col border-t border-ink/5 p-4">
    <p class="line-clamp-1 text-[11px] font-semibold text-leaf">{e(cat) or "&nbsp;"}</p>
    <h3 class="mt-1 line-clamp-2 min-h-[2.6em] text-[14px] font-semibold leading-snug"><a href="{root}product/{p['slug']}/" class="hover:text-leaf transition-colors">{e(p['name'])}</a></h3>
    <div class="mt-auto flex items-center justify-between gap-2 pt-3">
      <b class="text-[16px]">{price(p['price'])}</b>
      <button type="button" data-add="{p['id']}" class="btn-lift flex h-10 w-10 cursor-pointer items-center justify-center rounded-full bg-pine-700 text-white hover:bg-leaf" aria-label="В корзину: {e(p['name'])}"><i data-lucide="shopping-bag" class="h-4 w-4"></i></button>
    </div>
  </div>
</article>'''

def write(path, s):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    open(path, 'w', encoding='utf-8').write(s)

# ---------- каталог и категории ----------
def catalog_page(root, cat=None):
    items = cat['items'] if cat else PRODS
    title = cat['name'] if cat else 'Каталог товаров'
    side = ''.join(
        f'<a href="{root}catalog/{c["slug"]}/" class="flex items-center justify-between gap-3 whitespace-nowrap rounded-lg px-3 py-2 text-[13px] transition-colors lg:whitespace-normal {"bg-pine-700 text-white" if cat and c["id"] == cat["id"] else "hover:bg-white"}">'
        f'<span>{e(c["name"])}</span><span class="text-[11px] opacity-60">{len(c["items"])}</span></a>' for c in TOPS)
    all_link = f'<a href="{root}catalog/" class="flex items-center justify-between gap-3 whitespace-nowrap rounded-lg px-3 py-2 text-[13px] font-semibold transition-colors {"hover:bg-white" if cat else "bg-pine-700 text-white"}"><span>Все товары</span><span class="text-[11px] opacity-60">{len(PRODS)}</span></a>'
    chips = ''
    if cat:
        subs = [c for c in D['cats'] if c['parent'] == cat['id'] and any(c['id'] in p['all_cats'] or tree_ids(c['id']) & set(p['cats']) for p in items)]
        if subs:
            # для подкатегорий в data-cats нужны их id и id потомков
            for p in items:
                p['all_cats'] = sorted(set(p['all_cats']) | {s['id'] for s in subs if tree_ids(s['id']) & set(p['cats'])})
            btn = 'cursor-pointer whitespace-nowrap rounded-full border border-ink/15 px-4 py-2 text-[12px] font-semibold transition-colors hover:border-leaf aria-pressed:border-pine-700 aria-pressed:bg-pine-700 aria-pressed:text-white'
            chips = '<div class="no-scrollbar -mx-6 mb-5 flex gap-2 overflow-x-auto px-6 sm:mx-0 sm:flex-wrap sm:px-0">' + \
                f'<button type="button" data-chip="all" aria-pressed="true" class="{btn}">Все</button>' + \
                ''.join(f'<button type="button" data-chip="{s["id"]}" aria-pressed="false" class="{btn}">{e(s["name"])}</button>' for s in subs) + '</div>'
    grid = '\n'.join(card(p, root, i) for i, p in enumerate(items))
    offer_btn = f'<a href="{root}partneram/#zayavka" data-popup="offer" class="btn-lift inline-flex items-center gap-2 rounded-full bg-pine-700 px-5 py-2.5 text-[13px] font-bold text-white hover:bg-leaf">Получить предложение <i data-lucide="arrow-right" class="h-4 w-4"></i></a>' if cat else ''
    desc = (f'{title} от производителя KAZSTROITEX в Алматы: {len(items)} товаров с ценами. Доставка по Казахстану.')
    return head(f'{title} — купить в Алматы | KAZSTROITEX', desc, root) + header(root, 'Каталог') + f'''
<main class="mx-auto max-w-[1200px] px-6 pb-16 pt-8 lg:px-12">
  {crumbs(root, [('Каталог', f'{root}catalog/' if cat else None)] + ([(title, None)] if cat else []))}
  <div class="mt-4 flex flex-wrap items-end justify-between gap-4">
    <h1 class="text-[32px] font-bold leading-[1.1] tracking-tight sm:text-[44px]">{e(title)}</h1>
    <div class="flex flex-wrap items-center gap-4">
      <p class="text-[13px] text-ink/60">Найдено: <b data-count class="text-ink">{len(items)}</b></p>
      {offer_btn}
    </div>
  </div>
  <div class="mt-6 grid gap-8 lg:grid-cols-[250px_1fr]">
    <aside class="min-w-0">
      <p class="mb-2 hidden text-[12px] font-semibold uppercase tracking-wide text-ink/50 lg:block">Категории</p>
      <div class="no-scrollbar -mx-6 flex gap-1 overflow-x-auto px-6 lg:mx-0 lg:flex-col lg:px-0">{all_link}{side}</div>
    </aside>
    <div class="min-w-0">
      {chips}
      <div class="mb-5 flex flex-col gap-3 sm:flex-row">
        <label class="relative flex-1"><span class="sr-only">Поиск по каталогу</span>
          <i data-lucide="search" class="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-ink/40"></i>
          <input data-search type="search" class="field !pl-10" placeholder="Поиск: одеяло, полотенце, бязь…"></label>
        <label class="relative"><span class="sr-only">Сортировка</span>
          <i data-lucide="chevron-down" class="pointer-events-none absolute right-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-ink/50"></i>
          <select data-sort class="field cursor-pointer appearance-none !pr-10 sm:w-56"><option value="order">По умолчанию</option><option value="new">Сначала новые</option><option value="asc">Сначала дешевле</option><option value="desc">Сначала дороже</option><option value="name">По названию</option></select></label>
      </div>
      <fieldset class="-mt-2 mb-5 flex flex-wrap items-center gap-2 text-[13px]">
        <legend class="sr-only">Цена</legend>
        <span class="text-ink/60">Цена, ₸:</span>
        <label><span class="sr-only">Цена от</span><input data-price-min type="number" inputmode="numeric" min="0" step="100" class="field !w-28 !py-2" placeholder="от"></label>
        <span class="text-ink/40">—</span>
        <label><span class="sr-only">Цена до</span><input data-price-max type="number" inputmode="numeric" min="0" step="100" class="field !w-28 !py-2" placeholder="до"></label>
        <button type="button" data-price-reset hidden class="cursor-pointer px-2 py-2 font-semibold text-leaf hover:underline">Сбросить</button>
      </fieldset>
      <h2 class="sr-only">Товары</h2>
      <div data-grid class="grid grid-cols-2 gap-3 md:grid-cols-3 lg:gap-4 min-[1600px]:grid-cols-4">
{grid}
      </div>
      <nav data-pager aria-label="Страницы каталога" class="mt-8 flex flex-wrap items-center justify-center gap-1.5"></nav>
      <p data-empty hidden class="rounded-2xl bg-white p-10 text-center text-[14px] text-ink/60">Ничего не нашлось. Попробуйте другой запрос или позвоните: <a href="tel:{PHONE_T}" class="font-semibold text-leaf">{PHONE}</a></p>
    </div>
  </div>
</main>
''' + footer(root) + scripts(root)

# ---------- страница товара ----------
def product_page(p):
    root = '../../'
    tc = CATS[top(p['cats'][0])] if p['cats'] else None
    tc_full = next((c for c in TOPS if tc and c['id'] == tc['id']), None)
    crumb = [('Каталог', f'{root}catalog/')] + ([(tc['name'], f'{root}catalog/{tc["slug"]}/')] if tc else []) + [(p['name'], None)]
    imgs = [f'{root}img/p/{i}.webp?v={IMG_V}' for i in p['imgs']]
    main_img = (f'<img id="main-img" src="{imgs[0]}" alt="{e(p["name"])}" class="h-full w-full object-contain p-6">' if imgs
                else '<span class="flex h-full items-center justify-center text-[13px] text-ink/40">Фото скоро</span>')
    thumbs = ''.join(f'<button type="button" onclick="document.getElementById(\'main-img\').src=\'{u}\'" class="h-20 w-20 cursor-pointer overflow-hidden rounded-xl border border-ink/10 bg-white hover:border-leaf transition-colors" aria-label="Фото {n + 1}"><img src="{u}" alt="" class="h-full w-full object-contain p-1.5"></button>' for n, u in enumerate(imgs)) if len(imgs) > 1 else ''
    related = [q for q in (tc_full['items'] if tc_full else []) if q['id'] != p['id']][:4]
    rel = ''
    if related:
        rel = f'''<section class="mt-16"><div class="flex items-end justify-between gap-4"><h2 class="text-[24px] font-bold tracking-tight">Похожие товары</h2>
        <a href="{root}catalog/{tc['slug']}/" class="link-arrow inline-flex items-center gap-2 text-[13px] font-bold text-pine hover:text-leaf transition-colors">Все {len(tc_full['items'])} <i data-lucide="arrow-right" class="h-4 w-4"></i></a></div>
        <div class="mt-5 grid grid-cols-2 gap-3 md:grid-cols-4 lg:gap-4">{''.join(card(q, root) for q in related)}</div></section>'''
    desc_html = rebrand(p['desc'] or p['short'])
    ld = {'@context': 'https://schema.org', '@type': 'Product', 'name': p['name'],
          'image': [f'https://farik9797.github.io/hloptorg/img/p/{i}.webp' for i in p['imgs']],
          'brand': {'@type': 'Brand', 'name': 'KAZSTROITEX'},
          'offers': {'@type': 'Offer', 'price': p['price'], 'priceCurrency': 'KZT',
                     'availability': 'https://schema.org/' + ('InStock' if p['in_stock'] else 'OutOfStock')}}
    meta = f'{p["name"]} — {price(p["price"]).replace(chr(160), " ")}. Купить у производителя KAZSTROITEX в Алматы, доставка по Казахстану.'
    perks = [('truck', 'Доставка по Казахстану', 'Транспортной компанией или курьером'),
             ('store', 'Самовывоз в Алматы', 'Пн–Пт 9:00–18:00, мкр. Сайран, 14'),
             ('landmark', 'Безналичный расчёт', 'Для юрлиц и ИП, физлицам — через менеджера')]
    perks_html = ''.join(f'<li class="flex gap-3"><span class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border border-ink/15 text-leaf"><i data-lucide="{ic}" class="h-[18px] w-[18px] stroke-[1.5]"></i></span><span><b class="block text-[13px]">{t}</b><span class="text-[12px] text-ink/60">{s}</span></span></li>' for ic, t, s in perks)
    return head(f'{p["name"]} — купить в Алматы | KAZSTROITEX', meta, root,
                f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n') + header(root, 'Каталог') + f'''
<main class="mx-auto max-w-[1200px] px-6 pb-16 pt-8 lg:px-12">
  {crumbs(root, crumb)}
  <div class="mt-6 grid gap-8 lg:grid-cols-[1.05fr_1fr] lg:gap-12">
    <div>
      <div class="aspect-square overflow-hidden rounded-2xl bg-white">{main_img}</div>
      {f'<div class="mt-3 flex flex-wrap gap-2">{thumbs}</div>' if thumbs else ''}
    </div>
    <div>
      {f'<a href="{root}catalog/{tc["slug"]}/" class="text-[12px] font-semibold text-leaf hover:underline">{e(tc["name"])}</a>' if tc else ''}
      <h1 class="mt-2 text-[28px] font-bold leading-[1.15] tracking-tight sm:text-[36px]">{e(p['name'])}</h1>
      <p class="mt-3 flex items-center gap-2 text-[13px] {'text-leaf' if p['in_stock'] else 'text-ink/50'}"><span class="h-2 w-2 rounded-full {'bg-leaf' if p['in_stock'] else 'bg-ink/30'}"></span>{'В наличии' if p['in_stock'] else 'Под заказ'}</p>
      <p class="mt-6 text-[32px] font-extrabold tracking-tight">{price(p['price'])}</p>
      <div class="mt-6 flex flex-wrap items-center gap-3">
        <div class="flex items-center rounded-full border border-ink/15 bg-white">
          <button type="button" data-step="-1" class="h-12 w-12 cursor-pointer rounded-full text-[18px] hover:bg-sand-200" aria-label="Меньше">−</button>
          <label><span class="sr-only">Количество</span><input data-qty type="number" min="1" value="1" class="w-12 bg-transparent text-center text-[15px] font-semibold outline-none [appearance:textfield] [&::-webkit-inner-spin-button]:appearance-none"></label>
          <button type="button" data-step="1" class="h-12 w-12 cursor-pointer rounded-full text-[18px] hover:bg-sand-200" aria-label="Больше">+</button>
        </div>
        <button type="button" data-add="{p['id']}" data-with-qty class="btn-lift link-arrow inline-flex h-12 cursor-pointer items-center gap-2 rounded-full bg-pine-700 px-7 text-[14px] font-bold text-white hover:bg-leaf"><i data-lucide="shopping-bag" class="h-4 w-4"></i>В корзину</button>
        <a href="tel:{PHONE_T}" class="btn-lift inline-flex h-12 items-center gap-2 rounded-full border border-ink/20 px-6 text-[14px] font-bold hover:border-leaf hover:text-leaf"><i data-lucide="phone" class="h-4 w-4"></i>Заказать по телефону</a>
      </div>
      <button type="button" data-popup="price" class="link-arrow mt-4 inline-flex cursor-pointer items-center gap-2 text-[13px] font-bold text-pine hover:text-leaf transition-colors"><i data-lucide="file-text" class="h-4 w-4"></i>Запросить оптовый прайс <i data-lucide="arrow-right" class="h-4 w-4"></i></button>
      <div class="mt-5 flex flex-wrap items-center gap-2 text-[12px] text-ink/60">Поделиться:
        <a href="#" data-share="wa" target="_blank" rel="noopener" aria-label="Отправить в WhatsApp" class="flex h-9 w-9 items-center justify-center rounded-full border border-ink/15 bg-white hover:border-leaf"><img src="https://cdn.simpleicons.org/whatsapp/0f6e56" alt="" class="h-4 w-4"></a>
        <a href="#" data-share="tg" target="_blank" rel="noopener" aria-label="Отправить в Telegram" class="flex h-9 w-9 items-center justify-center rounded-full border border-ink/15 bg-white hover:border-leaf"><img src="https://cdn.simpleicons.org/telegram/0f6e56" alt="" class="h-4 w-4"></a>
        <button type="button" data-share="copy" class="inline-flex h-9 cursor-pointer items-center gap-1.5 rounded-full border border-ink/15 bg-white px-3 font-semibold text-ink hover:border-leaf"><i data-lucide="link" class="h-4 w-4 text-leaf"></i><span>Скопировать ссылку</span></button>
      </div>
      <ul class="mt-8 grid gap-4 rounded-2xl bg-white p-5">{perks_html}</ul>
    </div>
  </div>
  {f'<section class="mt-12 max-w-[760px]"><h2 class="text-[22px] font-bold tracking-tight">Описание</h2><div class="prose-shop mt-4 text-[14px] leading-relaxed text-ink/85">{desc_html}</div></section>' if desc_html else ''}
  <section class="mt-12 max-w-[760px]">
    <h2 class="text-[22px] font-bold tracking-tight">Отзывы</h2>
    <p class="mt-3 text-[14px] leading-relaxed text-ink/75">Отзывов об этом товаре пока нет. Если вы его покупали, напишите, как он вам: размер, ткань, как держится после стирок.</p>
    <button type="button" data-popup="review" data-item="{e(p['name'])}" class="btn-lift mt-5 inline-flex cursor-pointer items-center gap-2 rounded-full border border-ink/15 bg-white px-5 py-3 text-[13px] font-bold hover:border-leaf transition-colors"><i data-lucide="message-square-plus" class="h-4 w-4 text-leaf"></i>Оставить отзыв</button>
  </section>
  {rel}
</main>
''' + footer(root) + scripts(root)

# ---------- корзина ----------
def cart_page():
    root = '../'
    return head('Корзина | KAZSTROITEX', 'Корзина интернет-магазина KAZSTROITEX.', root, '<meta name="robots" content="noindex">\n') + header(root) + f'''
<main class="mx-auto max-w-[1200px] px-6 pb-16 pt-8 lg:px-12">
  {crumbs(root, [('Корзина', None)])}
  <h1 class="mt-4 text-[32px] font-bold leading-[1.1] tracking-tight sm:text-[44px]">Корзина</h1>
  <div data-cart-empty hidden class="mt-6 rounded-2xl bg-white p-10 text-center">
    <i data-lucide="shopping-bag" class="mx-auto h-10 w-10 stroke-[1.3] text-ink/30"></i>
    <p class="mt-4 text-[15px] font-semibold">В корзине пока пусто</p>
    <a href="{root}catalog/" class="btn-lift link-arrow mt-5 inline-flex items-center gap-2 rounded-full bg-pine-700 px-6 py-3 text-[13px] font-bold text-white hover:bg-leaf">Перейти в каталог <i data-lucide="arrow-right" class="h-4 w-4"></i></a>
  </div>
  <div data-cart-full hidden class="mt-6 grid items-start gap-6 lg:grid-cols-[1fr_380px]">
    <ul data-cart class="min-w-0 divide-y divide-ink/10 rounded-2xl bg-white px-4 sm:px-5"></ul>
    <aside class="h-fit rounded-2xl bg-white p-5 lg:sticky lg:top-6">
      <div class="flex items-baseline justify-between"><span class="text-[14px] text-ink/70">Итого</span><b data-total class="text-[26px] tracking-tight">0 ₸</b></div>
      <p class="mt-1 text-[12px] text-ink/50">Доставка рассчитывается отдельно</p>
      <form data-order class="mt-5 space-y-2.5">
        <label class="block"><span class="sr-only">Имя</span><input name="name" class="field" placeholder="Ваше имя" autocomplete="name" required></label>
        <label class="block"><span class="sr-only">Телефон</span><input name="phone" type="tel" class="field" placeholder="Телефон" autocomplete="tel" required></label>
        <label class="block"><span class="sr-only">Комментарий</span><textarea name="comment" rows="3" class="field resize-none" placeholder="Комментарий: адрес, реквизиты, сроки"></textarea></label>
        <button class="btn-lift link-arrow flex w-full cursor-pointer items-center justify-center gap-2 rounded-lg bg-pine-700 py-3.5 text-[14px] font-bold text-white hover:bg-leaf">Оформить заявку <i data-lucide="arrow-right" class="h-4 w-4"></i></button>
        <p data-order-ok hidden class="text-center text-[12px] text-leaf">Откроется почта с готовым письмом. Если не открылась — позвоните: <a href="tel:{PHONE_T}" class="font-semibold underline">{PHONE}</a></p>
      </form>
    </aside>
  </div>
</main>
''' + footer(root) + scripts(root, products_js=True)

# ---------- доставка и контакты (тексты с действующего сайта) ----------
def info_page(slug, title, desc, body):
    root = '../'
    return head(f'{title} | KAZSTROITEX', desc, root) + header(root, title) + f'''
<main class="mx-auto max-w-[1200px] px-6 pb-16 pt-8 lg:px-12">
  {crumbs(root, [(title, None)])}
  <h1 class="mt-4 text-[32px] font-bold leading-[1.1] tracking-tight sm:text-[44px]">{e(title)}</h1>
  {body}
</main>
''' + footer(root) + scripts(root)

def tile(ic, t, s, h='h3'):
    return f'<div class="reveal flex gap-4 rounded-2xl bg-white p-5 md:block md:p-6"><span class="flex h-11 w-11 shrink-0 items-center justify-center rounded-full border border-ink/15 text-leaf"><i data-lucide="{ic}" class="h-5 w-5 stroke-[1.5]"></i></span><div><{h} class="text-[16px] font-bold md:mt-4">{t}</{h}><p class="mt-1.5 text-[13px] leading-relaxed text-ink/75 md:mt-2">{s}</p></div></div>'

def point(ic, t, s):
    # пункт без карточки: линия сверху, иконка в строку с заголовком
    return f'<div class="reveal border-t border-ink/15 pt-5"><div class="flex items-center gap-3"><i data-lucide="{ic}" class="h-5 w-5 shrink-0 stroke-[1.5] text-leaf"></i><h3 class="text-[16px] font-bold">{t}</h3></div><p class="mt-2 text-[14px] leading-relaxed text-ink/75">{s}</p></div>'

def row(ic, t, s):
    # строка внутри общей белой панели: на компьютере колонки через вертикальную линию
    return f'<div class="reveal flex gap-4 border-t border-ink/10 p-6 first:border-t-0 lg:block lg:border-l lg:border-t-0 lg:first:border-l-0"><i data-lucide="{ic}" class="mt-0.5 h-5 w-5 shrink-0 stroke-[1.5] text-leaf"></i><div><h3 class="text-[16px] font-bold lg:mt-4">{t}</h3><p class="mt-1.5 text-[13px] leading-relaxed text-ink/75">{s}</p></div></div>'

def prod(img, t, s):
    return f'<div class="reveal flex overflow-hidden rounded-2xl bg-white sm:block"><img src="../img/{img}" alt="" loading="lazy" class="w-28 shrink-0 object-cover sm:aspect-[4/3] sm:w-full"><div class="p-4 sm:p-5"><h3 class="text-[16px] font-bold">{t}</h3><p class="mt-1.5 text-[13px] leading-relaxed text-ink/75">{s}</p></div></div>'

DOSTAVKA = f'''
  <p class="mt-4 max-w-[640px] rounded-xl bg-leaf/10 px-5 py-4 text-[14px] font-semibold text-pine">Бесплатная доставка по Алматы (ТК и курьер) — для оптовых покупателей.</p>
  <div class="mt-10 grid gap-6 lg:grid-cols-[1.5fr_1fr]">
    <section>
      <h2 class="text-[22px] font-bold tracking-tight">Способы доставки</h2>
      <p class="mt-2 text-[14px] text-ink/70">Доставляем по всему Казахстану.</p>
      <div class="mt-5 divide-y divide-ink/10 rounded-2xl bg-white">
        {''.join(f'<div class="reveal flex gap-4 p-6"><i data-lucide="{ic}" class="mt-0.5 h-5 w-5 shrink-0 stroke-[1.5] text-leaf"></i><div><h3 class="text-[16px] font-bold">{t}</h3><p class="mt-1.5 text-[13px] leading-relaxed text-ink/75">{s}</p></div></div>' for ic, t, s in [
          ('truck', 'Транспортной компанией', 'Любая транспортная компания на выбор заказчика. Стоимость — по прейскуранту транспортной компании.'),
          ('store', 'Самовывоз', 'С понедельника по пятницу, с 9:00 до 18:00. Пожалуйста, предупредите по телефону за полчаса до приезда.'),
          ('map-pin', 'Курьером', 'По адресу из заявки. Перед приездом сотрудник предупредит звонком.')])}
      </div>
    </section>
    <section class="reveal flex flex-col rounded-2xl bg-pine-700 p-6 text-white sm:p-8 lg:mt-[76px]">
      <i data-lucide="landmark" class="h-6 w-6 stroke-[1.5] text-white/80"></i>
      <h2 class="mt-4 text-[22px] font-bold tracking-tight">Оплата по безналу</h2>
      <p class="mt-2 text-[14px] leading-relaxed text-white/80">Компания принимает оплату только по безналичному расчёту. Условия для физических лиц уточняйте у менеджера.</p>
      <p class="mt-6 border-t border-white/15 pt-6 text-[16px] font-bold lg:mt-auto">Рассчитаем доставку и выставим счёт</p>
      <a href="tel:{PHONE_T}" class="btn-lift mt-4 inline-flex items-center gap-2 self-start rounded-full bg-white px-6 py-3 text-[13px] font-bold text-ink"><i data-lucide="phone" class="h-4 w-4"></i>{PHONE}</a>
    </section>
  </div>'''

KONTAKTY = f'''
  <div class="mt-6 grid gap-6 lg:grid-cols-[1fr_1.2fr]">
    <div class="space-y-4">
      {tile('map-pin', 'Адрес', ADDR + '<br>Самовывоз: Пн–Пт 9:00–18:00, Сб–Вс — выходной', 'h2')}
      {tile('phone', 'Телефон', f'<a href="tel:{PHONE_T}" class="font-semibold hover:text-leaf">{PHONE}</a>', 'h2')}
      {tile('mail', 'Почта', f'<a href="mailto:{EMAIL}" class="font-semibold hover:text-leaf">{EMAIL}</a>', 'h2')}
      {tile('building-2', 'О компании', 'KAZSTROITEX INDUSTRIAL GROUP, на рынке с мая 2013 года', 'h2')}
    </div>
    <div class="reveal relative min-h-[420px] overflow-hidden rounded-2xl bg-white">
      <!-- Google Maps (бриф: Яндекс или Google). Виджет Яндекса показывает рекламу, поэтому Google -->
      <iframe title="KAZSTROITEX на карте" src="https://maps.google.com/maps?q=43.23557,76.863647&amp;z=16&amp;hl=ru&amp;output=embed" class="absolute inset-0 h-full w-full border-0" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>
    </div>
  </div>'''


# описания товаров взяты со старого сайта: старое название и телефон меняем на новые
_Q = r'(?:&laquo;|&#171;|&quot;|«|")?'
_QE = r'(?:&raquo;|&#187;|&quot;|»|")?'
def rebrand(h):
    h = re.sub(r'ТОО\s*' + _Q + r'\s*Каз[Хх]лоп[Тт]орг\s*' + _QE, 'KAZSTROITEX INDUSTRIAL GROUP', h)
    h = re.sub(_Q + r'Каз[Хх]лоп[Тт]орг' + _QE, 'KAZSTROITEX', h)
    return re.sub(r'(?:\+7|8)[ (-]*708[) -]*661[ -]?66[ -]?30', PHONE, h)

# ---------- о компании, производство, партнёрам (факты — со страниц kht.kz (hloptorg.kz) «О нас» и главной) ----------
def banner(img, alt, root='../'):
    return f'<div class="reveal mt-6 aspect-[21/9] overflow-hidden rounded-2xl"><img src="{root}img/{img}" alt="{alt}" class="h-full w-full object-cover"></div>'

def cta(title, root='../'):
    return f"""<div class="reveal mt-12 flex flex-wrap items-center gap-4 rounded-2xl bg-pine-700 p-6 text-white sm:p-8">
    <p class="w-full text-[18px] font-bold sm:w-auto sm:flex-1">{title}</p>
    <a href="tel:{PHONE_T}" class="btn-lift inline-flex items-center gap-2 rounded-full bg-white px-6 py-3 text-[13px] font-bold text-ink"><i data-lucide="phone" class="h-4 w-4"></i>{PHONE}</a>
    <a href="{root}catalog/" class="btn-lift link-arrow inline-flex items-center gap-2 rounded-full border border-white/40 px-6 py-3 text-[13px] font-bold">Каталог <i data-lucide="arrow-right" class="h-4 w-4"></i></a>
  </div>"""

def stat(n, t):
    return f'<div class="reveal rounded-2xl bg-white p-6"><p class="text-[34px] font-extrabold tracking-tight text-pine">{n}</p><p class="mt-1 text-[13px] text-ink/70">{t}</p></div>'

O_KOMPANII = f"""
  <div class="mt-6 grid gap-8 lg:grid-cols-[1.3fr_1fr] lg:gap-12">
    <div class="space-y-4 text-[15px] leading-relaxed text-ink/85">
      <p>KAZSTROITEX INDUSTRIAL GROUP работает с мая 2013 года. Шьём и поставляем текстиль для гостиниц, ресторанов, бань, саун и спа, а ещё для медучреждений, детских садов, пансионатов, пассажирских перевозок и вооружённых сил. Есть и домашний текстиль.</p>
      <p>Хлопок для продукции выращиваем сами, на юге Казахстана. Шьём в Алматы. За эти годы сделали много текстильных проектов по всей стране.</p>
      <p>Берём на себя весь путь: подбираем материал, шьём, комплектуем и привозим готовые изделия. С каждым заказчиком заранее договариваемся о цене и сроках поставки и выполняем договор.</p>
    </div>
    <div class="grid grid-cols-2 gap-3">
      {stat('2013', 'год основания')}
      {stat('600 м²', 'производство в Алматы')}
      {stat(str(len(PRODS)), 'товаров в каталоге')}
      {stat('РК', 'доставка по всему Казахстану')}
    </div>
  </div>
  {banner('cotton.webp?v=5', 'Хлопок')}
  <h2 class="mt-12 text-[22px] font-bold tracking-tight">Что производим</h2>
  <div class="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
    {prod('aud-hotel.webp?v=1', 'Для гостиниц', 'Постельное бельё, наматрасники, махровые изделия, одеяла, подушки, покрывала.')}
    {prod('aud-home.webp?v=1', 'Для дома', 'Одеяла, подушки, матрасы, постельное бельё, покрывала и пледы.')}
    {prod('production.webp?v=1', 'Технические ткани', 'Марля, бязь, набивные и отбелённые ткани, вафельное и нетканое полотно, технические салфетки.')}
    {prod('cat-mattress.webp?v=5', 'Другое', 'Вата хлопковая, корпе с казахским орнаментом, наперники, шпагаты и нити, брезентовый полог, мешки, полиэтиленовая плёнка.')}
  </div>
  <h2 class="mt-12 text-[22px] font-bold tracking-tight">Почему выбирают KAZSTROITEX</h2>
  <div class="mt-6 grid gap-x-10 gap-y-8 md:grid-cols-2 lg:grid-cols-3">
    {point('package-check', 'Поставка под ключ', 'От подбора ткани и пошива до комплектации и доставки готовой партии.')}
    {point('shield-check', 'Контроль качества', 'Следим за тканью и пошивом, сверяем изделие с требованиями заказчика.')}
    {point('ruler', 'Под ваш объект', 'Учитываем объём партии и технические требования к каждому изделию.')}
    {point('calendar-check', 'Сроки по договору', 'Соблюдаем договорённости и рассчитываем на долгую работу с партнёрами.')}
    {point('landmark', 'B2B и госзакупки', 'Знаем требования корпоративных клиентов и участников государственных закупок.')}
    {point('map-pin', 'Казахстанская компания', 'Производим в Казахстане и работаем на внутренний рынок.')}
  </div>
  {cta('Подберём текстиль под ваш объект')}"""

PROIZVODSTVO = f"""
  {banner('factory.webp?v=5', 'Цех KAZSTROITEX')}
  <div class="mt-10 grid gap-8 lg:grid-cols-[1.3fr_1fr] lg:gap-12">
    <div class="space-y-4 text-[15px] leading-relaxed text-ink/85">
      <p>Цех находится в Алматы, площадь 600 м². Здесь шьём гостиничный и домашний текстиль, спецодежду и медицинскую униформу, делаем технические ткани, шпагаты и нити, хлопковую вату.</p>
      <p>Оборудование стоит японское. Перед запуском каждую линию проверяли. Ткань подбираем под изделие, за кроем и пошивом следят швеи с опытом: от этого зависит, сколько прослужит вещь.</p>
      <p>Сырьё своё. Хлопок растёт на наших полях на юге Казахстана, поэтому качество ткани мы контролируем с самого начала.</p>
    </div>
    <div class="grid content-start gap-3">
      {stat('600 м²', 'площадь цеха в Алматы')}
      {stat('Япония', 'страна-производитель оборудования')}
    </div>
  </div>
  {cta('Сошьём партию под ваш заказ')}"""

def aud(img, t, s, href):
    return f"""<a href="{href}" class="p-card reveal group relative flex min-h-[240px] flex-col sm:min-h-[340px] justify-end overflow-hidden rounded-2xl text-white">
      <img src="../img/{img}" alt="" loading="lazy" class="absolute inset-0 h-full w-full object-cover">
      <span class="absolute inset-0 bg-gradient-to-t from-pine-900/95 via-pine-900/45 to-transparent"></span>
      <span class="relative p-6"><span class="text-[18px] font-bold">{t}</span>
        <span class="mt-2 block text-[13px] leading-relaxed text-white/80">{s}</span>
        <span class="link-arrow mt-4 inline-flex items-center gap-2 text-[13px] font-semibold">В каталог <i data-lucide="arrow-right" class="h-4 w-4"></i></span></span></a>"""

def step(n, t, s):
    return f'<li class="reveal relative border-l-2 border-leaf/30 pb-2 pl-6 md:border-l-0 md:border-t-2 md:pl-0 md:pt-6"><span class="text-[40px] font-extrabold leading-none tracking-tight text-leaf">{n}</span><h3 class="mt-3 text-[17px] font-bold">{t}</h3><p class="mt-2 text-[14px] leading-relaxed text-ink/75">{s}</p></li>'

def partneram_page():
    root = '../'
    return head('Решения для бизнеса | KAZSTROITEX', 'Текстиль оптом для гостиниц, санаториев, медучреждений и детсадов: бесплатная доставка по Алматы, отправка по Казахстану, безналичный расчёт.', root) + header(root, 'Решения для бизнеса') + f"""
<section class="relative overflow-hidden bg-pine-900 text-white">
  <img src="../img/factory.webp?v=5" alt="Цех KAZSTROITEX" class="absolute inset-y-0 right-0 hidden h-full w-[55%] object-cover lg:block">
  <span class="absolute inset-y-0 right-0 hidden w-[55%] bg-gradient-to-r from-pine-900 via-pine-900/60 to-pine-900/10 lg:block"></span>
  <div class="relative mx-auto max-w-[1200px] px-6 pb-16 pt-8 lg:px-12 lg:pb-24">
    <nav aria-label="Хлебные крошки" class="flex items-center gap-2 text-[12px] text-white/60"><a href="../" class="hover:text-white">Главная</a><span class="text-white/30">/</span><span>Решения для бизнеса</span></nav>
    <p class="mt-10 text-[13px] font-semibold text-[#8fd3bc]">Оптовым покупателям</p>
    <h1 class="mt-3 max-w-[560px] text-[32px] font-bold leading-[1.1] tracking-tight sm:text-[44px]">Текстиль для гостиниц, медучреждений и детских садов</h1>
    <p class="mt-5 max-w-[500px] text-[15px] leading-relaxed text-white/80">Шьём в Алматы из своего хлопка. Берём заявки на любой объём, по городу оптовикам возим бесплатно, в регионы отправляем транспортной компанией.</p>
    <div class="mt-8 flex flex-wrap gap-3">
      <a href="#zayavka" data-popup="price" class="btn-lift link-arrow inline-flex items-center gap-2 rounded-full bg-white px-6 py-3.5 text-[13px] font-bold text-ink">Запросить прайс <i data-lucide="arrow-right" class="h-4 w-4"></i></a>
      <a href="tel:{PHONE_T}" class="btn-lift inline-flex items-center gap-2 rounded-full border border-white/35 px-6 py-3.5 text-[13px] font-bold hover:bg-white/10"><i data-lucide="phone" class="h-4 w-4"></i>{PHONE}</a>
    </div>
    <dl class="mt-14 grid max-w-[620px] grid-cols-2 gap-x-8 gap-y-6 border-t border-white/15 pt-8 sm:grid-cols-4">
      <div><dt class="text-[12px] text-white/60">на рынке</dt><dd class="mt-1 text-[24px] font-extrabold">с 2013</dd></div>
      <div><dt class="text-[12px] text-white/60">цех в Алматы</dt><dd class="mt-1 text-[24px] font-extrabold">600 м²</dd></div>
      <div><dt class="text-[12px] text-white/60">товаров</dt><dd class="mt-1 text-[24px] font-extrabold">{len(PRODS)}</dd></div>
      <div><dt class="text-[12px] text-white/60">доставка</dt><dd class="mt-1 text-[24px] font-extrabold">вся РК</dd></div>
    </dl>
  </div>
</section>

<main class="mx-auto max-w-[1200px] px-6 pb-16 lg:px-12">
  <section class="pt-16">
    <h2 class="text-[26px] font-bold tracking-tight sm:text-[30px]">Кому поставляем</h2>
    <div class="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {aud('cat-bedding.webp?v=2', 'Гостиницы и пансионаты', 'Бельё, наматрасники, подушки, полотенца, покрывала.', '../catalog/tekstil-dlya-gostinicz-i-domov-otdyha/')}
      {aud('cat-pillows.webp?v=4', 'Медучреждения и детсады', 'Постельное бельё из бязи, одеяла, матрасы, полотенца.', '../catalog/postelnoe-bele-iz-hlopka/')}
      {aud('cat-towels.webp?v=2', 'Рестораны, бани и спа', 'Махровые полотенца и банный текстиль.', '../catalog/polotencza/')}
      {aud('cat-blankets.webp?v=2', 'Силовые структуры', 'Текстиль для военных, брезентовый полог, мешки.', '../catalog/tekstil-dlya-voennyh-struktur/')}
    </div>
  </section>

  <section class="pt-16">
    <h2 class="text-[26px] font-bold tracking-tight sm:text-[30px]">Условия</h2>
    <div class="mt-6 grid overflow-hidden rounded-2xl bg-white lg:grid-cols-4">
      {row('truck', 'Бесплатно по Алматы', 'Оптовые заказы по городу возим бесплатно: транспортной компанией или курьером.')}
      {row('map', 'Весь Казахстан', 'В регионы отправляем любой транспортной компанией на ваш выбор, по её тарифу.')}
      {row('landmark', 'Безналичный расчёт', 'Работаем по безналу, выставляем счёт на юрлицо или ИП.')}
      {row('factory', 'Своё производство', 'Шьём в Алматы из собственного хлопка, поэтому берём заказы любого объёма.')}
    </div>
  </section>

  <section class="pt-16">
    <h2 class="text-[26px] font-bold tracking-tight sm:text-[30px]">Как начать работу</h2>
    <ol class="mt-8 grid gap-8 md:grid-cols-2 md:gap-x-8 md:gap-y-10 lg:grid-cols-4">
      {step(1, 'Заявка', 'Оставьте заявку ниже или позвоните. Напишите, что нужно и в каком количестве.')}
      {step(2, 'Прайс и расчёт', 'Менеджер пришлёт прайс и посчитает партию с доставкой.')}
      {step(3, 'Счёт', 'Выставим счёт на вашу компанию, оплата по безналу.')}
      {step(4, 'Доставка', 'По Алматы привезём бесплатно, в регионы отправим транспортной компанией.')}
    </ol>
  </section>

  <section id="zayavka" class="reveal mt-16 grid scroll-mt-24 overflow-hidden rounded-2xl bg-pine-700 text-white lg:grid-cols-[1fr_1.1fr]">
    <div class="p-8 sm:p-10">
      <h2 class="text-[26px] font-bold tracking-tight sm:text-[30px]">Пришлём прайс и рассчитаем партию</h2>
      <p class="mt-3 max-w-[420px] text-[14px] leading-relaxed text-white/75">Оставьте контакты, менеджер свяжется в рабочее время: Пн–Пт, 9:00–18:00.</p>
      <ul class="mt-8 space-y-3 text-[14px]">
        <li><a href="tel:{PHONE_T}" class="inline-flex items-center gap-3 hover:text-[#8fd3bc]"><i data-lucide="phone" class="h-4 w-4"></i>{PHONE}</a></li>
        <li><a href="mailto:{EMAIL}" class="inline-flex items-center gap-3 hover:text-[#8fd3bc]"><i data-lucide="mail" class="h-4 w-4"></i>{EMAIL}</a></li>
      </ul>
    </div>
    <form data-partner class="grid content-start gap-3 bg-white p-6 text-ink sm:grid-cols-2 sm:p-8">
      <label class="block"><span class="text-[12px] font-semibold text-ink/70">Имя</span><input name="name" required class="field mt-1.5" autocomplete="name"></label>
      <label class="block"><span class="text-[12px] font-semibold text-ink/70">Телефон</span><input name="phone" type="tel" required class="field mt-1.5" autocomplete="tel"></label>
      <label class="block sm:col-span-2"><span class="text-[12px] font-semibold text-ink/70">Компания</span><input name="company" class="field mt-1.5" autocomplete="organization"></label>
      <label class="block sm:col-span-2"><span class="text-[12px] font-semibold text-ink/70">Что нужно и сколько</span><textarea name="comment" rows="3" class="field mt-1.5 resize-none"></textarea></label>
      <button class="btn-lift link-arrow inline-flex cursor-pointer items-center justify-center gap-2 rounded-full bg-pine-700 px-6 py-3.5 text-[13px] font-bold text-white hover:bg-pine-900 sm:col-span-2">Отправить заявку <i data-lucide="arrow-right" class="h-4 w-4"></i></button>
      <p data-ok hidden class="text-[13px] font-semibold text-leaf sm:col-span-2">Открылся почтовый клиент с заявкой. Отправьте письмо, и мы ответим.</p>
    </form>
  </section>
</main>
<script>
// shortcut: без бэкенда заявка уходит письмом через почтовый клиент; в WP заменить на обработчик формы
document.querySelector('[data-partner]').addEventListener('submit', e => {{
  e.preventDefault(); const f = new FormData(e.target);
  const body = `Заявка партнёра с сайта\\n\\nИмя: ${{f.get('name')}}\\nТелефон: ${{f.get('phone')}}\\nКомпания: ${{f.get('company') || '—'}}\\n\\n${{f.get('comment') || ''}}`;
  location.href = 'mailto:{EMAIL}?subject=' + encodeURIComponent('Оптовая заявка с сайта kazstroitex.kz') + '&body=' + encodeURIComponent(body);
  e.target.querySelector('[data-ok]').hidden = false;
}});
</script>
""" + footer(root) + scripts(root)

# ---------- сборка ----------
for d in ('catalog', 'product', 'cart', 'dostavka', 'kontakty', 'o-kompanii', 'proizvodstvo', 'partneram'):
    shutil.rmtree(d, ignore_errors=True)
write('catalog/index.html', catalog_page('../'))
for c in TOPS:
    write(f'catalog/{c["slug"]}/index.html', catalog_page('../../', c))
for p in PRODS:
    write(f'product/{p["slug"]}/index.html', product_page(p))
write('cart/index.html', cart_page())
write('dostavka/index.html', info_page('dostavka', 'Доставка и оплата', 'Доставка текстиля KAZSTROITEX по Казахстану: транспортная компания, курьер, самовывоз в Алматы. Безналичный расчёт.', DOSTAVKA))
write('o-kompanii/index.html', info_page('o-kompanii', 'О компании', 'KAZSTROITEX INDUSTRIAL GROUP с 2013 года шьёт текстиль для гостиниц, медучреждений и дома из собственного хлопка. Производство в Алматы.', O_KOMPANII))
write('proizvodstvo/index.html', info_page('proizvodstvo', 'Производство', 'Цех KAZSTROITEX в Алматы, 600 м², японское оборудование, собственный хлопок с юга Казахстана.', PROIZVODSTVO))
write('partneram/index.html', partneram_page())
write('kontakty/index.html', info_page('kontakty', 'Контакты', f'Контакты KAZSTROITEX: {ADDR}, {PHONE}, {EMAIL}.', KONTAKTY))
prod_map = {p['id']: [p['name'], p['price'], f'img/p/{p["imgs"][0]}.webp?v={IMG_V}' if p['imgs'] else 'img/logo-mark.png', p['slug']] for p in PRODS}
write('assets/products.js', 'window.PRODUCTS = ' + json.dumps(prod_map, ensure_ascii=False, separators=(',', ':')) + ';\n')
assert all(os.path.exists(f'product/{p["slug"]}/index.html') for p in PRODS)
print(f'каталог: {len(TOPS)} категорий, {len(PRODS)} товаров — готово')
