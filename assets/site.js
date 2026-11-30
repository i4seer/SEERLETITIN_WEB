const button = document.querySelector('.menu-btn');
const navigation = document.querySelector('#main-nav');
const familyMenu = document.querySelector('.family-mobile');

if (button && navigation) {
  function setMenu(open) {
    button.setAttribute('aria-expanded', String(open));
    button.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
    navigation.classList.toggle('open', open);
  }
  button.addEventListener('click', () => {
    const open = button.getAttribute('aria-expanded') !== 'true';
    if (open && familyMenu) familyMenu.open = false;
    setMenu(open);
  });
  document.addEventListener('click', event => {
    if (!button.contains(event.target) && !navigation.contains(event.target)) setMenu(false);
    if (familyMenu && !familyMenu.contains(event.target)) familyMenu.open = false;
  });
  navigation.addEventListener('click', event => {
    if (event.target.closest('a')) setMenu(false);
  });
  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    if (navigation.classList.contains('open')) {
      setMenu(false);
      button.focus();
    } else if (familyMenu && familyMenu.open) {
      familyMenu.open = false;
      familyMenu.querySelector('summary').focus();
    }
  });
  window.matchMedia('(max-width: 900px)').addEventListener('change', () => setMenu(false));
  if (familyMenu) familyMenu.addEventListener('toggle', () => {
    if (familyMenu.open) setMenu(false);
  });
}
