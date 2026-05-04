// Cores consistentes com o CSS
const C = {
  green:  '#22c55e',
  yellow: '#eab308',
  red:    '#ef4444',
  accent: '#38bdf8',
  purple: '#a78bfa',
};

const gridColor  = 'rgba(255,255,255,.06)';
const fontColor  = '#94a3b8';

Chart.defaults.color = fontColor;
Chart.defaults.font.family = "'Inter', sans-serif";
Chart.defaults.font.size   = 11;

// ── Timeline ─────────────────────────────────────────────────

let timelineChart = null;

function initTimelineChart() {
  const ctx = document.getElementById('timelineChart').getContext('2d');
  timelineChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels: [],
      datasets: [
        {
          label: 'Identificados',
          data: [],
          borderColor: C.green,
          backgroundColor: 'rgba(34,197,94,.1)',
          borderWidth: 2,
          tension: 0.4,
          fill: true,
          pointRadius: 2,
        },
        {
          label: 'Desconhecidos',
          data: [],
          borderColor: C.yellow,
          backgroundColor: 'rgba(234,179,8,.08)',
          borderWidth: 2,
          tension: 0.4,
          fill: true,
          pointRadius: 2,
        },
        {
          label: 'Ausentes',
          data: [],
          borderColor: C.red,
          backgroundColor: 'rgba(239,68,68,.08)',
          borderWidth: 2,
          tension: 0.4,
          fill: true,
          pointRadius: 2,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      interaction: { mode: 'index', intersect: false },
      plugins: {
        legend: { position: 'top', labels: { boxWidth: 10, padding: 16 } },
        tooltip: { backgroundColor: '#1a1d27', borderColor: 'rgba(255,255,255,.1)', borderWidth: 1 },
      },
      scales: {
        x: { grid: { color: gridColor }, ticks: { maxTicksLimit: 12 } },
        y: { grid: { color: gridColor }, beginAtZero: true, ticks: { precision: 0 } },
      },
    },
  });
}

function updateTimelineChart(timeline) {
  if (!timelineChart) return;
  timelineChart.data.labels               = timeline.map(p => p.hora);
  timelineChart.data.datasets[0].data     = timeline.map(p => p.identificados);
  timelineChart.data.datasets[1].data     = timeline.map(p => p.desconhecidos);
  timelineChart.data.datasets[2].data     = timeline.map(p => p.ausentes);
  timelineChart.update('none');
}

// ── Presença por usuário ──────────────────────────────────────

let presencaChart = null;

function initPresencaChart() {
  const ctx = document.getElementById('presencaChart').getContext('2d');
  presencaChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: [],
      datasets: [{
        label: 'Minutos',
        data: [],
        backgroundColor: 'rgba(56,189,248,.7)',
        borderRadius: 5,
        borderSkipped: false,
      }],
    },
    options: {
      responsive: true,
      indexAxis: 'y',
      plugins: {
        legend: { display: false },
        tooltip: { backgroundColor: '#1a1d27', borderColor: 'rgba(255,255,255,.1)', borderWidth: 1 },
      },
      scales: {
        x: { grid: { color: gridColor }, beginAtZero: true, ticks: { precision: 0 } },
        y: { grid: { display: false } },
      },
    },
  });
}

function updatePresencaChart(presenca) {
  if (!presencaChart) return;
  presencaChart.data.labels            = presenca.map(p => p.nome);
  presencaChart.data.datasets[0].data  = presenca.map(p => p.minutos);
  presencaChart.update('none');
}

// ── Doughnut de status ────────────────────────────────────────

let statusChart = null;

function initStatusChart() {
  const ctx = document.getElementById('statusChart').getContext('2d');
  statusChart = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Identificados', 'Desconhecidos', 'Ausentes'],
      datasets: [{
        data: [0, 0, 0],
        backgroundColor: [
          'rgba(34,197,94,.8)',
          'rgba(234,179,8,.8)',
          'rgba(239,68,68,.8)',
        ],
        borderWidth: 0,
        hoverOffset: 8,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: { position: 'bottom', labels: { boxWidth: 10, padding: 14 } },
        tooltip: { backgroundColor: '#1a1d27', borderColor: 'rgba(255,255,255,.1)', borderWidth: 1 },
      },
      cutout: '65%',
    },
  });
}

function updateStatusChart(timeline) {
  if (!statusChart) return;
  const t = timeline.reduce((a, p) => { a[0]+=p.identificados; a[1]+=p.desconhecidos; a[2]+=p.ausentes; return a; }, [0,0,0]);
  statusChart.data.datasets[0].data = t;
  statusChart.update('none');
}

// ── Init ──────────────────────────────────────────────────────

function initAllCharts() {
  initTimelineChart();
  initPresencaChart();
  initStatusChart();
}
