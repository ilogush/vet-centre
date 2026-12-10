'use strict';

function configureDialog(id, opener) {
  const dialog = document.querySelector(id);
  let trigger;

  for (const control of document.querySelectorAll(opener)) {
    control.addEventListener('click', event => {
      const modified = event.ctrlKey || event.metaKey || event.shiftKey || event.altKey;
      if ((control.matches('a') && modified) || !dialog.showModal) return;
      event.preventDefault();
      const parentDialog = control.closest('dialog[open]');
      trigger = parentDialog
        ? document.querySelector(`[aria-controls="${parentDialog.id}"]`)
        : control;
      parentDialog?.close();
      dialog.showModal();
      if (control.hasAttribute('aria-expanded')) control.setAttribute('aria-expanded', 'true');
    });
  }

  dialog.querySelector('.dialog__close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target.matches('[data-dialog-backdrop]')) {
      dialog.close();
      return;
    }
    if (event.target !== dialog) return;
    const bounds = dialog.getBoundingClientRect();
    if (event.clientX < bounds.left || event.clientX >= bounds.right ||
        event.clientY < bounds.top || event.clientY >= bounds.bottom) dialog.close();
  });
  dialog.addEventListener('close', () => {
    if (trigger?.getAttribute('aria-controls') === dialog.id) trigger.setAttribute('aria-expanded', 'false');
    if (!document.querySelector('dialog[open]') && trigger?.getClientRects().length) {
      trigger.focus({ preventScroll: true });
    }
  });
}

configureDialog('#site-menu', '[data-menu-open]');
configureDialog('#booking', '[data-book]');
configureDialog('#search-dialog', '[data-search-open]');
configureDialog('#max-dialog', '[data-max-open]');

const copyPhone = document.querySelector('[data-copy-phone]');
copyPhone.addEventListener('click', async () => {
  const dialog = copyPhone.closest('dialog');
  const status = dialog.querySelector('.copy-status');
  try {
    await navigator.clipboard.writeText(copyPhone.dataset.copyPhone);
    status.textContent = 'Номер скопирован';
  } catch {
    const phone = dialog.querySelector('input');
    phone.focus();
    phone.select();
    status.textContent = 'Номер выделен. Скопируйте его.';
  }
});

const normalize = value => value.trim().toLocaleLowerCase('ru').replaceAll('ё', 'е');
const termsOf = value => normalize(value).split(/\s+/).filter(Boolean);
const matches = (text, terms) => terms.every(term => normalize(text).includes(term));

for (const scope of document.querySelectorAll('[data-filter-scope]')) {
  const field = scope.querySelector('[data-filter]');
  const groups = [...scope.querySelectorAll('.filter-group')];
  const entries = [...scope.querySelectorAll('.service-card,.service-list li,.price-row')];
  const originalStates = new Map(groups.filter(group => group.tagName === 'DETAILS').map(group => [group, group.open]));
  field.addEventListener('input', () => {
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
  });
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
  const dialog = input.closest('dialog');
  if (dialog) {
    resultBox.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      const link = event.target.closest('a');
      if (link?.pathname === location.pathname && link.hash) dialog.close();
    });
  }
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
