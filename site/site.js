const $ = selector => document.querySelector(selector);
const $$ = selector => [...document.querySelectorAll(selector)];
const labels = { themes: '主题方向', styles: '构图风格', decorations: '标题装饰' };
const intros = {
  themes: '按题材、色系与气质选择，再调整构图和文字。',
  styles: '看一篇完整文章如何安排标题、插图与连续正文。',
  decorations: '比较短标题、长标题与章节标题，找到适合内容的细节。',
};
let catalog = [], kind = 'themes', limit = 12, selected = null, toastTimer;
const escapeHTML = text => String(text).replace(/[&<>"']/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[char]);

function toast(message) {
  ($('#detail').open ? $('#detail') : document.body).append($('#toast'));
  $('#toast').textContent = message;
  $('#toast').classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => $('#toast').classList.remove('show'), 2800);
}
async function copy(text) {
  try {
    await navigator.clipboard.writeText(text);
    toast('已复制，可以交给 Agent 了。');
  } catch {
    toast('复制未完成，请从下方文字中选取。');
    const field = document.createElement('textarea');
    field.value = text;
    field.setAttribute('aria-label', '待复制的文字');
    field.style.cssText = 'width:100%;min-height:100px;margin-top:12px';
    ($('#detail').open ? $('.detail-actions') : $('.command')).append(field);
    field.focus(); field.select();
  }
}
function options(selector, values, title) {
  const el = $(selector), current = el.value;
  el.replaceChildren(new Option(title, ''), ...[...new Set(values)].map(v => new Option(v, v)));
  el.value = [...el.options].some(o => o.value === current) ? current : '';
}
function chooseKind(next, updateHash = true) {
  if (!labels[next]) return;
  kind = next; limit = 12;
  $('#query').value = ''; $('#category').value = ''; $('#color').value = '';
  $$('[data-kind]').forEach(tab => {
    tab.setAttribute('aria-selected', String(tab.dataset.kind === kind));
    tab.tabIndex = tab.dataset.kind === kind ? 0 : -1;
  });
  $('#catalog').setAttribute('aria-labelledby', kind);
  $('#catalog-intro').textContent = intros[kind];
  const items = catalog.filter(item => item.kind === kind);
  options('#category', items.map(item => item.category), '所有题材');
  options('#color', items.flatMap(item => item.colors), '所有色系');
  $('#category').closest('label').hidden = kind !== 'themes';
  $('#color').closest('label').hidden = kind !== 'themes';
  $('#query').placeholder = kind === 'themes' ? '试试：冬天、蓝色、温暖…' : kind === 'styles' ? '试试：书信、自然、杂志…' : '试试：纸片、花瓣、编号…';
  if (updateHash) history.replaceState(null, '', '#' + kind);
  render();
}
function render() {
  const query = $('#query').value.trim().toLocaleLowerCase();
  const category = $('#category').value, color = $('#color').value;
  const matches = catalog.filter(item => item.kind === kind &&
    (!category || item.category === category) && (!color || item.colors.includes(color)) &&
    (!query || [item.id, item.name, item.description, item.category, ...item.tags, ...item.colors].join(' ').toLocaleLowerCase().includes(query)));
  $('#result-count').textContent = `${matches.length} 个${labels[kind]}`;
  $('#reset').hidden = !(query || category || color);
  $('#empty').hidden = matches.length > 0;
  $('#more').hidden = matches.length <= limit;
  $('#catalog').innerHTML = matches.slice(0, limit).map(item => `<article class="case${kind === 'decorations' ? ' decoration' : ''}"><button class="case-preview" data-id="${escapeHTML(item.id)}" aria-label="预览${escapeHTML(item.name)}" style="--case-bg:${escapeHTML(item.palette[2])}">${item.thumbnail_html ? `<div class="decoration-art" aria-hidden="true">${item.thumbnail_html}</div>` : `<img loading="lazy" decoding="async" src="${escapeHTML(item.screenshots['390'])}" alt="${escapeHTML(item.name)}的正文排版" width="780" height="2400">`}</button><div class="case-meta"><span>${escapeHTML(item.category)}</span><span class="swatches" aria-hidden="true">${item.palette.slice(0,4).map(color => `<i style="background:${escapeHTML(color)}"></i>`).join('')}</span></div><h3><button data-id="${escapeHTML(item.id)}">${escapeHTML(item.name)}</button></h3><p class="case-description">${escapeHTML(item.description)}</p></article>`).join('');
}
function setWidth(width) {
  $('.preview-canvas').style.width = width + 'px';
  $$('[data-width]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.width === width)));
  if (selected?.screenshots[width]) $('#detail-image').src = selected.screenshots[width];
}
function showDetail(id) {
  selected = catalog.find(item => item.id === id && item.kind === kind);
  if (!selected) return;
  $('#detail-kind').textContent = labels[selected.kind];
  $('#detail-title').textContent = selected.name;
  $('#detail-description').textContent = selected.description;
  $('#detail-tags').textContent = selected.tags.join(' · ');
  $('#detail-id').textContent = selected.id;
  $('#detail-palette').innerHTML = selected.palette.map(color => `<i style="background:${escapeHTML(color)}" title="${escapeHTML(color)}"></i>`).join('');
  $('#open-preview').href = selected.preview; $('#open-source').href = selected.source;
  const decoration = selected.kind === 'decorations';
  $('#detail-image').hidden = decoration; $('#detail-frame').hidden = !decoration;
  $('#detail-image').alt = selected.name + '完整手机预览';
  if (decoration) $('#detail-frame').src = selected.preview;
  else $('#detail-frame').removeAttribute('src');
  setWidth('390');
  $('#detail').showModal();
  document.body.style.overflow = 'hidden';
  $('.preview-column').scrollTop = 0;
  $('#detail').scrollTop = 0;
}
$('#catalog').addEventListener('click', event => {
  const card = event.target.closest('[data-id]');
  if (card) showDetail(card.dataset.id);
});
$$('[data-kind]').forEach((tab, index, tabs) => {
  tab.addEventListener('click', () => chooseKind(tab.dataset.kind));
  tab.addEventListener('keydown', event => {
    const steps = { ArrowRight: 1, ArrowLeft: -1, Home: -index, End: tabs.length - index - 1 };
    if (!(event.key in steps)) return;
    event.preventDefault();
    const next = tabs[(index + steps[event.key] + tabs.length) % tabs.length];
    next.focus(); chooseKind(next.dataset.kind);
  });
});
['#query', '#category', '#color'].forEach(selector => $(selector).addEventListener('input', () => { limit = 12; render(); }));
['#reset', '#empty-reset'].forEach(selector => $(selector).addEventListener('click', () => chooseKind(kind, false)));
$('#more').addEventListener('click', () => { limit += 12; render(); });
$('#close-detail').addEventListener('click', () => $('#detail').close());
$('#detail').addEventListener('close', () => { document.body.style.overflow = ''; $('#detail-frame').removeAttribute('src'); });
$('#detail').addEventListener('click', event => { if (event.target === $('#detail')) { const r = $('#detail').getBoundingClientRect(); if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) $('#detail').close(); } });
$$('[data-width]').forEach(button => button.addEventListener('click', () => setWidth(button.dataset.width)));
$('#copy-prompt').addEventListener('click', () => {
  if (selected) copy(`使用 wechat-mp-layout，以「${selected.name}」（${selected.id}）作为${labels[selected.kind]}参考，为我接下来提供的正文与图片排版。保留已确认文字，结合内容调整构图，提供可编辑正文 HTML 和 320、390、430px 手机预览，并完成内容、视觉与技术审核。`);
});
$$('[data-copy]').forEach(button => button.addEventListener('click', () => copy(button.dataset.copy)));
window.addEventListener('hashchange', () => { if (labels[location.hash.slice(1)]) chooseKind(location.hash.slice(1), false); });
(async () => {
  try {
    const response = await fetch('/catalog.json');
    if (!response.ok) throw new Error('Catalog unavailable');
    catalog = await response.json();
    chooseKind(labels[location.hash.slice(1)] ? location.hash.slice(1) : 'themes', false);
  } catch {
    $('#result-count').textContent = '方案暂时未能载入';
    $('#catalog').innerHTML = '<p>请刷新页面重试，或<a href="/assets/theme-studies/index.html">打开完整主题画廊</a>。</p>';
  }
})();
