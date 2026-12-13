// Entrance reveals and the torch spotlight on #parts. Nothing here runs under reduced motion,
// and without this file every element is simply visible.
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
