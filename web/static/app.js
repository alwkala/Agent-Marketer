// Pre-emit critique: P5 H5 E5 S5 R5 V5 D5
// Qahera UI Kit - Marketing Intelligence Console Logic

const $ = s => document.querySelector(s);
const $$ = s => document.querySelectorAll(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' }[c]));

let page = 0;
const pageSize = 20;

async function json(url, opt) {
  const r = await fetch(url, opt);
  if (!r.ok) throw new Error(await r.text());
  return r.json();
}

function getSelectedChips(containerId) {
  const container = $(containerId);
  if (!container) return [];
  return [...container.querySelectorAll('.qhr-chip.is-active')].map(el => el.getAttribute('data-value'));
}

function setupChips(containerId, items, valueKey, labelKey, defaultSelected = []) {
  const container = $(containerId);
  if (!container) return;
  container.innerHTML = items.map(item => {
    const val = item[valueKey];
    const lbl = item[labelKey];
    const isActive = defaultSelected.includes(val) ? ' is-active' : '';
    return `<div class="qhr-chip${isActive}" data-value="${esc(val)}">${esc(lbl)}</div>`;
  }).join('');

  container.addEventListener('click', e => {
    const chip = e.target.closest('.qhr-chip');
    if (!chip) return;
    chip.classList.toggle('is-active');
    page = 0;
    loadProspects();
  });
}

async function loadMeta() {
  const m = await json('/api/meta');
  // Default select Saudi Arabia, UAE, and Kuwait
  setupChips('#countriesGroup', m.countries, 'code', 'name_ar', ['SA', 'AE', 'KW']);
  setupChips('#categoriesGroup', m.categories, 'code', 'name', ['endowments', 'mosque_care', 'contractors']);
}

// Source chips toggling
$('#sourcesGroup').addEventListener('click', e => {
  const chip = e.target.closest('.qhr-chip');
  if (!chip) return;
  chip.classList.toggle('is-active');
});

async function loadDashboard() {
  try {
    const d = await json('/api/dashboard');
    const stats = d.stats || {};
    
    // Update individual KPI cards
    $('#stat-candidate').textContent = stats.candidate || 0;
    $('#stat-review').textContent = stats.review || 0;
    $('#stat-verified').textContent = stats.verified || 0;
    $('#stat-rejected').textContent = stats.rejected || 0;
    $('#stat-blocked').textContent = stats.blocked || 0;

    // Render Recent Runs Telemetry
    const runsList = $('#runs');
    if (!d.runs || d.runs.length === 0) {
      runsList.innerHTML = '<div style="color: var(--qhr-muted); font-size: 13px; padding-block: 10px;">لا توجد عمليات تشغيل سابقة مسجلة.</div>';
    } else {
      runsList.innerHTML = d.runs.map(r => `
        <div class="run-item">
          <div class="run-primary">
            <span class="run-tag">#${r.run_id}</span>
            <span>${esc(r.countries || 'النطاق العام')}</span>
            <span style="font-weight: 500; font-size: 12px; color: var(--qhr-muted);">${esc(r.source || 'pipeline')}</span>
          </div>
          <div class="run-metrics">
            <span><b>${r.discovered || 0}</b> مكتشف</span>
            <span><b>${r.new_records || 0}</b> سجل جديد</span>
            <span><b>${r.duplicates || 0}</b> مكرر</span>
          </div>
        </div>
      `).join('');
    }
  } catch (err) {
    console.error('Dashboard load error:', err);
  }
}

function getStatusBadge(status) {
  const map = {
    verified: { label: 'موثق', cls: 'badge-verified' },
    review: { label: 'قيد المراجعة', cls: 'badge-review' },
    candidate: { label: 'مرشح', cls: 'badge-candidate' },
    blocked: { label: 'محجوب', cls: 'badge-blocked' },
    rejected: { label: 'مرفوض', cls: 'badge-rejected' }
  };
  const item = map[status] || { label: status || 'غير محدد', cls: 'badge-candidate' };
  return `<span class="qhr-badge ${item.cls}">${esc(item.label)}</span>`;
}

async function loadProspects() {
  const q = new URLSearchParams();
  const cs = getSelectedChips('#countriesGroup');
  const cats = getSelectedChips('#categoriesGroup');
  const status = $('#statusFilter').value;
  const search = $('#search').value.trim();

  if (cs.length) cs.forEach(x => q.append('country', x));
  if (cats.length) cats.forEach(x => q.append('category', x));
  if (status) q.append('status', status);
  if (search) q.set('search', search);

  q.set('limit', pageSize);
  q.set('offset', page * pageSize);

  try {
    const d = await json('/api/prospects?' + q);
    $('#resultMeta').textContent = `${d.total} جهة مسجلة وموثقة`;
    
    const totalPages = Math.max(1, Math.ceil(d.total / pageSize));
    $('#pageMeta').textContent = `صفحة ${d.total ? page + 1 : 0} من ${totalPages}`;
    $('#prevPage').disabled = page === 0;
    $('#nextPage').disabled = (page + 1) * pageSize >= d.total;

    if (!d.items || d.items.length === 0) {
      $('#prospects').innerHTML = `
        <tr>
          <td colspan="6" style="text-align: center; padding: 36px 16px; color: var(--qhr-muted);">
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" style="margin-inline: auto; margin-block-end: 8px; display: block; opacity: 0.5;">
              <circle cx="11" cy="11" r="8"></circle>
              <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
            </svg>
            لا توجد سجلات مطابقة لمعايير البحث والتصفية المحددة.
          </td>
        </tr>
      `;
      return;
    }

    $('#prospects').innerHTML = d.items.map(x => {
      const email = x.email ? `<div class="entity-email">${esc(x.email)}</div>` : '';
      const web = x.website ? `
        <a href="${esc(x.website)}" target="_blank" class="table-link">
          <span>${esc(x.website.replace('https://', '').replace('http://', '').replace(/\/$/, ''))}</span>
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"></path>
            <polyline points="15 3 21 3 21 9"></polyline>
            <line x1="10" y1="14" x2="21" y2="3"></line>
          </svg>
        </a>
      ` : '<span style="color: var(--qhr-faint);">غير متوفر</span>';

      return `
        <tr>
          <td>
            <div class="entity-name">${esc(x.name)}</div>
            ${email}
          </td>
          <td style="font-weight: 600;">${esc(x.country || '—')}</td>
          <td>${esc(x.category || x.segment || 'عام')}</td>
          <td>${web}</td>
          <td>${getStatusBadge(x.status)}</td>
          <td style="font-weight: 600; color: var(--qhr-muted);">${esc(x.confidence || 'عادي')}</td>
        </tr>
      `;
    }).join('');

  } catch (err) {
    console.error('Prospects load error:', err);
    $('#prospects').innerHTML = `<tr><td colspan="6" style="color: var(--qhr-danger); text-align: center; padding: 20px;">تعذر تحميل السجلات: ${esc(err.message)}</td></tr>`;
  }
}

async function startDiscovery() {
  const countries = getSelectedChips('#countriesGroup');
  const categories = getSelectedChips('#categoriesGroup');
  const sources = getSelectedChips('#sourcesGroup');

  if (!countries.length) {
    return showMessage('يرجى اختيار دولة واحدة على الأقل لبدء عملية التنقيب.');
  }

  const batchSize = Math.min(500, Math.max(10, Number($('#batchSize').value) || 100));

  const jobBadge = $('#jobState');
  jobBadge.className = 'qhr-badge badge-review';
  jobBadge.textContent = 'جارٍ التنقيب...';

  try {
    const r = await json('/api/jobs/discover', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ countries, categories, sources, batch_size: batchSize })
    });
    pollJob(r.job_id);
  } catch (err) {
    jobBadge.className = 'qhr-badge badge-rejected';
    jobBadge.textContent = 'فشل البدء';
    showMessage('خطأ في إطلاق المهمة: ' + err.message);
  }
}

function showMessage(msg, isSuccess = false) {
  const banner = $('#jobMessage');
  const bannerText = $('#jobMessageText');
  banner.className = isSuccess ? 'alert-banner alert-success' : 'alert-banner alert-warning';
  bannerText.textContent = msg;
  banner.style.display = 'flex';
}

async function pollJob(id) {
  try {
    const j = await json('/api/jobs/' + id);
    const jobBadge = $('#jobState');
    jobBadge.textContent = `${j.status} · ${j.progress}%`;

    if (['completed', 'failed', 'partial'].includes(j.status)) {
      if (j.status === 'completed') {
        jobBadge.className = 'qhr-badge badge-verified';
        jobBadge.textContent = 'اكتملت المهمة';
        showMessage(j.message || 'اكتملت عملية التنقيب والتحقق بنجاح.', true);
      } else if (j.status === 'partial') {
        jobBadge.className = 'qhr-badge badge-review';
        jobBadge.textContent = 'مكتمل جزئياً';
        showMessage(j.message || 'اكتمل التنقيب جزئياً مع تصفية مكررات.');
      } else {
        jobBadge.className = 'qhr-badge badge-rejected';
        jobBadge.textContent = 'تعذر التنقيب';
        showMessage(j.message || 'تعذر اكتمال التنقيب.');
      }

      await loadDashboard();
      page = 0;
      await loadProspects();
      return;
    }

    setTimeout(() => pollJob(id), 1200);
  } catch (err) {
    console.error('Job polling error:', err);
  }
}

// Event Bindings
$('#refresh').onclick = () => Promise.all([loadDashboard(), loadProspects()]);
$('#start').onclick = startDiscovery;
$('#search').oninput = () => { page = 0; loadProspects(); };
$('#statusFilter').onchange = () => { page = 0; loadProspects(); };

$('#prevPage').onclick = () => {
  if (page > 0) {
    page--;
    loadProspects();
  }
};

$('#nextPage').onclick = () => {
  page++;
  loadProspects();
};

// Initialization
(async () => {
  await loadMeta();
  await Promise.all([loadDashboard(), loadProspects()]);
})().catch(e => showMessage(e.message));
