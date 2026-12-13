// The "Parts" word is a button: a click opens or shuts the menu, the page does not move.
// Hover and focus still open it (system.css); .is-closed overrides that until the pointer or focus leaves.
const btn = document.querySelector('.nav__item > button.nav__link');
const item = btn?.parentElement;
const menu = item?.querySelector('.nav__menu');
if (menu) {
  const set = open => btn.setAttribute('aria-expanded', String(open));
  btn.addEventListener('click', () => {
    // phone and tablet: the same as the chevron system.js adds beside the word
    if (btn.closest('.nav.is-open')) {
      item.querySelector('.nav__expand')?.click();
      set(item.classList.contains('is-expanded'));
      return;
    }
    const shut = getComputedStyle(menu).visibility === 'visible';
    item.classList.toggle('is-closed', shut);
    btn.focus(); // Safari does not focus a clicked button, and focus is what holds the menu open
    set(!shut);
  });
  const reset = () => { item.classList.remove('is-closed'); set(false); };
  item.addEventListener('mouseleave', () => { if (!item.contains(document.activeElement)) reset(); });
  item.addEventListener('focusout', e => { if (!item.contains(e.relatedTarget)) reset(); });
}
