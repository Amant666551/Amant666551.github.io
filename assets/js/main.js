(function () {
  'use strict';

  var STORAGE_KEY = 'theme';
  var MODES = ['auto', 'light', 'dark'];
  var LABELS = { auto: 'Auto', light: 'Light', dark: 'Dark' };
  var root = document.documentElement;

  function readMode() {
    try {
      var stored = localStorage.getItem(STORAGE_KEY);
      return stored === 'light' || stored === 'dark' ? stored : 'auto';
    } catch (e) {
      return 'auto';
    }
  }

  function updateToggle(mode) {
    var button = document.getElementById('theme-toggle');
    if (!button) return;
    var next = MODES[(MODES.indexOf(mode) + 1) % MODES.length];
    button.dataset.mode = mode;
    button.setAttribute('aria-label', 'Color theme: ' + mode + '. Activate to switch to ' + next + '.');
    var label = button.querySelector('.theme-toggle__label');
    if (label) label.textContent = LABELS[mode];
  }

  function applyMode(mode) {
    if (mode === 'auto') {
      root.removeAttribute('data-theme');
    } else {
      root.dataset.theme = mode;
    }
    try {
      if (mode === 'auto') {
        localStorage.removeItem(STORAGE_KEY);
      } else {
        localStorage.setItem(STORAGE_KEY, mode);
      }
    } catch (e) {
      /* Storage unavailable: the theme still applies for this page view. */
    }
    updateToggle(mode);
  }

  function initTheme() {
    updateToggle(readMode());
    var button = document.getElementById('theme-toggle');
    if (!button) return;
    button.addEventListener('click', function () {
      var current = readMode();
      var next = MODES[(MODES.indexOf(current) + 1) % MODES.length];
      applyMode(next);
    });
  }

  function initYear() {
    var year = document.getElementById('year');
    if (year) year.textContent = String(new Date().getFullYear());
  }

  function initScrollSpy() {
    var links = Array.prototype.slice.call(document.querySelectorAll('.topbar__nav a[href^="#"]'));
    if (!links.length) return;

    var byId = {};
    var sections = [];
    links.forEach(function (link) {
      var id = link.getAttribute('href').slice(1);
      var section = document.getElementById(id);
      if (section) {
        byId[id] = link;
        sections.push(section);
      }
    });
    if (!sections.length) return;

    function setActive(id) {
      links.forEach(function (link) {
        var active = link === byId[id];
        link.classList.toggle('is-active', active);
        if (active) {
          link.setAttribute('aria-current', 'true');
        } else {
          link.removeAttribute('aria-current');
        }
      });
    }

    var ticking = false;

    function update() {
      ticking = false;
      var line = window.innerHeight * 0.35;
      var current = sections[0].id;
      for (var i = 0; i < sections.length; i++) {
        if (sections[i].getBoundingClientRect().top <= line) {
          current = sections[i].id;
        }
      }
      var doc = document.documentElement;
      if (window.innerHeight + window.pageYOffset >= doc.scrollHeight - 2) {
        current = sections[sections.length - 1].id;
      }
      setActive(current);
    }

    function requestUpdate() {
      if (!ticking) {
        ticking = true;
        window.requestAnimationFrame(update);
      }
    }

    window.addEventListener('scroll', requestUpdate, { passive: true });
    window.addEventListener('resize', requestUpdate);
    update();
  }

  function initEmailReveal() {
    var button = document.getElementById('email-toggle');
    var panel = document.getElementById('email-reveal');
    if (!button || !panel) return;

    var user = button.getAttribute('data-user');
    var domain = button.getAttribute('data-domain');
    if (user && domain && !panel.firstChild) {
      var address = user + '@' + domain;
      var link = document.createElement('a');
      link.href = 'mailto:' + address;
      link.textContent = address;
      panel.appendChild(link);
    }

    function setOpen(open) {
      panel.hidden = !open;
      button.setAttribute('aria-expanded', open ? 'true' : 'false');
    }

    button.addEventListener('click', function () {
      setOpen(panel.hidden);
    });

    panel.addEventListener('keydown', function (event) {
      if (event.key === 'Escape') {
        setOpen(false);
        button.focus();
      }
    });
  }

  function initBeyond() {
    var toggle = document.getElementById('beyond-toggle');
    var panel = document.getElementById('beyond-gallery-panel');
    if (!toggle || !panel) return;

    var track = document.getElementById('beyond-gallery');
    var prev = panel.querySelector('.gallery__nav--prev');
    var next = panel.querySelector('.gallery__nav--next');
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    function step() {
      var item = track && track.querySelector('.gallery__item');
      if (!item) return 0;
      var styles = window.getComputedStyle(track);
      var gap = parseFloat(styles.columnGap || styles.gap) || 0;
      return item.getBoundingClientRect().width + gap;
    }

    function update() {
      if (!track) return;
      var max = track.scrollWidth - track.clientWidth;
      if (prev) prev.disabled = track.scrollLeft <= 4;
      if (next) next.disabled = track.scrollLeft >= max - 4;
    }

    function scrollByStep(direction) {
      if (!track) return;
      track.scrollBy({ left: direction * step(), behavior: reduce ? 'auto' : 'smooth' });
    }

    function setOpen(open) {
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      panel.hidden = !open;
      if (open) update();
    }

    toggle.addEventListener('click', function () {
      setOpen(toggle.getAttribute('aria-expanded') !== 'true');
    });

    panel.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && !panel.hidden) {
        setOpen(false);
        toggle.focus();
      }
    });

    if (track) {
      if (prev) prev.addEventListener('click', function () { scrollByStep(-1); });
      if (next) next.addEventListener('click', function () { scrollByStep(1); });
      track.addEventListener('scroll', update, { passive: true });
      window.addEventListener('resize', update);
      update();
    }
  }

  function init() {
    initTheme();
    initEmailReveal();
    initBeyond();
    initYear();
    initScrollSpy();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
