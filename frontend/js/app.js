const API = 'http://localhost:8000';
const WS  = 'ws://localhost:8000/ws';

let socket        = null;
let canvas, ctx;
let reconnectTimer = null;

let _snapsData = [];   // snapshots carregados (para lightbox)
let _lbIdx     = 0;    // índice atual no lightbox

// ══════════════ INIT ══════════════

document.addEventListener('DOMContentLoaded', () => {
  canvas = document.getElementById('videoCanvas');
  ctx    = canvas.getContext('2d');

  initTabNav();
  initAllCharts();
  connectWS();
  carregarLogs();
  carregarSnapshots();
  carregarUsuarios();
  atualizarStats();

  setInterval(() => {
    atualizarStats();
    carregarLogs();
    carregarSnapshots();
  }, 15_000);
});

// ══════════════ NAVEGAÇÃO POR ABAS ══════════════

function initTabNav() {
  document.getElementById('tabNav').addEventListener('click', e => {
    const btn = e.target.closest('.tab-btn');
    if (btn) showTab(btn.dataset.tab);
  });
}

function showTab(tabId) {
  document.querySelectorAll('.tab-btn').forEach(b => {
    b.classList.toggle('active', b.dataset.tab === tabId);
  });
  document.querySelectorAll('.tab-panel').forEach(p => {
    p.classList.toggle('active', p.id === 'tab-' + tabId);
  });

  // Carrega dados da aba ao abrir
  if (tabId === 'snapshots') carregarGaleria();
  if (tabId === 'usuarios')  carregarUsuarios();
  if (tabId === 'logs')      carregarLogs();
}

// ══════════════ WEBSOCKET ══════════════

function connectWS() {
  setWS('connecting');
  socket = new WebSocket(WS);

  socket.onopen    = () => { setWS('ok'); clearTimeout(reconnectTimer); };
  socket.onmessage = (e) => { const d = JSON.parse(e.data); renderFrame(d.frame); renderDetection(d.detection); };
  socket.onerror   = () => setWS('erro');
  socket.onclose   = () => { setWS('erro'); reconnectTimer = setTimeout(connectWS, 3000); };
}

function setWS(state) {
  const dot   = document.getElementById('wsDot');
  const label = document.getElementById('wsLabel');
  dot.className = 'ws-dot';
  if (state === 'ok') {
    dot.classList.add('ok');
    label.textContent = 'Conectado';
  } else if (state === 'erro') {
    dot.classList.add('erro');
    label.textContent = 'Desconectado';
  } else {
    dot.classList.add('pulse');
    label.textContent = 'Conectando…';
  }
}

// ══════════════ VÍDEO ══════════════

function renderFrame(b64) {
  if (!b64) return;
  const img  = new Image();
  img.onload = () => ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
  img.src    = 'data:image/jpeg;base64,' + b64;
}

function renderDetection(det) {
  const pill = document.getElementById('statusPill');
  const info = document.getElementById('faceInfo');
  const conf = document.getElementById('statConf');

  pill.className = 'status-pill';

  if (det.status === 'identificado') {
    pill.classList.add('pill-presente');
    const nomes = det.faces.filter(f => f.user_id).map(f => f.name).join(', ');
    pill.textContent = '● ' + (nomes || 'Identificado');
    const best = Math.max(...det.faces.map(f => f.confidence));
    conf.textContent = (best * 100).toFixed(0) + '%';
    info.textContent = `${det.faces.length} rosto(s)`;
  } else if (det.status === 'desconhecido') {
    pill.classList.add('pill-desconhecido');
    pill.textContent = '● Desconhecido';
    conf.textContent = '—';
    info.textContent = `${det.faces.length} rosto(s)`;
  } else {
    pill.classList.add('pill-ausente');
    pill.textContent = '● Sem rosto';
    conf.textContent = '—';
    info.textContent = '';
  }
}

// ══════════════ STATS ══════════════

async function atualizarStats() {
  try {
    const data = await (await fetch(`${API}/stats/`)).json();

    document.getElementById('statToday').textContent       = data.total_hoje;
    document.getElementById('statAtivos').textContent      = data.usuarios_ativos;

    const minTotal = data.presenca_por_usuario.reduce((s, u) => s + u.minutos, 0);
    document.getElementById('statTempoTotal').textContent  = minTotal.toFixed(0) + ' min';

    updateTimelineChart(data.timeline);
    updatePresencaChart(data.presenca_por_usuario);
    updateStatusChart(data.timeline);
  } catch (_) {}
}

// ══════════════ LOGS ══════════════

async function carregarLogs() {
  const status = document.getElementById('filterStatus').value;
  const dtIni  = document.getElementById('filterDataInicio').value;
  const dtFim  = document.getElementById('filterDataFim').value;

  const p = new URLSearchParams({ limit: 100 });
  if (status) p.set('status', status);
  if (dtIni)  p.set('data_inicio', dtIni);
  if (dtFim)  p.set('data_fim', dtFim);

  try {
    const logs = await (await fetch(`${API}/logs/?${p}`)).json();
    renderLogs(logs);
  } catch (_) {}
}

function limparFiltros() {
  document.getElementById('filterStatus').value      = '';
  document.getElementById('filterDataInicio').value  = '';
  document.getElementById('filterDataFim').value     = '';
  carregarLogs();
}

function renderLogs(logs) {
  const tbody = document.getElementById('logBody');

  if (!logs.length) {
    tbody.innerHTML = `<tr class="empty-row"><td colspan="5">Nenhum log encontrado para os filtros selecionados.</td></tr>`;
    return;
  }

  tbody.innerHTML = logs.map((log, i) => {
    const dt    = new Date(log.timestamp).toLocaleString('pt-BR');
    const cls   = { identificado:'badge-ok', desconhecido:'badge-des', ausente:'badge-aus' }[log.status] || '';
    const label = { identificado:'Identificado', desconhecido:'Desconhecido', ausente:'Ausente' }[log.status] || log.status;
    const pct   = Math.round(log.confianca * 100);
    const conf  = log.confianca > 0
      ? `<div class="conf-track">
           <div class="conf-bg"><div class="conf-fill" style="width:${pct}%"></div></div>
           <span class="conf-pct">${pct}%</span>
         </div>`
      : '<span style="color:var(--txt-muted)">—</span>';

    return `<tr>
      <td style="color:var(--txt-muted);font-size:.72rem;">${i + 1}</td>
      <td style="color:var(--txt-muted);white-space:nowrap;font-size:.8rem;">${dt}</td>
      <td><span class="badge ${cls}">${label}</span></td>
      <td>${log.usuario_nome || '<span style="color:var(--txt-muted)">—</span>'}</td>
      <td>${conf}</td>
    </tr>`;
  }).join('');
}

async function exportarCSV() {
  const dtIni = document.getElementById('filterDataInicio').value;
  const dtFim = document.getElementById('filterDataFim').value;
  const p = new URLSearchParams();
  if (dtIni) p.set('data_inicio', dtIni);
  if (dtFim) p.set('data_fim', dtFim);
  window.open(`${API}/logs/exportar-csv?${p}`, '_blank');
}

// ══════════════ SNAPSHOTS (preview na Home) ══════════════

async function carregarSnapshots() {
  try {
    const snaps = await (await fetch(`${API}/snapshots/?limit=8`)).json();
    _snapsData  = snaps;
    document.getElementById('statSnaps').textContent = snaps.length;
    renderSnapsPreview(snaps);
  } catch (_) {}
}

function renderSnapsPreview(snaps) {
  const grid  = document.getElementById('snapshotGrid');
  const empty = document.getElementById('snapEmpty');

  if (!snaps.length) {
    grid.innerHTML      = '';
    empty.style.display = 'block';
    return;
  }
  empty.style.display = 'none';
  grid.innerHTML = snaps.map((s, i) => buildSnapCard(s, i, 'preview')).join('');
}

// ══════════════ GALERIA (aba Snapshots) ══════════════

async function carregarGaleria() {
  const loading = document.getElementById('galeriaLoading');
  const grid    = document.getElementById('galeriaGrid');
  const empty   = document.getElementById('galeriaEmpty');
  const count   = document.getElementById('snapCount');

  grid.innerHTML      = '';
  empty.style.display = 'none';
  loading.classList.add('show');

  try {
    const snaps = await (await fetch(`${API}/snapshots/?limit=200`)).json();
    loading.classList.remove('show');

    if (!snaps.length) {
      empty.style.display = 'block';
      count.textContent   = 'Nenhum snapshot encontrado';
      return;
    }

    _snapsData            = snaps;
    count.textContent     = `${snaps.length} snapshot${snaps.length !== 1 ? 's' : ''} encontrado${snaps.length !== 1 ? 's' : ''}`;
    document.getElementById('statSnaps').textContent = snaps.length;

    grid.innerHTML = snaps.map((s, i) => buildSnapCard(s, i, 'galeria')).join('');

  } catch (_) {
    loading.classList.remove('show');
    grid.innerHTML = `<div class="empty-state"><span class="material-icons">wifi_off</span>Erro ao carregar. Verifique a conexão.</div>`;
  }
}

function buildSnapCard(s, idx, origem) {
  const dt   = new Date(s.timestamp).toLocaleString('pt-BR');
  const nome = s.usuario_nome || 'Desconhecido';
  const onclick = `abrirLightbox(${idx})`;
  return `
    <div class="snap-item" onclick="${onclick}" title="Clique para ampliar">
      <img src="${API}/snapshots/${s.id}/imagem"
           alt="${nome}"
           loading="lazy"
           onerror="this.closest('.snap-item').style.display='none'" />
      <div class="snap-overlay">
        <span class="material-icons snap-zoom-icon">zoom_in</span>
      </div>
      <div class="snap-caption">
        <strong>${nome}</strong>
        ${dt}
      </div>
    </div>`;
}

// ══════════════ LIGHTBOX ══════════════

function abrirLightbox(idx) {
  _lbIdx = idx;
  _renderLightbox();
  document.getElementById('lightboxBg').classList.add('open');
  document.body.style.overflow = 'hidden';
}

function fecharLightbox() {
  document.getElementById('lightboxBg').classList.remove('open');
  document.body.style.overflow = '';
}

function navLightbox(dir) {
  if (!_snapsData.length) return;
  _lbIdx = (_lbIdx + dir + _snapsData.length) % _snapsData.length;
  _renderLightbox();
}

function _renderLightbox() {
  const s = _snapsData[_lbIdx];
  if (!s) return;

  const img = document.getElementById('lightboxImg');
  img.style.opacity = '0';
  img.onload = () => { img.style.transition = 'opacity .18s'; img.style.opacity = '1'; };
  img.src = `${API}/snapshots/${s.id}/imagem`;

  const dt   = new Date(s.timestamp).toLocaleString('pt-BR');
  const nome = s.usuario_nome || 'Desconhecido';
  document.getElementById('lbMeta').textContent    = `${nome} · ${dt}`;
  document.getElementById('lbCounter').textContent = `${_lbIdx + 1} / ${_snapsData.length}`;
}

document.getElementById('lightboxBg').addEventListener('click', e => {
  if (e.target === document.getElementById('lightboxBg')) fecharLightbox();
});

// ══════════════ USUÁRIOS ══════════════

async function carregarUsuarios() {
  try {
    const usuarios = await (await fetch(`${API}/usuarios/`)).json();
    renderUsuarios(usuarios);
  } catch (_) {}
}

function renderUsuarios(usuarios) {
  const grid = document.getElementById('usersGrid');

  // Card de adicionar sempre presente
  const addCard = `
    <div class="add-user-card" onclick="abrirModal()">
      <span class="material-icons">add_circle_outline</span>
      Cadastrar novo usuário
    </div>`;

  if (!usuarios.length) {
    grid.innerHTML = addCard + `<div class="users-empty">Nenhum usuário cadastrado ainda.</div>`;
    return;
  }

  grid.innerHTML = addCard + usuarios.map(u => {
    const inicial   = u.nome.charAt(0).toUpperCase();
    const criado    = new Date(u.criado_em).toLocaleDateString('pt-BR');
    return `
      <div class="user-card">
        <div class="user-avatar">${inicial}</div>
        <div class="user-info">
          <div class="user-name">${u.nome}</div>
          <div class="user-meta">Cadastrado em ${criado}</div>
        </div>
        <button class="btn btn-danger" onclick="removerUsuario(${u.id},'${u.nome.replace(/'/g,"\\'")}')">
          <span class="material-icons">delete_outline</span>
        </button>
      </div>`;
  }).join('');
}

async function removerUsuario(id, nome) {
  if (!confirm(`Remover o usuário "${nome}"? Esta ação não pode ser desfeita.`)) return;
  try {
    await fetch(`${API}/usuarios/${id}`, { method: 'DELETE' });
    carregarUsuarios();
    atualizarStats();
  } catch (_) { alert('Erro ao remover usuário.'); }
}

// ══════════════ CADASTRO ══════════════

async function cadastrarViaCamera() {
  const nome = document.getElementById('cadastroNome').value.trim();
  if (!nome) { setFeedback('Digite o nome do usuário.', 'err'); return; }

  setFeedback('Capturando rostos via câmera…', 'info');
  try {
    const res  = await fetch(`${API}/usuarios/cadastrar-camera`, {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ nome }),
    });
    const data = await res.json();
    if (!res.ok) { setFeedback(data.detail || 'Erro ao cadastrar.', 'err'); return; }
    setFeedback(`✓ "${data.nome}" cadastrado com sucesso!`, 'ok');
    carregarUsuarios();
    atualizarStats();
    setTimeout(fecharModal, 2200);
  } catch (_) { setFeedback('Servidor indisponível.', 'err'); }
}

async function cadastrarViaImagem() {
  const nome  = document.getElementById('cadastroNome').value.trim();
  const files = document.getElementById('cadastroImagens').files;
  if (!nome)         { setFeedback('Digite o nome do usuário.', 'err'); return; }
  if (!files.length) { setFeedback('Selecione ao menos uma imagem.', 'err'); return; }

  const form = new FormData();
  form.append('nome', nome);
  for (const f of files) form.append('imagens', f);

  setFeedback('Processando imagens…', 'info');
  try {
    const res  = await fetch(`${API}/usuarios/cadastrar-imagem`, { method: 'POST', body: form });
    const data = await res.json();
    if (!res.ok) { setFeedback(data.detail || 'Erro.', 'err'); return; }
    setFeedback(`✓ "${data.nome}" cadastrado com sucesso!`, 'ok');
    carregarUsuarios();
    atualizarStats();
    setTimeout(fecharModal, 2200);
  } catch (_) { setFeedback('Servidor indisponível.', 'err'); }
}

function setFeedback(msg, type) {
  const el = document.getElementById('cadastroFeedback');
  el.textContent = msg;
  el.className   = `feedback show ${type}`;
}

// ══════════════ MODAL CADASTRO ══════════════

function abrirModal() {
  document.getElementById('modalCadastro').classList.add('open');
  document.body.style.overflow = 'hidden';
  setTimeout(() => document.getElementById('cadastroNome').focus(), 50);
}

function fecharModal() {
  document.getElementById('modalCadastro').classList.remove('open');
  document.body.style.overflow = '';
  document.getElementById('cadastroNome').value       = '';
  document.getElementById('cadastroFeedback').className   = 'feedback';
  document.getElementById('cadastroFeedback').textContent = '';
}

document.getElementById('modalCadastro').addEventListener('click', e => {
  if (e.target === document.getElementById('modalCadastro')) fecharModal();
});

// ══════════════ TECLADO ══════════════

document.addEventListener('keydown', e => {
  // Lightbox tem prioridade
  if (document.getElementById('lightboxBg').classList.contains('open')) {
    if (e.key === 'ArrowLeft')  { e.preventDefault(); navLightbox(-1); }
    if (e.key === 'ArrowRight') { e.preventDefault(); navLightbox(1); }
    if (e.key === 'Escape')     fecharLightbox();
    return;
  }
  if (e.key === 'Escape') fecharModal();

  // Atalhos de teclado globais (fora de inputs)
  const tag = document.activeElement.tagName;
  if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;

  const keys = { '1':'home', '2':'logs', '3':'snapshots', '4':'usuarios' };
  if (keys[e.key]) showTab(keys[e.key]);
  if (e.key === 'n' || e.key === 'N') abrirModal();
});

// ══════════════ TEMA ══════════════

function toggleTheme() {
  const html = document.documentElement;
  const dark = html.getAttribute('data-theme') === 'dark';
  html.setAttribute('data-theme', dark ? 'light' : 'dark');
  document.getElementById('themeIcon').textContent = dark ? 'dark_mode' : 'light_mode';
}
