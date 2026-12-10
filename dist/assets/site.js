'use strict';

const menuButton = document.querySelector('.menu-button');
const mobileMenu = document.querySelector('.mobile-nav');

function setMenu(open) {
  mobileMenu.hidden = !open;
  menuButton.setAttribute('aria-expanded', String(open));
  menuButton.setAttribute('aria-label', open ? 'Закрыть меню' : 'Открыть меню');
}

menuButton.addEventListener('click', () => setMenu(mobileMenu.hidden));
mobileMenu.addEventListener('click', event => {
  if (event.target.closest('a')) setMenu(false);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && !mobileMenu.hidden) {
    setMenu(false);
    menuButton.focus();
  }
});
matchMedia('(min-width: 1121px)').addEventListener('change', event => {
  if (event.matches) setMenu(false);
});

function configureDialog(id, opener) {
  const dialog = document.querySelector(id);
  let trigger;

  for (const link of document.querySelectorAll(opener)) {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || !dialog.showModal) return;
      event.preventDefault();
      trigger = link;
      dialog.showModal();
      dialog.querySelector('input')?.focus();
    });
  }

  dialog.querySelector('.dialog__close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target === dialog) dialog.close();
  });
  dialog.addEventListener('close', () => {
    if (trigger?.getClientRects().length) trigger.focus();
  });
}

configureDialog('#booking', '[data-book]');
configureDialog('#search-dialog', '[data-search-open]');

const normalize = value => value.trim().toLocaleLowerCase('ru').replaceAll('ё', 'е');
const termsOf = value => normalize(value).split(/\s+/).filter(Boolean);
const matches = (text, terms) => terms.every(term => normalize(text).includes(term));

for (const scope of document.querySelectorAll('[data-filter-scope]')) {
  const field = scope.querySelector('[data-filter]');
  const groups = [...scope.querySelectorAll('.filter-group')];
  const entries = [...scope.querySelectorAll('.service-card,.service-list li,.doctor-card,.price-row')];
  const originalStates = new Map(groups.filter(group => group.tagName === 'DETAILS').map(group => [group, group.open]));
  function applyFilter() {
    const terms = termsOf(field.value);
    let count = 0;
    for (const entry of entries) {
      const priceCategory = entry.closest('.price-group')?.querySelector('summary').textContent ?? '';
      entry.hidden = !matches(`${entry.textContent} ${entry.dataset.match ?? ''} ${priceCategory}`, terms);
      if (!entry.hidden) count++;
    }
    for (const group of groups) {
      group.hidden = Boolean(terms.length) && !group.querySelector('.service-card:not([hidden]),.service-list li:not([hidden]),.price-row:not([hidden])');
      const details = group.matches('details') ? group : group.querySelector('details');
      if (details) {
        if (!originalStates.has(details)) originalStates.set(details, details.open);
        details.open = terms.length ? !group.hidden : originalStates.get(details);
      }
    }
    scope.querySelector('.filter-empty').hidden = count !== 0;
  }
  field.addEventListener('input', applyFilter);

  if (scope.dataset.filterScope === 'team') {
    const doctor = new URLSearchParams(location.search).get('doctor');
    if (doctor) {
      field.value = doctor;
      applyFilter();
    }
  }
}

let searchIndex;
function loadSearchIndex() {
  searchIndex ??= fetch('/assets/search.json').then(response => {
    if (!response.ok) throw new Error('Search index unavailable');
    return response.json();
  }).catch(error => {
    searchIndex = undefined;
    throw error;
  });
  return searchIndex;
}

for (const input of document.querySelectorAll('[data-site-search]')) {
  const resultBox = input.closest('.dialog__body,.search-page').querySelector('.search-results');
  let revision = 0;
  input.addEventListener('input', async () => {
    const request = ++revision;
    const terms = termsOf(input.value);
    resultBox.replaceChildren();
    if (!terms.length) return;
    try {
      const index = await loadSearchIndex();
      if (request !== revision) return;
      const results = index.filter(item => matches(`${item.title} ${item.keywords ?? ''}`, terms)).slice(0, 12);
      for (const result of results) {
        const link = document.createElement('a');
        link.href = result.url;
        link.textContent = result.title;
        const label = document.createElement('small');
        label.textContent = result.kind;
        link.append(label);
        resultBox.append(link);
      }
      if (!results.length) resultBox.textContent = 'Совпадений нет. Попробуйте другой запрос.';
    } catch {
      if (request === revision) resultBox.textContent = 'Поиск временно недоступен.';
    }
  });
}

const story = document.querySelector('[data-scroll-story]');
if (story) {
  const video = story.querySelector('[data-scroll-video]');
  const stage = story.querySelector('.hero-stage');
  const motionPreference = matchMedia('(prefers-reduced-motion: reduce)');
  const saveData = navigator.connection?.saveData;
  let pending = false;
  let hasLoaded = false;

  async function enableVideo() {
    if (saveData || motionPreference.matches || hasLoaded) return;
    hasLoaded = true;
    try {
      // A complete local blob lets the browser seek in both directions even
      // when the static host doesn't serve byte range requests.
      const response = await fetch(video.dataset.src);
      if (!response.ok) return;
      video.preload = 'auto';
      video.src = URL.createObjectURL(await response.blob());
      video.load();
    } catch {
      // The poster remains visible when the video can't load.
    }
  }

  function updateFrame() {
    pending = false;
    if (!story.classList.contains('is-scroll-ready')) return;
    const limits = story.getBoundingClientRect();
    const pin = parseFloat(getComputedStyle(stage).top) || 0;
    const travel = Math.max(limits.height - stage.offsetHeight, Math.min(400, stage.offsetHeight * .72));
    const progress = Math.max(0, Math.min(1, (pin - limits.top) / travel));
    story.style.setProperty('--progress', progress.toFixed(3));
    const time = progress * Math.max(0, video.duration - 1 / 24);
    if (video.readyState >= 2 && !video.seeking && Math.abs(video.currentTime - time) >= 1 / 48) {
      video.currentTime = time;
    }
  }

  function scheduleFrame() {
    if (!pending) {
      pending = true;
      requestAnimationFrame(updateFrame);
    }
  }

  function applyPreference() {
    const ready = !motionPreference.matches && !saveData && video.readyState >= 2 && !video.error;
    story.classList.toggle('is-scroll-ready', Boolean(ready));
    story.classList.toggle('is-showing-frame', Boolean(ready));
    if (ready) scheduleFrame();
    else enableVideo();
  }

  video.addEventListener('loadeddata', applyPreference);
  video.addEventListener('seeked', scheduleFrame);
  video.addEventListener('error', applyPreference);
  window.addEventListener('scroll', scheduleFrame, { passive: true });
  window.addEventListener('resize', scheduleFrame);
  motionPreference.addEventListener('change', applyPreference);
  enableVideo();
}
