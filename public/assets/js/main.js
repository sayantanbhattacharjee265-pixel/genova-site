/**
 * Genova site behaviour: sticky header, mobile menu, enquiry pop-up,
 * enquiry form submission and the product catalogue. No dependencies.
 */
(function () {
  'use strict';

  var config = window.GENOVA_CONFIG || {};
  document.documentElement.classList.add('js');

  /* ---------- Sticky header shadow ---------- */
  var header = document.querySelector('.site-header');
  if (header) {
    var onScroll = function () { header.classList.toggle('is-scrolled', window.scrollY > 8); };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  /* ---------- Mobile menu ---------- */
  var toggle = document.querySelector('.site-nav__toggle');
  var menu = document.getElementById('site-menu');
  if (toggle && menu) {
    var setMenu = function (open) {
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
      menu.classList.toggle('is-open', open);
    };
    toggle.addEventListener('click', function () {
      setMenu(toggle.getAttribute('aria-expanded') !== 'true');
    });
    menu.addEventListener('click', function (e) { if (e.target.closest('a, button')) { setMenu(false); } });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { setMenu(false); } });
  }

  /* ---------- Enquiry pop-up ---------- */
  var dialog = document.getElementById('enquiry-dialog');
  var canModal = dialog && typeof dialog.showModal === 'function';

  function openEnquiry(topic) {
    var details = dialog.querySelector('textarea[name="details"]');
    if (topic && details && !details.value) { details.value = 'Product: ' + topic + '\n'; }
    dialog.showModal();
    document.body.classList.add('is-locked');
    var first = dialog.querySelector('input:not([type="hidden"]):not([name="bot-field"])');
    if (first) { first.focus(); }
  }

  if (canModal) {
    document.addEventListener('click', function (e) {
      var trigger = e.target.closest('[data-enquiry]');
      if (!trigger) { return; }
      e.preventDefault();
      openEnquiry(trigger.getAttribute('data-enquiry'));
    });
    dialog.addEventListener('close', function () { document.body.classList.remove('is-locked'); });
    dialog.querySelector('[data-close]').addEventListener('click', function () { dialog.close(); });
    // Click on the backdrop (outside the panel) closes the dialog.
    dialog.addEventListener('click', function (e) { if (e.target === dialog) { dialog.close(); } });
    if (location.hash === '#enquire') { openEnquiry(); }
  }

  /* ---------- Enquiry forms ---------- */
  var EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

  function setError(field, message) {
    var wrap = field.closest('.field');
    if (!wrap) { return; }
    wrap.classList.toggle('is-invalid', !!message);
    field.setAttribute('aria-invalid', message ? 'true' : 'false');
    var slot = wrap.querySelector('.field__error');
    if (slot) { slot.textContent = message || ''; }
  }

  function validate(form) {
    var firstBad = null;
    form.querySelectorAll('[required]').forEach(function (field) {
      var value = field.value.trim();
      var message = '';
      if (!value) { message = 'Please fill in this field.'; }
      else if (field.type === 'email' && !EMAIL.test(value)) { message = 'Please enter a valid email address.'; }
      setError(field, message);
      if (message && !firstBad) { firstBad = field; }
    });
    if (firstBad) { firstBad.focus(); }
    return !firstBad;
  }

  function status(form, kind, text) {
    var slot = form.querySelector('.form__status');
    slot.className = 'form__status' + (kind ? ' is-' + kind : '');
    slot.textContent = text;
  }

  function send(form) {
    var data = new FormData(form);
    if (config.formEndpoint) {
      return fetch(config.formEndpoint, { method: 'POST', body: data, headers: { Accept: 'application/json' } });
    }
    // Netlify Forms: url-encoded post to the site root.
    return fetch('/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams(data).toString()
    });
  }

  document.querySelectorAll('form[data-enquiry-form]').forEach(function (form) {
    form.setAttribute('novalidate', '');
    form.addEventListener('input', function (e) {
      if (e.target.closest('.field.is-invalid')) { setError(e.target, ''); }
    });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      status(form, '', '');
      if (!validate(form)) { return; }
      if (form.querySelector('[name="bot-field"]').value) { return; } // bot trap

      form.classList.add('is-sending');
      send(form)
        .then(function (res) {
          if (!res.ok) { throw new Error('HTTP ' + res.status); }
          form.reset();
          status(form, 'success', 'Thank you. Your enquiry has reached Genova. We will reply to you soon.');
        })
        .catch(function () {
          var fallback = config.contactEmail
            ? ' Please email us at ' + config.contactEmail + '.'
            : ' Please try again shortly.';
          status(form, 'error', 'Sorry, your enquiry could not be sent.' + fallback);
        })
        .then(function () { form.classList.remove('is-sending'); });
    });
  });

  /* ---------- Catalogue: category filter, shown a page at a time ---------- */
  // Without JS every product is listed; with JS, PAGE at a time, plus "Show more" / "View all".
  var catalogue = document.querySelector('[data-catalogue]');
  if (catalogue) {
    var PAGE = 12;
    var products = Array.prototype.slice.call(catalogue.children);
    var chips = document.querySelectorAll('[data-filter]');
    var countLine = document.querySelector('[data-catalogue-count]');
    var more = document.querySelector('[data-catalogue-more]');
    var moreBtn = more.querySelector('[data-more]');
    var allBtn = more.querySelector('[data-all]');
    var group = 'all';
    var limit = PAGE;

    var render = function () {
      var matches = products.filter(function (p) {
        return group === 'all' || p.getAttribute('data-category') === group;
      });
      products.forEach(function (p) { p.hidden = true; });
      matches.forEach(function (p, i) { p.hidden = i >= limit; });
      var shown = Math.min(limit, matches.length);
      var left = matches.length - shown;
      countLine.textContent = 'Showing ' + shown + ' of ' + matches.length + ' products';
      more.hidden = left === 0;
      moreBtn.textContent = 'Show ' + Math.min(PAGE, left) + ' more';
      allBtn.textContent = 'View all ' + matches.length;
    };

    var choose = function (chip) {
      group = chip.getAttribute('data-filter');
      limit = PAGE;
      chips.forEach(function (c) { c.setAttribute('aria-pressed', String(c === chip)); });
      render();
    };

    chips.forEach(function (chip) { chip.addEventListener('click', function () { choose(chip); }); });
    moreBtn.addEventListener('click', function () {
      var first = products.filter(function (p) { return p.hidden; })[0];
      limit += PAGE;
      render();
      // Keep keyboard users in place: move focus to the first newly shown product.
      if (first && !first.hidden) { first.setAttribute('tabindex', '-1'); first.focus({ preventScroll: true }); }
    });
    allBtn.addEventListener('click', function () { limit = Infinity; render(); });

    // Links such as products.html#c-bottle-wine open the catalogue on that category.
    var fromHash = function () {
      var chip = location.hash && document.getElementById(location.hash.slice(1));
      if (chip && chip.hasAttribute('data-filter')) {
        choose(chip);
        document.getElementById('catalogue').scrollIntoView();
      }
    };
    render();
    fromHash();
    window.addEventListener('hashchange', fromHash);
  }

  /* ---------- Production line (About): mark the station being read ---------- */
  var stationLinks = [].slice.call(document.querySelectorAll('.stations__link'));
  if (stationLinks.length && 'IntersectionObserver' in window) {
    var mark = function (id) {
      stationLinks.forEach(function (a) {
        if (a.getAttribute('href') === '#' + id) { a.setAttribute('aria-current', 'step'); }
        else { a.removeAttribute('aria-current'); }
      });
    };
    var stationObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { mark(e.target.id); } });
    }, { rootMargin: '-40% 0px -55% 0px' });
    stationLinks.forEach(function (a) {
      var step = document.getElementById(a.getAttribute('href').slice(1));
      if (step) { stationObserver.observe(step); }
    });
    mark(stationLinks[0].getAttribute('href').slice(1));
  }
})();
