// The lightbox, the entrance reveals and the torch spotlight on #parts. Reveals and spotlight
// do not run under reduced motion, and without this file every element is simply visible.
const box = document.querySelector('dialog.lightbox');
if (box) {
  const shown = box.querySelector('img');
  const [title, note] = [box.querySelector('h2'), box.querySelector('p')];
  const open = (img, head, line, item) => {
    shown.src = img.currentSrc || img.src;
    shown.alt = img.alt || head;
    title.textContent = head;
    note.textContent = line;
    box.classList.toggle('is-item', item);
    box.showModal();
  };
  document.querySelectorAll('.map .zoom').forEach(b => b.addEventListener('click', () => {
    const map = b.closest('.map');
    open(b.querySelector('img'), map.querySelector('h3').textContent, map.querySelector('p').textContent, false);
  }));
  document.querySelectorAll('.light-item').forEach(b => b.addEventListener('click', () => open(
    b.querySelector('img'), b.querySelector('.light-item__name').textContent, b.querySelector('.light-item__level').textContent, true)));
  // the body fills the dialog, so a click on the dialog itself is a click on the backdrop
  box.addEventListener('click', e => { if (e.target === box) box.close(); });
}

if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
  // watch the list, not the items: a clipped item would never report itself as visible
  const io = new IntersectionObserver(entries => entries.forEach(e => {
    if (!e.isIntersecting) return;
    e.target.classList.add('is-in');
    io.unobserve(e.target);
  }), { rootMargin: '0px 0px -10% 0px' });
  document.querySelectorAll('#parts .contents, #textures .grid').forEach(el => { el.classList.add('reveal'); io.observe(el); });

  if (matchMedia('(hover: hover) and (pointer: fine)').matches) {
    document.querySelectorAll('#parts .contents > li').forEach(li => li.addEventListener('pointermove', e => {
      const r = li.getBoundingClientRect();
      li.style.setProperty('--mx', `${e.clientX - r.left}px`);
      li.style.setProperty('--my', `${e.clientY - r.top}px`);
    }));
  }
}
