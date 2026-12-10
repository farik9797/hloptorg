// Магазин KAZSTROITEX: корзина (localStorage), фильтры каталога, страница корзины.
(() => {
  const ROOT = window.ROOT || './';
  const P = window.PRODUCTS || {};            // id → [название, цена, фото, slug]
  const KEY = 'kht-cart';
  const fmt = n => n.toLocaleString('ru-RU').replace(/,/g, ' ') + ' ₸';

  const read = () => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } };
  const write = c => { localStorage.setItem(KEY, JSON.stringify(c)); badge(); };
  const add = (id, q = 1) => { const c = read(); c[id] = Math.min(999, (c[id] || 0) + q); write(c); };
  const setQty = (id, q) => { const c = read(); if (q > 0) c[id] = Math.min(999, q); else delete c[id]; write(c); };

  function badge() {
    const c = read(), n = Object.values(c).reduce((a, b) => a + b, 0);
    document.querySelectorAll('[data-cart-count]').forEach(el => { el.textContent = n; el.hidden = !n; });
    // товар уже в корзине: зелёная кнопка с галочкой
    let changed = false;
    document.querySelectorAll('[data-add]').forEach(b => {
      const on = !!c[b.dataset.add];
      if (b.classList.contains('is-added') === on) return;
      b.classList.toggle('is-added', on); changed = true;
      const ic = document.createElement('i');
      ic.setAttribute('data-lucide', on ? 'check' : 'shopping-bag'); ic.className = 'h-4 w-4';
      b.querySelector('svg, i')?.replaceWith(ic);
      if (b.hasAttribute('data-with-qty')) b.lastChild.textContent = on ? 'В корзине' : 'В корзину';
      else b.setAttribute('aria-label', b.getAttribute('aria-label').replace(/^В корзин[уе]/, on ? 'В корзине' : 'В корзину'));
    });
    if (changed) window.lucide?.createIcons();
  }

  let toastT;
  function toast(msg) {
    let t = document.getElementById('toast');
    if (!t) {
      t = document.createElement('div'); t.id = 'toast'; t.setAttribute('role', 'status');
      t.className = 'fixed bottom-5 left-1/2 z-50 -translate-x-1/2 rounded-full bg-pine-900 px-5 py-3 text-[13px] font-semibold text-white shadow-xl transition-all duration-300 opacity-0 translate-y-3';
      document.body.appendChild(t);
    }
    t.innerHTML = msg;
    requestAnimationFrame(() => t.classList.remove('opacity-0', 'translate-y-3'));
    clearTimeout(toastT); toastT = setTimeout(() => t.classList.add('opacity-0', 'translate-y-3'), 2400);
  }

  // «В корзину» на карточках и странице товара
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-add]'); if (!b) return;
    e.preventDefault();
    const qtyEl = document.querySelector('[data-qty]');
    const q = b.hasAttribute('data-with-qty') && qtyEl ? Math.max(1, parseInt(qtyEl.value) || 1) : 1;
    add(b.dataset.add, q);
    toast(`Добавлено в корзину · <a href="${ROOT}cart/" class="underline underline-offset-2">Оформить</a>`);
  });
  // +/- количества на странице товара
  document.addEventListener('click', e => {
    const s = e.target.closest('[data-step]'), q = document.querySelector('[data-qty]');
    if (!s || !q) return;  // на странице корзины свои кнопки +/-
    q.value = Math.max(1, (parseInt(q.value) || 1) + +s.dataset.step);
  });

  // Каталог: поиск, сортировка, подкатегории
  const grid = document.querySelector('[data-grid]');
  if (grid) {
    const cards = [...grid.children];
    const search = document.querySelector('[data-search]');
    const sort = document.querySelector('[data-sort]');
    const count = document.querySelector('[data-count]');
    const empty = document.querySelector('[data-empty]');
    const pager = document.querySelector('[data-pager]');
    const pmin = document.querySelector('[data-price-min]'), pmax = document.querySelector('[data-price-max]');
    const preset = document.querySelector('[data-price-reset]');
    // 2 колонки на телефоне — 16, 3–4 колонки — 24: ряды всегда полные
    const mq = matchMedia('(min-width: 768px)');
    let PER = mq.matches ? 24 : 16;
    let chip = 'all';
    const params = new URLSearchParams(location.search);
    if (search && params.get('q')) search.value = params.get('q');
    let page = Math.max(1, parseInt(params.get('page')) || 1);

    function apply(scroll) {
      const q = (search?.value || '').trim().toLowerCase();
      const m = sort?.value || 'order';
      const by = { order: (a, b) => a.dataset.order - b.dataset.order,
                   new: (a, b) => b.dataset.id - a.dataset.id,  // новее = позже добавлен в каталог (больший id)
                   asc: (a, b) => a.dataset.price - b.dataset.price,
                   desc: (a, b) => b.dataset.price - a.dataset.price,
                   name: (a, b) => a.dataset.name.localeCompare(b.dataset.name, 'ru') }[m];
      const lo = +pmin?.value || 0, hi = +pmax?.value || Infinity;
      if (preset) preset.hidden = !(pmin?.value || pmax?.value);
      const matched = cards.filter(c => (!q || c.dataset.name.includes(q)) && (chip === 'all' || c.dataset.cats.split(' ').includes(chip)) && +c.dataset.price >= lo && +c.dataset.price <= hi).sort(by);
      const pages = Math.max(1, Math.ceil(matched.length / PER));
      page = Math.min(page, pages);
      const onPage = new Set(matched.slice((page - 1) * PER, page * PER));
      cards.forEach(c => { c.hidden = !onPage.has(c); });
      cards.slice().sort(by).forEach(c => grid.appendChild(c));
      if (count) count.textContent = matched.length;
      if (empty) empty.hidden = matched.length > 0;
      renderPager(pages);
      const u = new URL(location.href);
      page > 1 ? u.searchParams.set('page', page) : u.searchParams.delete('page');
      history.replaceState(null, '', u);
      if (scroll) grid.closest('main').scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    function renderPager(pages) {
      if (!pager) return;
      if (pages < 2) { pager.innerHTML = ''; return; }
      // 1 … p-1 p p+1 … N
      const nums = [...new Set([1, page - 1, page, page + 1, pages])].filter(n => n >= 1 && n <= pages).sort((a, b) => a - b);
      const btn = 'flex h-10 min-w-10 cursor-pointer items-center justify-center rounded-full px-3 text-[13px] font-semibold transition-colors';
      let html = `<button type="button" data-page="${page - 1}" ${page === 1 ? 'disabled' : ''} class="${btn} border border-ink/15 hover:border-leaf disabled:pointer-events-none disabled:opacity-30" aria-label="Предыдущая страница">←</button>`;
      nums.forEach((n, i) => {
        if (i && n - nums[i - 1] > 1) html += '<span class="px-1 text-ink/40">…</span>';
        html += n === page
          ? `<span aria-current="page" class="${btn} bg-pine-700 text-white">${n}</span>`
          : `<button type="button" data-page="${n}" class="${btn} hover:bg-white">${n}</button>`;
      });
      html += `<button type="button" data-page="${page + 1}" ${page === pages ? 'disabled' : ''} class="${btn} border border-ink/15 hover:border-leaf disabled:pointer-events-none disabled:opacity-30" aria-label="Следующая страница">→</button>`;
      pager.innerHTML = html;
    }
    pager?.addEventListener('click', e => {
      const b = e.target.closest('[data-page]'); if (!b || b.disabled) return;
      page = +b.dataset.page; apply(true);
    });
    mq.addEventListener('change', () => {
      const first = (page - 1) * PER;                // остаёмся на тех же товарах
      PER = mq.matches ? 24 : 16; page = Math.floor(first / PER) + 1; apply();
    });
    search?.addEventListener('input', () => { page = 1; apply(); });
    sort?.addEventListener('change', () => { page = 1; apply(); });
    [pmin, pmax].forEach(f => f?.addEventListener('input', () => { page = 1; apply(); }));
    preset?.addEventListener('click', () => { pmin.value = pmax.value = ''; page = 1; apply(); });
    document.querySelectorAll('[data-chip]').forEach(b => b.addEventListener('click', () => {
      chip = b.dataset.chip; page = 1;
      document.querySelectorAll('[data-chip]').forEach(x => x.setAttribute('aria-pressed', x === b));
      apply();
    }));
    apply();
  }

  // Страница корзины
  const box = document.querySelector('[data-cart]');
  function renderCart() {
    const c = read();
    const ids = Object.keys(c).filter(id => P[id]);
    const total = ids.reduce((s, id) => s + P[id][1] * c[id], 0);
    document.querySelector('[data-cart-empty]').hidden = ids.length > 0;
    document.querySelector('[data-cart-full]').hidden = ids.length === 0;
    box.innerHTML = ids.map(id => {
      const [name, price, img, slug] = P[id];
      return `<li class="flex gap-4 py-4">
        <a href="${ROOT}product/${slug}/" class="h-20 w-20 shrink-0 overflow-hidden rounded-lg bg-white sm:h-24 sm:w-24"><img src="${ROOT}${img}" alt="" class="h-full w-full object-contain p-1.5"></a>
        <div class="flex min-w-0 flex-1 flex-col gap-2 sm:flex-row sm:items-center sm:gap-6">
          <div class="min-w-0 flex-1"><a href="${ROOT}product/${slug}/" class="text-[14px] font-semibold leading-snug hover:text-leaf transition-colors">${name}</a>
            <p class="mt-1 text-[13px] text-ink/60">${fmt(price)} / шт.</p></div>
          <div class="flex flex-wrap items-center gap-3 sm:gap-4">
            <div class="flex items-center rounded-full border border-ink/15">
              <button type="button" data-step="-1" data-id="${id}" class="h-9 w-9 cursor-pointer rounded-full hover:bg-sand-200" aria-label="Меньше">−</button>
              <span class="w-8 text-center text-[14px] font-semibold">${c[id]}</span>
              <button type="button" data-step="1" data-id="${id}" class="h-9 w-9 cursor-pointer rounded-full hover:bg-sand-200" aria-label="Больше">+</button>
            </div>
            <b class="ml-auto text-right text-[15px] sm:ml-0 sm:w-28">${fmt(price * c[id])}</b>
            <button type="button" data-del="${id}" class="cursor-pointer text-ink/40 hover:text-red-700 transition-colors" aria-label="Удалить">✕</button>
          </div>
        </div></li>`;
    }).join('');
    document.querySelectorAll('[data-total]').forEach(el => el.textContent = fmt(total));
  }
  if (box) {
    box.addEventListener('click', e => {
      const s = e.target.closest('[data-step]'), d = e.target.closest('[data-del]');
      if (s) setQty(s.dataset.id, (read()[s.dataset.id] || 0) + +s.dataset.step);
      if (d) setQty(d.dataset.del, 0);
      if (s || d) renderCart();
    });
    renderCart();
    // shortcut: без бэкенда заявка уходит письмом через почтовый клиент; в WP заменить на WooCommerce checkout
    document.querySelector('[data-order]')?.addEventListener('submit', e => {
      e.preventDefault();
      const f = new FormData(e.target), c = read();
      const lines = Object.keys(c).filter(id => P[id]).map(id => `• ${P[id][0]} — ${c[id]} шт. × ${fmt(P[id][1])}`);
      const total = Object.keys(c).filter(id => P[id]).reduce((s, id) => s + P[id][1] * c[id], 0);
      const body = `Заявка с сайта\n\nИмя: ${f.get('name')}\nТелефон: ${f.get('phone')}\nКомментарий: ${f.get('comment') || '—'}\n\n${lines.join('\n')}\n\nИтого: ${fmt(total)}`;
      location.href = `mailto:kazstroitex@list.ru?subject=${encodeURIComponent('Заказ с сайта kazstroitex.kz')}&body=${encodeURIComponent(body)}`;
      document.querySelector('[data-order-ok]').hidden = false;
    });
  }

  // появление карточек при прокрутке
  const io = 'IntersectionObserver' in window && new IntersectionObserver(es => es.forEach(en => {
    if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
  }), { rootMargin: '0px 0px -8% 0px' });
  document.querySelectorAll('.reveal').forEach(el => io ? io.observe(el) : el.classList.add('in'));

  // плавный скролл, как на главной
  if (window.Lenis && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const lenis = new Lenis({ lerp: 0.09, anchors: true });
    const raf = t => { lenis.raf(t); requestAnimationFrame(raf); };
    requestAnimationFrame(raf);
  }

  badge();
  window.lucide?.createIcons();
})();

// Кнопки «Поделиться» в карточке товара
document.querySelectorAll('[data-share]').forEach(b => {
  const url = location.href.split(/[?#]/)[0], t = document.title;
  if (b.dataset.share === 'wa') b.href = 'https://wa.me/?text=' + encodeURIComponent(t + ' ' + url);
  if (b.dataset.share === 'tg') b.href = 'https://t.me/share/url?url=' + encodeURIComponent(url) + '&text=' + encodeURIComponent(t);
  if (b.dataset.share === 'copy') b.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(url); b.querySelector('span').textContent = 'Ссылка скопирована'; } catch { prompt('Ссылка на товар:', url); }
  });
});
