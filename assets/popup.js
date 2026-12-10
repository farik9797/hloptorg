// Попапы-формы: кнопки с data-popup="call" (обратный звонок), "price" (запрос прайса), "offer" (предложение из категории) или "review" (отзыв о товаре).
(() => {
  const EMAIL = 'kazstroitex@list.ru';
  const KINDS = {
    call:  { title: 'Обратный звонок', text: 'Оставьте номер, менеджер перезвонит в рабочее время: Пн–Пт, 9:00–18:00.', subject: 'Обратный звонок с сайта kazstroitex.kz', full: false },
    offer: { title: 'Получить предложение', text: 'Напишите, что нужно и в каком объёме. Рассчитаем цену и срок поставки.', subject: 'Запрос предложения с сайта kazstroitex.kz', full: true },
    price: { title: 'Запросить прайс', text: 'Пришлём прайс и рассчитаем партию с доставкой.', subject: 'Запрос прайса с сайта kazstroitex.kz', full: true },
    review: { title: 'Оставить отзыв', text: 'Отзыв появится на сайте после проверки. Телефон нужен, чтобы уточнить детали, публиковать его не будем.', subject: 'Отзыв о товаре с сайта kazstroitex.kz', full: true, comment: 'Ваш отзыв' },
  };
  const field = (name, label, attrs = '') =>
    `<label class="block"><span class="text-[12px] font-semibold text-ink/70">${label}</span><input name="${name}" ${attrs} class="field mt-1.5"></label>`;

  const d = document.createElement('dialog');
  d.className = 'popup';
  d.setAttribute('data-lenis-prevent', '');
  d.innerHTML = `<form method="dialog" class="relative w-[min(92vw,440px)] rounded-2xl bg-white p-6 text-ink shadow-2xl sm:p-8">
    <button value="close" formnovalidate class="absolute right-3 top-3 flex h-9 w-9 cursor-pointer items-center justify-center rounded-full text-ink/50 hover:bg-sand hover:text-ink transition-colors" aria-label="Закрыть"><i data-lucide="x" class="h-5 w-5"></i></button>
    <h2 data-t class="pr-8 text-[22px] font-bold tracking-tight"></h2>
    <p data-x class="mt-2 text-[13px] leading-relaxed text-ink/70"></p>
    <div data-fields class="mt-5 grid gap-3">
      ${field('name', 'Имя', 'required autocomplete="name"')}
      ${field('phone', 'Телефон', 'type="tel" required autocomplete="tel" placeholder="+7"')}
      <div data-full class="grid gap-3">
        ${field('company', 'Компания', 'autocomplete="organization"')}
        <label class="block"><span data-cl class="text-[12px] font-semibold text-ink/70">Что нужно и сколько</span><textarea name="comment" rows="3" class="field mt-1.5 resize-none"></textarea></label>
      </div>
      <button value="send" class="btn-lift mt-1 inline-flex cursor-pointer items-center justify-center gap-2 rounded-full bg-pine-700 px-6 py-3.5 text-[13px] font-bold text-white hover:bg-pine-900">Отправить</button>
    </div>
    <p data-ok hidden class="mt-5 rounded-xl bg-leaf/10 px-4 py-3 text-[13px] font-semibold text-pine">Открылся почтовый клиент с заявкой. Отправьте письмо, и мы свяжемся с вами.</p>
  </form>`;
  document.body.appendChild(d);
  window.lucide?.createIcons();

  const form = d.querySelector('form');
  let kind = KINDS.call, opener;

  window.addEventListener('click', e => {
    const b = e.target.closest('[data-popup]'); if (!b) return;
    e.preventDefault(); e.stopPropagation();       // раньше Lenis, иначе он прокручивает к якорю
    kind = KINDS[b.dataset.popup] || KINDS.call; opener = b;
    d.querySelector('[data-t]').textContent = kind.title;
    d.querySelector('[data-x]').textContent = kind.text;
    d.querySelector('[data-full]').hidden = !kind.full;
    d.querySelector('[data-cl]').textContent = kind.comment || 'Что нужно и сколько';
    d.querySelector('[data-fields]').hidden = false;
    d.querySelector('[data-ok]').hidden = true;
    b.closest('details')?.removeAttribute('open');  // закрыть мобильное меню
    d.showModal();
    d.querySelector('[name=name]').focus();
    document.documentElement.classList.add('popup-open');
  }, true);

  form.addEventListener('submit', e => {
    if (e.submitter?.value !== 'send') return;      // крестик закрывает через method="dialog"
    e.preventDefault();
    const f = new FormData(form);
    const lines = [`Имя: ${f.get('name')}`, `Телефон: ${f.get('phone')}`];
    if (opener?.dataset.item) lines.unshift(`Товар: ${opener.dataset.item}`, location.href.split(/[?#]/)[0], '');
    if (kind.full) lines.push(`Компания: ${f.get('company') || '—'}`, '', f.get('comment') || '');
    // shortcut: без бэкенда заявка уходит письмом через почтовый клиент; в WP заменить на обработчик формы
    location.href = `mailto:${EMAIL}?subject=${encodeURIComponent(kind.subject)}&body=${encodeURIComponent(kind.title + ' с сайта\n\n' + lines.join('\n'))}`;
    d.querySelector('[data-fields]').hidden = true;
    d.querySelector('[data-ok]').hidden = false;
    form.reset();
  });

  d.addEventListener('click', e => { if (e.target === d) d.close(); });  // клик по фону
  d.addEventListener('close', () => { document.documentElement.classList.remove('popup-open'); opener?.focus(); });
})();
