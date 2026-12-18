(() => {
  'use strict';

  const root = document.documentElement;
  const nav = document.getElementById('navbar');
  const navToggle = document.querySelector('[data-nav-toggle]');
  const navPanel = document.getElementById('navbarNav');
  const themeToggle = document.getElementById('light-toggle');
  const progress = document.getElementById('progress');
  const backToTop = document.getElementById('back-to-top');

  if (navToggle && navPanel) {
    navToggle.addEventListener('click', () => {
      const expanded = navToggle.getAttribute('aria-expanded') === 'true';
      navToggle.setAttribute('aria-expanded', String(!expanded));
      navToggle.classList.toggle('collapsed', expanded);
      navPanel.classList.toggle('is-open', !expanded);
    });

    navPanel.addEventListener('click', (event) => {
      if (event.target.closest('a') && window.matchMedia('(max-width: 991.98px)').matches) {
        navToggle.setAttribute('aria-expanded', 'false');
        navToggle.classList.add('collapsed');
        navPanel.classList.remove('is-open');
      }
    });

    document.addEventListener('keydown', (event) => {
      if (
        event.key === 'Escape' &&
        navToggle.getAttribute('aria-expanded') === 'true' &&
        window.matchMedia('(max-width: 991.98px)').matches
      ) {
        navToggle.setAttribute('aria-expanded', 'false');
        navToggle.classList.add('collapsed');
        navPanel.classList.remove('is-open');
        navToggle.focus();
      }
    });
  }

  if (themeToggle) {
    const applyTheme = (theme) => {
      root.setAttribute('data-theme', theme);
      themeToggle.setAttribute('aria-pressed', String(theme === 'dark'));
      try {
        localStorage.setItem('site-theme', theme);
      } catch (_) {
        // Theme still works for the current page when storage is unavailable.
      }
    };

    themeToggle.addEventListener('click', () => {
      applyTheme(root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark');
    });
    themeToggle.setAttribute('aria-pressed', String(root.getAttribute('data-theme') === 'dark'));
  }

  const updateScrollUI = () => {
    const scrollable = document.documentElement.scrollHeight - window.innerHeight;
    const ratio = scrollable > 0 ? window.scrollY / scrollable : 0;

    if (progress) {
      progress.max = 1;
      progress.value = Math.min(1, Math.max(0, ratio));
    }
    if (backToTop) {
      backToTop.hidden = window.scrollY < 400;
    }
  };

  window.addEventListener('scroll', updateScrollUI, { passive: true });
  window.addEventListener('resize', updateScrollUI);
  updateScrollUI();

  if (backToTop) {
    backToTop.addEventListener('click', () => {
      window.scrollTo({ top: 0, behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    });
  }
})();
