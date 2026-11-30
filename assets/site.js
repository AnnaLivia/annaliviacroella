(() => {
  const root = document.documentElement;
  const themeButton = document.querySelector('.theme-toggle');
  const menuButton = document.querySelector('.menu-toggle');
  const navigation = document.querySelector('.site-nav');
  const storage = {
    get() { try { return localStorage.getItem('academic-theme'); } catch { return null; } },
    set(value) { try { localStorage.setItem('academic-theme', value); } catch {} }
  };
  function applyTheme(theme) {
    root.dataset.theme = theme;
    themeButton.setAttribute('aria-label', `Switch to ${theme === 'dark' ? 'light' : 'dark'} theme`);
    themeButton.setAttribute('aria-pressed', String(theme === 'dark'));
  }
  applyTheme(storage.get() === 'dark' ? 'dark' : 'light');
  themeButton.hidden = false;
  themeButton.addEventListener('click', () => {
    const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
    applyTheme(next);
    storage.set(next);
  });
  menuButton.hidden = false;
  root.classList.add('has-js');
  function closeMenu() {
    menuButton.setAttribute('aria-expanded', 'false');
    navigation.classList.remove('is-open');
  }
  menuButton.addEventListener('click', () => {
    const open = menuButton.getAttribute('aria-expanded') !== 'true';
    menuButton.setAttribute('aria-expanded', String(open));
    navigation.classList.toggle('is-open', open);
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menuButton.getAttribute('aria-expanded') === 'true') {
      closeMenu(); menuButton.focus();
    }
  });
  navigation.addEventListener('click', event => { if (event.target.closest('a')) closeMenu(); });
  const search = document.querySelector('#publication-search');
  if (search) {
    const publications = [...document.querySelectorAll('[data-publication]')];
    const count = document.querySelector('#publication-count');
    search.addEventListener('input', () => {
      const query = search.value.trim().toLocaleLowerCase(); let visible = 0;
      publications.forEach(item => {
        item.hidden = !item.textContent.toLocaleLowerCase().includes(query);
        if (!item.hidden) visible++;
      });
      count.textContent = `${visible} ${visible === 1 ? 'publication' : 'publications'}`;
    });
  }
})();
