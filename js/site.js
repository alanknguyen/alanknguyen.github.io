(() => {
  const root = document.documentElement;

  // theme: light unless the visitor picked dark
  const toggle = document.querySelector('[data-theme-toggle]');
  const theme = () => root.dataset.theme || 'light';
  const relabel = () => {
    if (!toggle) return;
    const label = theme() === 'dark' ? 'Switch to light mode' : 'Switch to dark mode';
    toggle.setAttribute('aria-label', label);
    toggle.title = label;
  };
  toggle?.addEventListener('click', () => {
    const next = theme() === 'dark' ? 'light' : 'dark';
    root.dataset.theme = next;
    try { localStorage.setItem('theme', next); } catch {}
    relabel();
  });
  relabel();

  // mail links are assembled here so the address isn't sitting in the page source
  document.querySelectorAll('a[data-mail-user]:not(.notes-errata)').forEach((a) => {
    const subject = a.dataset.mailSubject ? `?subject=${encodeURIComponent(a.dataset.mailSubject)}` : '';
    a.href = `mailto:${a.dataset.mailUser}@${a.dataset.mailDomain}${subject}`;
  });

  // footer date follows the page's last-modified time (GitHub Pages sends it with every deploy)
  const updated = document.getElementById('updated');
  const modified = new Date(document.lastModified);
  if (updated && !Number.isNaN(modified.getTime())) {
    updated.textContent = `Updated ${modified.toLocaleString('en-US', { month: 'long', year: 'numeric' })}`;
  }

  // touch screens can't hover, so a tap flips "(Alan)" instead
  if (!matchMedia('(hover: hover)').matches) {
    document.querySelectorAll('.flip').forEach((el) => el.addEventListener('click', () => el.classList.toggle('flipped')));
  }

  // news: the first few items show; a link under the dates opens the rest
  document.querySelectorAll('ul[data-show]').forEach((list) => {
    const older = [...list.children].slice(Number(list.dataset.show));
    if (!older.length) return;
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'list-more tri-toggle';
    btn.setAttribute('aria-controls', list.id);
    const set = (open) => {
      older.forEach((li) => { li.hidden = !open; });
      btn.setAttribute('aria-expanded', String(open));
      const label = open ? 'Show less' : 'Show more';
      btn.setAttribute('aria-label', label);
      btn.title = label;
    };
    btn.addEventListener('click', () => set(btn.getAttribute('aria-expanded') !== 'true'));
    set(false);
    const title = list.closest('section')?.querySelector('h2');   // the triangle sits beside the section title
    if (title) title.append(btn); else list.after(btn);
  });

  // figure strips, bibtex and more-info blocks under an entry; data-swap hides another block while one is open
  // buttons sharing a data-reveal-group open one at a time (e.g. the Figures panels)
  const closers = {};
  document.querySelectorAll('[data-reveal]').forEach((btn) => {
    const target = document.getElementById(btn.dataset.reveal);
    if (!target) return;
    const swap = btn.dataset.swap && document.getElementById(btn.dataset.swap);
    const closedLabel = btn.getAttribute('aria-label') || btn.textContent;   // data-label-open: the label while the block is open
    const sync = () => {
      btn.setAttribute('aria-expanded', String(!target.hidden));
      if (btn.dataset.labelOpen) {
        const label = target.hidden ? closedLabel : btn.dataset.labelOpen;
        if (btn.classList.contains('tri-toggle')) { btn.setAttribute('aria-label', label); btn.title = label; } else btn.textContent = label;
      }
      if (swap) swap.hidden = !target.hidden;
    };
    // a link to something inside a closed block (e.g. #teaching) opens it
    if (target.hidden && location.hash.length > 1 && target.querySelector(location.hash.replace(/[^\w#-]/g, ''))) target.hidden = false;
    sync();
    const group = btn.dataset.revealGroup;
    const close = () => {
      if (target.hidden) return;
      target.hidden = true;
      target.querySelectorAll('video').forEach((v) => v.pause());
      sync();
    };
    if (group) (closers[group] ||= []).push(close);
    btn.addEventListener('click', () => {
      if (target.hidden && group) closers[group].forEach((c) => c());
      if (target.hidden) target.hidden = false; else close();
      sync();
    });
  });

  // note pickers: one entry, several notes; the choice sets the panel, Read and Errata links
  document.querySelectorAll('[data-note-picker]').forEach((picker) => {
    const select = picker.querySelector('select');
    const entry = picker.closest('.entry');
    const show = () => {
      const opt = select.selectedOptions[0];
      select.querySelectorAll('option').forEach((o) => { document.getElementById(o.value).hidden = o !== opt; });
      entry.querySelectorAll('[data-note-link]').forEach((a) => { a.href = opt.dataset.href; });
      const errata = entry.querySelector('[data-note-errata]');
      if (errata) errata.href = `mailto:${errata.dataset.mailUser}@${errata.dataset.mailDomain}?subject=${encodeURIComponent(`Erratum: ${opt.dataset.title}`)}`;
    };
    select.addEventListener('change', show);
    show();
  });

  // thumbnails: still image, swapped for its gif while the entry is hovered or focused
  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.querySelectorAll('.thumb img[data-gif]').forEach((img) => {
    const still = img.getAttribute('src');
    const entry = img.closest('.entry') || img;
    const on = () => { if (!reduceMotion) img.src = img.dataset.gif; };
    const off = () => { img.src = still; };
    entry.addEventListener('mouseenter', on);
    entry.addEventListener('mouseleave', off);
    entry.addEventListener('focusin', on);
    entry.addEventListener('focusout', (e) => { if (!entry.contains(e.relatedTarget)) off(); });

    // fetch the gif once the entry is close, so the first hover doesn't wait on it
    if ('IntersectionObserver' in window) {
      const io = new IntersectionObserver(([e]) => {
        if (!e.isIntersecting) return;
        new Image().src = img.dataset.gif;
        io.disconnect();
      }, { rootMargin: '200px' });
      io.observe(entry);
    }
  });
})();
