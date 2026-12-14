// #compare: the range moves the split, the buttons swap the pair of screenshots
const ba = document.querySelector('.ba');
if (ba) {
  const range = ba.querySelector('input');
  const before = ba.querySelector('.ba__before');
  const after = ba.querySelector('.ba__after');
  // set through CSSOM, which the CSP allows (a style attribute in the HTML it would not)
  const move = () => ba.style.setProperty('--pos', `${range.value}%`);
  range.addEventListener('input', move);
  move(); // the browser may restore the slider's value on reload
  const scenes = ba.querySelectorAll('[data-scene]');
  scenes.forEach(b => b.addEventListener('click', () => {
    const { scene, on } = b.dataset;
    before.src = `img/compare/${scene}-off.webp`;
    before.alt = b.dataset.before;
    after.src = `img/compare/${scene}-${on}.webp`;
    after.alt = b.dataset.after;
    scenes.forEach(o => o.setAttribute('aria-pressed', String(o === b)));
  }));
}
