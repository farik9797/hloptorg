#!/usr/bin/env python3
"""Генератор страниц магазина из data/catalog.json: каталог, категории, товары, корзина, доставка, контакты.
Запуск: python3 build.py  (главная index.html правится вручную)."""
import json, html, os, shutil
from urllib.parse import quote

D = json.load(open('data/catalog.json', encoding='utf-8'))
CATS = {c['id']: c for c in D['cats']}
PRODS = D['products']
PHONE, PHONE_T = '+7 (727) 352-84-56', '+77273528456'
PHONE2 = '+7 (771) 265-33-38'
EMAIL = 'kazhloptorg@mail.ru'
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

def img(p, root): return f'{root}img/p/{p["imgs"][0]}.webp' if p['imgs'] else ''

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
<meta name="description" content="{e(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/lenis@1.3.30/dist/lenis.css">
<link rel="stylesheet" href="{root}assets/site.css">
<script src="https://cdn.tailwindcss.com"></script>
<script src="{root}assets/tw.js"></script>
{extra}</head>
<body class="font-sans text-ink bg-sand">
'''

def nav_links(root):
    # пункты как в макете; «Доставка и оплата» — в футере
    return [('О компании', f'{root}o-kompanii/'), ('Продукция', f'{root}catalog/'), ('Производство', f'{root}proizvodstvo/'),
            ('Партнёрам', f'{root}partneram/'), ('Контакты', f'{root}kontakty/')]

def header(root, active=''):
    links = ''.join(f'<a href="{u}" class="{"text-white" if t == active else "text-white/85"} hover:text-white transition-colors">{t}</a>' for t, u in nav_links(root))
    mob = ''.join(f'<a href="{u}" class="rounded-lg px-4 py-3 hover:bg-white/10">{t}</a>' for t, u in nav_links(root))
    return f'''<header class="relative z-30 bg-pine-900 text-white">
  <div class="mx-auto flex max-w-[1200px] items-center gap-4 px-6 py-4 lg:gap-8 lg:px-12">
    <a href="{root}" class="flex shrink-0 items-center gap-2.5" aria-label="КазХлопТорг — на главную">
      <img src="{root}img/logo-mark.png" alt="" class="h-9 w-auto">
      <span class="leading-none"><span class="block text-[18px] font-bold tracking-tight">КазХлопТорг</span><span class="mt-1 block text-[9px] text-white/70">Текстиль. Комфорт. Качество</span></span>
    </a>
    <nav class="ml-4 hidden items-center gap-6 whitespace-nowrap text-[13px] font-semibold xl:flex">{links}</nav>
    <a href="tel:{PHONE_T}" class="ml-auto hidden items-center gap-2 whitespace-nowrap text-[13px] font-semibold hover:text-white/75 transition-colors md:flex"><i data-lucide="phone" class="h-4 w-4"></i>{PHONE}</a>
    <a href="{root}cart/" class="relative ml-auto flex h-10 w-10 items-center justify-center rounded-full border border-white/30 hover:bg-white/10 transition-colors md:ml-2" aria-label="Корзина">
      <i data-lucide="shopping-bag" class="h-[18px] w-[18px]"></i>
      <span data-cart-count hidden class="absolute -right-1 -top-1 min-w-[18px] rounded-full bg-leaf px-1 text-center text-[10px] font-bold leading-[18px]">0</span>
    </a>
    <details class="group xl:hidden">
      <summary class="flex h-10 w-10 cursor-pointer list-none items-center justify-center rounded-full border border-white/30 hover:bg-white/10 transition-colors [&::-webkit-details-marker]:hidden" aria-label="Меню">
        <i data-lucide="menu" class="h-5 w-5 group-open:hidden"></i><i data-lucide="x" class="hidden h-5 w-5 group-open:block"></i>
      </summary>
      <nav class="absolute inset-x-4 top-[76px] flex flex-col rounded-2xl bg-pine-900/95 p-3 text-[15px] font-semibold shadow-2xl backdrop-blur" onclick="if(event.target.closest('a'))this.parentElement.open=false">
        {mob}
        <a href="tel:{PHONE_T}" class="mt-2 flex items-center gap-2 border-t border-white/10 px-4 py-3"><i data-lucide="phone" class="h-4 w-4"></i>{PHONE}</a>
      </nav>
    </details>
  </div>
</header>
'''

def footer(root):
    links = ''.join(f'<a href="{u}" class="hover:text-white/70 transition-colors">{t}</a>' for t, u in nav_links(root))
    return f'''<footer class="bg-pine-900 text-white">
  <div class="mx-auto max-w-[1200px] px-6 lg:px-10">
    <div class="flex flex-wrap items-center gap-x-10 gap-y-6 py-7 xl:flex-nowrap">
      <a href="{root}" class="flex items-center gap-2.5" aria-label="КазХлопТорг — на главную">
        <img src="{root}img/logo-mark.png" alt="" class="h-10 w-auto">
        <span class="leading-none"><span class="block text-[19px] font-bold tracking-tight">КазХлопТорг</span><span class="mt-1 block text-[9px] text-white/70">Текстиль. Комфорт. Качество</span></span>
      </a>
      <nav class="flex flex-wrap gap-6 text-[12px] font-semibold xl:ml-8">{links}</nav>
      <div class="xl:ml-auto text-[12px] xl:text-right xl:whitespace-nowrap">
        <a href="tel:{PHONE_T}" class="inline-flex items-center gap-2 font-semibold hover:text-white/75 transition-colors"><i data-lucide="phone" class="h-4 w-4"></i>{PHONE}</a>
        <p class="mt-1.5 text-[11px] text-white/75">{ADDR}</p>
      </div>
    </div>
    <div class="flex flex-wrap gap-x-24 gap-y-2 border-t border-white/10 py-5 text-[11px] text-white/60">
      <span>© 2026 КазХлопТорг. Все права защищены.</span>
      <span><a href="#" class="hover:text-white transition-colors">Политика конфиденциальности</a><span class="mx-3 text-white/30">|</span><a href="{root}dostavka/" class="hover:text-white transition-colors">Доставка и оплата</a></span>
    </div>
  </div>
</footer>
'''

def scripts(root, products_js=False):
    pj = f'<script src="{root}assets/products.js"></script>\n' if products_js else ''
    return f'''<script>window.ROOT = '{root}';</script>
{pj}<script src="https://unpkg.com/lucide@latest/dist/umd/lucide.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/lenis@1.3.30/dist/lenis.min.js"></script>
<script src="{root}assets/shop.js"></script>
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
    return f'''<article class="p-card reveal group flex flex-col overflow-hidden rounded-2xl bg-white" data-name="{e(p['name'].lower())}" data-price="{p['price']}" data-cats="{' '.join(map(str, p['all_cats']))}" data-order="{i}">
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
    desc = (f'{title} от производителя КазХлопТорг в Алматы: {len(items)} товаров с ценами. Доставка по Казахстану.')
    return head(f'{title} — купить в Алматы | КазХлопТорг', desc, root) + header(root, 'Продукция') + f'''
<main class="mx-auto max-w-[1200px] px-6 pb-16 pt-8 lg:px-12">
  {crumbs(root, [('Каталог', f'{root}catalog/' if cat else None)] + ([(title, None)] if cat else []))}
  <div class="mt-4 flex flex-wrap items-end justify-between gap-4">
    <h1 class="text-[28px] font-bold leading-tight tracking-tight sm:text-[34px]">{e(title)}</h1>
    <p class="text-[13px] text-ink/60">Найдено: <b data-count class="text-ink">{len(items)}</b></p>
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
          <select data-sort class="field cursor-pointer appearance-none !pr-10 sm:w-56"><option value="order">По умолчанию</option><option value="asc">Сначала дешевле</option><option value="desc">Сначала дороже</option><option value="name">По названию</option></select></label>
      </div>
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
    imgs = [f'{root}img/p/{i}.webp' for i in p['imgs']]
    main_img = (f'<img id="main-img" src="{imgs[0]}" alt="{e(p["name"])}" class="h-full w-full object-contain p-6">' if imgs
                else '<span class="flex h-full items-center justify-center text-[13px] text-ink/40">Фото скоро</span>')
    thumbs = ''.join(f'<button type="button" onclick="document.getElementById(\'main-img\').src=\'{u}\'" class="h-20 w-20 cursor-pointer overflow-hidden rounded-xl border border-ink/10 bg-white hover:border-leaf transition-colors" aria-label="Фото {n + 1}"><img src="{u}" alt="" class="h-full w-full object-contain p-1.5"></button>' for n, u in enumerate(imgs)) if len(imgs) > 1 else ''
    related = [q for q in (tc_full['items'] if tc_full else []) if q['id'] != p['id']][:4]
    rel = ''
    if related:
        rel = f'''<section class="mt-16"><div class="flex items-end justify-between gap-4"><h2 class="text-[24px] font-bold tracking-tight">Похожие товары</h2>
        <a href="{root}catalog/{tc['slug']}/" class="link-arrow inline-flex items-center gap-2 text-[13px] font-bold text-pine hover:text-leaf transition-colors">Все {len(tc_full['items'])} <i data-lucide="arrow-right" class="h-4 w-4"></i></a></div>
        <div class="mt-5 grid grid-cols-2 gap-3 md:grid-cols-4 lg:gap-4">{''.join(card(q, root) for q in related)}</div></section>'''
    desc_html = p['desc'] or p['short']
    ld = {'@context': 'https://schema.org', '@type': 'Product', 'name': p['name'],
          'image': [f'https://farik9797.github.io/hloptorg/img/p/{i}.webp' for i in p['imgs']],
          'brand': {'@type': 'Brand', 'name': 'КазХлопТорг'},
          'offers': {'@type': 'Offer', 'price': p['price'], 'priceCurrency': 'KZT',
                     'availability': 'https://schema.org/' + ('InStock' if p['in_stock'] else 'OutOfStock')}}
    meta = f'{p["name"]} — {price(p["price"]).replace(chr(160), " ")}. Купить у производителя КазХлопТорг в Алматы, доставка по Казахстану.'
    perks = [('truck', 'Доставка по Казахстану', 'Транспортной компанией или курьером'),
             ('store', 'Самовывоз в Алматы', 'Пн–Пт 9:00–18:00, мкр. Сайран, 14'),
             ('landmark', 'Безналичный расчёт', 'Для юрлиц и ИП, физлицам — через менеджера')]
    perks_html = ''.join(f'<li class="flex gap-3"><span class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border border-ink/15 text-leaf"><i data-lucide="{ic}" class="h-[18px] w-[18px] stroke-[1.5]"></i></span><span><b class="block text-[13px]">{t}</b><span class="text-[12px] text-ink/60">{s}</span></span></li>' for ic, t, s in perks)
    return head(f'{p["name"]} — купить в Алматы | КазХлопТорг', meta, root,
                f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n') + header(root, 'Продукция') + f'''
<main class="mx-auto max-w-[1200px] px-6 pb-16 pt-8 lg:px-12">
  {crumbs(root, crumb)}
  <div class="mt-6 grid gap-8 lg:grid-cols-[1.05fr_1fr] lg:gap-12">
    <div>
      <div class="aspect-square overflow-hidden rounded-2xl bg-white">{main_img}</div>
      {f'<div class="mt-3 flex flex-wrap gap-2">{thumbs}</div>' if thumbs else ''}
    </div>
    <div>
      {f'<a href="{root}catalog/{tc["slug"]}/" class="text-[12px] font-semibold text-leaf hover:underline">{e(tc["name"])}</a>' if tc else ''}
      <h1 class="mt-2 text-[26px] font-bold leading-tight tracking-tight sm:text-[32px]">{e(p['name'])}</h1>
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
      <ul class="mt-8 grid gap-4 rounded-2xl bg-white p-5">{perks_html}</ul>
    </div>
  </div>
  {f'<section class="mt-12 max-w-[760px]"><h2 class="text-[22px] font-bold tracking-tight">Описание</h2><div class="prose-shop mt-4 text-[14px] leading-relaxed text-ink/85">{desc_html}</div></section>' if desc_html else ''}
  {rel}
</main>
''' + footer(root) + scripts(root)

# ---------- корзина ----------
def cart_page():
    root = '../'
    return head('Корзина | КазХлопТорг', 'Корзина интернет-магазина КазХлопТорг.', root, '<meta name="robots" content="noindex">\n') + header(root) + f'''
<main class="mx-auto max-w-[1200px] px-6 pb-16 pt-8 lg:px-12">
  {crumbs(root, [('Корзина', None)])}
  <h1 class="mt-4 text-[28px] font-bold tracking-tight sm:text-[34px]">Корзина</h1>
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
    return head(f'{title} | КазХлопТорг', desc, root) + header(root, title) + f'''
<main class="mx-auto max-w-[1200px] px-6 pb-16 pt-8 lg:px-12">
  {crumbs(root, [(title, None)])}
  <h1 class="mt-4 text-[28px] font-bold tracking-tight sm:text-[34px]">{e(title)}</h1>
  {body}
</main>
''' + footer(root) + scripts(root)

def tile(ic, t, s, h='h3'):
    return f'<div class="reveal rounded-2xl bg-white p-6"><span class="flex h-11 w-11 items-center justify-center rounded-full border border-ink/15 text-leaf"><i data-lucide="{ic}" class="h-5 w-5 stroke-[1.5]"></i></span><{h} class="mt-4 text-[16px] font-bold">{t}</{h}><p class="mt-2 text-[13px] leading-relaxed text-ink/75">{s}</p></div>'

DOSTAVKA = f'''
  <p class="mt-4 max-w-[640px] rounded-xl bg-leaf/10 px-5 py-4 text-[14px] font-semibold text-pine">Бесплатная доставка по Алматы (ТК и курьер) — для оптовых покупателей.</p>
  <h2 class="mt-10 text-[22px] font-bold tracking-tight">Способы доставки</h2>
  <p class="mt-2 text-[14px] text-ink/70">Доставляем по всему Казахстану.</p>
  <div class="mt-5 grid gap-4 md:grid-cols-3">
    {tile('truck', 'Транспортной компанией', 'Любая транспортная компания на выбор заказчика. Стоимость — по прейскуранту транспортной компании.')}
    {tile('store', 'Самовывоз', 'С понедельника по пятницу, с 9:00 до 18:00. Пожалуйста, предупредите по телефону за полчаса до приезда.')}
    {tile('map-pin', 'Курьером', 'По адресу из заявки. Перед приездом сотрудник предупредит звонком.')}
  </div>
  <h2 class="mt-12 text-[22px] font-bold tracking-tight">Оплата</h2>
  <div class="mt-5 grid gap-4 md:grid-cols-3">
    {tile('landmark', 'Безналичный расчёт', 'Компания принимает оплату только по безналу. Условия для физических лиц уточняйте у менеджера.')}
  </div>
  <div class="mt-12 flex flex-wrap items-center gap-4 rounded-2xl bg-pine-700 p-6 text-white sm:p-8">
    <p class="flex-1 text-[18px] font-bold">Рассчитаем доставку и выставим счёт</p>
    <a href="tel:{PHONE_T}" class="btn-lift inline-flex items-center gap-2 rounded-full bg-white px-6 py-3 text-[13px] font-bold text-ink"><i data-lucide="phone" class="h-4 w-4"></i>{PHONE}</a>
  </div>'''

KONTAKTY = f'''
  <div class="mt-6 grid gap-6 lg:grid-cols-[1fr_1.2fr]">
    <div class="space-y-4">
      {tile('map-pin', 'Адрес', ADDR + '<br>Самовывоз: Пн–Пт 9:00–18:00, Сб–Вс — выходной', 'h2')}
      {tile('phone', 'Телефоны', f'<a href="tel:{PHONE_T}" class="font-semibold hover:text-leaf">{PHONE}</a><br><a href="tel:+77712653338" class="font-semibold hover:text-leaf">{PHONE2}</a>', 'h2')}
      {tile('mail', 'Почта', f'<a href="mailto:{EMAIL}" class="font-semibold hover:text-leaf">{EMAIL}</a>', 'h2')}
      {tile('building-2', 'О компании', 'ТОО «КазХлопТорг», на рынке с мая 2013 года', 'h2')}
    </div>
    <div class="reveal relative min-h-[420px] overflow-hidden rounded-2xl bg-white">
      <!-- OSM вместо виджета Яндекса: в поисковом виджете Яндекс показывал рекламу -->
      <iframe title="КазХлопТорг на карте" src="https://www.openstreetmap.org/export/embed.html?bbox=76.8578%2C43.2325%2C76.8698%2C43.2385&layer=mapnik&marker=43.2355046%2C76.863826" class="absolute inset-0 h-full w-full border-0" loading="lazy"></iframe>
      <a href="https://yandex.kz/maps/?pt=76.863826,43.2355046&z=17&l=map" target="_blank" rel="noopener" class="absolute bottom-10 left-4 inline-flex items-center gap-2 rounded-full bg-white px-4 py-2.5 text-[13px] font-semibold shadow-lg transition-colors hover:text-leaf"><i data-lucide="route" class="h-4 w-4"></i>Построить маршрут</a>
    </div>
  </div>'''


# ---------- о компании, производство, партнёрам (факты — со страниц hloptorg.kz «О нас» и главной) ----------
def banner(img, alt, root='../'):
    return f'<div class="reveal mt-6 aspect-[21/9] overflow-hidden rounded-2xl"><img src="{root}img/{img}" alt="{alt}" class="h-full w-full object-cover"></div>'

def cta(title, root='../'):
    return f"""<div class="reveal mt-12 flex flex-wrap items-center gap-4 rounded-2xl bg-pine-700 p-6 text-white sm:p-8">
    <p class="flex-1 text-[18px] font-bold">{title}</p>
    <a href="tel:{PHONE_T}" class="btn-lift inline-flex items-center gap-2 rounded-full bg-white px-6 py-3 text-[13px] font-bold text-ink"><i data-lucide="phone" class="h-4 w-4"></i>{PHONE}</a>
    <a href="{root}catalog/" class="btn-lift link-arrow inline-flex items-center gap-2 rounded-full border border-white/40 px-6 py-3 text-[13px] font-bold">Каталог <i data-lucide="arrow-right" class="h-4 w-4"></i></a>
  </div>"""

def stat(n, t):
    return f'<div class="reveal rounded-2xl bg-white p-6"><p class="text-[34px] font-extrabold tracking-tight text-pine">{n}</p><p class="mt-1 text-[13px] text-ink/70">{t}</p></div>'

O_KOMPANII = f"""
  <div class="mt-6 grid gap-8 lg:grid-cols-[1.3fr_1fr] lg:gap-12">
    <div class="space-y-4 text-[15px] leading-relaxed text-ink/85">
      <p>ТОО «КазХлопТорг» работает с мая 2013 года. Шьём и поставляем текстиль для гостиниц, ресторанов, бань, саун и спа, а ещё для медучреждений, детских садов, пансионатов, пассажирских перевозок и вооружённых сил. Есть и домашний текстиль.</p>
      <p>Хлопок для продукции выращиваем сами, на юге Казахстана. Шьём в Алматы. За эти годы сделали много текстильных проектов по всей стране.</p>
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
  <div class="mt-5 grid gap-4 md:grid-cols-2 lg:grid-cols-4">
    {tile('bed-double', 'Для гостиниц', 'Постельное бельё, наматрасники, махровые изделия, одеяла, подушки, покрывала.')}
    {tile('house', 'Для дома', 'Одеяла, подушки, матрасы, постельное бельё, покрывала и пледы.')}
    {tile('layers', 'Технические ткани', 'Марля, бязь, набивные и отбелённые ткани, вафельное и нетканое полотно, технические салфетки.')}
    {tile('package', 'Другое', 'Вата хлопковая, корпе с казахским орнаментом, наперники, шпагаты и нити, брезентовый полог, мешки, полиэтиленовая плёнка.')}
  </div>
  {cta('Подберём текстиль под ваш объект')}"""

PROIZVODSTVO = f"""
  {banner('factory.webp?v=5', 'Цех КазХлопТорг')}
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

PARTNERAM = f"""
  <p class="mt-4 max-w-[720px] text-[15px] leading-relaxed text-ink/85">Обеспечиваем текстилем гостиницы, санатории, медучреждения, детские сады, пансионаты, рестораны и спа. Берём заявки на любой объём и отправляем в регионы.</p>
  {banner('towels-wide.webp?v=6', 'Махровые полотенца')}
  <h2 class="mt-12 text-[22px] font-bold tracking-tight">Условия для оптовых покупателей</h2>
  <div class="mt-5 grid gap-4 md:grid-cols-2 lg:grid-cols-4">
    {tile('truck', 'Бесплатно по Алматы', 'Для оптовых заказов доставка по городу бесплатная: транспортной компанией или курьером.')}
    {tile('map', 'Весь Казахстан', 'В регионы отправляем любой транспортной компанией на ваш выбор, по её тарифу.')}
    {tile('landmark', 'Безналичный расчёт', 'Работаем по безналу, выставляем счёт на юрлицо или ИП.')}
    {tile('factory', 'Своё производство', 'Шьём в Алматы из собственного хлопка, поэтому берём заказы любого объёма.')}
  </div>
  <h2 class="mt-12 text-[22px] font-bold tracking-tight">С чем приходят к нам</h2>
  <div class="mt-5 grid gap-4 md:grid-cols-3">
    {tile('hotel', 'Гостиницы и пансионаты', f'<a href="../catalog/tekstil-dlya-gostinicz-i-domov-otdyha/" class="font-semibold text-leaf hover:underline">Текстиль для гостиниц</a>: бельё, наматрасники, подушки, полотенца, покрывала.')}
    {tile('stethoscope', 'Медучреждения и детсады', f'<a href="../catalog/postelnoe-bele-iz-hlopka/" class="font-semibold text-leaf hover:underline">Постельное бельё из бязи</a>, одеяла, матрасы, полотенца.')}
    {tile('shield', 'Силовые структуры', f'<a href="../catalog/tekstil-dlya-voennyh-struktur/" class="font-semibold text-leaf hover:underline">Текстиль для военных структур</a>, брезентовый полог, мешки.')}
  </div>
  {cta('Пришлём прайс и рассчитаем партию')}"""

# ---------- сборка ----------
for d in ('catalog', 'product', 'cart', 'dostavka', 'kontakty', 'o-kompanii', 'proizvodstvo', 'partneram'):
    shutil.rmtree(d, ignore_errors=True)
write('catalog/index.html', catalog_page('../'))
for c in TOPS:
    write(f'catalog/{c["slug"]}/index.html', catalog_page('../../', c))
for p in PRODS:
    write(f'product/{p["slug"]}/index.html', product_page(p))
write('cart/index.html', cart_page())
write('dostavka/index.html', info_page('dostavka', 'Доставка и оплата', 'Доставка текстиля КазХлопТорг по Казахстану: транспортная компания, курьер, самовывоз в Алматы. Безналичный расчёт.', DOSTAVKA))
write('o-kompanii/index.html', info_page('o-kompanii', 'О компании', 'ТОО «КазХлопТорг» с 2013 года шьёт текстиль для гостиниц, медучреждений и дома из собственного хлопка. Производство в Алматы.', O_KOMPANII))
write('proizvodstvo/index.html', info_page('proizvodstvo', 'Производство', 'Цех КазХлопТорг в Алматы, 600 м², японское оборудование, собственный хлопок с юга Казахстана.', PROIZVODSTVO))
write('partneram/index.html', info_page('partneram', 'Партнёрам', 'Текстиль оптом для гостиниц, санаториев, медучреждений и детсадов: бесплатная доставка по Алматы, отправка по Казахстану, безналичный расчёт.', PARTNERAM))
write('kontakty/index.html', info_page('kontakty', 'Контакты', f'Контакты КазХлопТорг: {ADDR}, {PHONE}, {EMAIL}.', KONTAKTY))
prod_map = {p['id']: [p['name'], p['price'], f'img/p/{p["imgs"][0]}.webp' if p['imgs'] else 'img/logo-mark.png', p['slug']] for p in PRODS}
write('assets/products.js', 'window.PRODUCTS = ' + json.dumps(prod_map, ensure_ascii=False, separators=(',', ':')) + ';\n')
assert all(os.path.exists(f'product/{p["slug"]}/index.html') for p in PRODS)
print(f'каталог: {len(TOPS)} категорий, {len(PRODS)} товаров — готово')
