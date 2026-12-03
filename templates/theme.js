// Local theme preference only; no network requests.
(() => {
  const key = 'mby-theme';
  const root = document.documentElement;
  let theme = 'dark';
  try { if (localStorage.getItem(key) === 'light') theme = 'light'; } catch {}
  function apply() {
    root.dataset.theme = theme;
    const button = document.getElementById('theme-toggle');
    if (button) { button.textContent = theme === 'dark' ? 'Light mode' : 'Dark mode'; }
  }
  apply();
  document.addEventListener('DOMContentLoaded', () => {
    apply();
    const button = document.getElementById('theme-toggle');
    if (button) button.addEventListener('click', () => {
      theme = theme === 'dark' ? 'light' : 'dark';
      try { localStorage.setItem(key, theme); } catch {}
      apply();
    });
  });
})();
