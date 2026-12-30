document.documentElement.classList.add('js');

addEventListener('DOMContentLoaded', () => {
  const button = document.querySelector('.menu-button');
  const menu = document.querySelector('.menu');
  const setOpen = (open) => {
    menu.classList.toggle('open', open);
    button.setAttribute('aria-expanded', String(open));
  };
  button.addEventListener('click', () => setOpen(!menu.classList.contains('open')));
  menu.addEventListener('click', (e) => e.target.closest('a') && setOpen(false));
  addEventListener('click', (e) => {
    if (!e.target.closest('.menu, .menu-button')) setOpen(false);
  });
  addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && menu.classList.contains('open')) {
      setOpen(false);
      button.focus();
    }
  });

  // Changing language keeps your place on the page.
  const languages = document.querySelector('.languages');
  languages.addEventListener('click', (e) => {
    const a = e.target.closest('a');
    if (a) a.hash = location.hash;
  });
  addEventListener('click', (e) => {
    if (!languages.contains(e.target)) languages.open = false;
  });
  addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && languages.open) {
      languages.open = false;
      languages.querySelector('summary').focus();
    }
  });

  const toc = document.querySelector('.toc');
  if (toc) contents(toc);
});

// The manual's contents: folded away on small screens, and marks the section
// being read on large ones.
function contents(toc) {
  const wide = matchMedia('(min-width: 60.0625em)');
  const fold = () => { toc.open = wide.matches; };
  fold();
  toc.classList.add('ready');
  wide.addEventListener('change', fold);
  toc.addEventListener('click', (e) => {
    if (e.target.closest('a') && !wide.matches) toc.open = false;
  });
  const links = [...toc.querySelectorAll('a')];
  const sections = links.map((a) => document.querySelector(a.hash));
  const mark = () => {
    let at = sections.findLastIndex((s) => s.getBoundingClientRect().top < innerHeight * 0.3);
    if (innerHeight + scrollY >= document.body.scrollHeight - 4) at = sections.length - 1;
    links.forEach((a, i) => {
      if (i === Math.max(0, at)) a.setAttribute('aria-current', 'true');
      else a.removeAttribute('aria-current');
    });
  };
  addEventListener('scroll', mark, { passive: true });
  mark();
}
