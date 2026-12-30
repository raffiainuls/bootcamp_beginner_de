const moduleData = [
  ['01 Fundamentals', 'MODULE 01 · FOUNDATION', 'Understand the data.', 'Kenali dunia data engineering, role di tim data, dan perjalanan data dari aplikasi sampai menjadi insight bisnis.'],
  ['02 Python for data', 'MODULE 02 · CORE SKILL', 'Make data readable.', 'Belajar membaca CSV dan JSON, menggunakan Python dan Pandas, lalu membuat transformasi yang bisa dipakai ulang.'],
  ['03 Cleaning & quality', 'MODULE 03 · CORE SKILL', 'Trust the data.', 'Temukan missing values, duplikasi, tipe data yang salah, dan buat aturan validasi yang jelas.'],
  ['04 SQL & modelling', 'MODULE 04 · CORE SKILL', 'Shape the data.', 'Gunakan SQL, database relasional, JOIN, dan modelling agar data siap dianalisis.'],
  ['05 Build an ETL', 'MODULE 05 · SYSTEMS', 'Move the data.', 'Bangun pipeline Extract, Transform, Load dengan logging, konfigurasi, dan proses yang dapat diulang.'],
  ['06 ELT & dbt', 'MODULE 06 · SYSTEMS', 'Transform at scale.', 'Pahami warehouse, bronze-silver-gold, dbt models, tests, dan dokumentasi.'],
  ['07 Orchestration', 'MODULE 07 · RELIABILITY', 'Run with confidence.', 'Atur dependency, schedule, retry, monitoring, dan failure handling.'],
  ['08 Capstone project', 'MODULE 08 · SHIP IT', 'Ship your pipeline.', 'Gabungkan semua kemampuan menjadi project end-to-end yang bisa dijelaskan dan dipresentasikan.']
];

const moduleLinks = [...document.querySelectorAll('.module-link')];
const moduleTitle = document.querySelector('#module-title');
const moduleKicker = document.querySelector('#module-kicker');
const moduleDescription = document.querySelector('#module-description');
const breadcrumb = document.querySelector('#breadcrumb-module');
const progressLabel = document.querySelector('#progress-label');
const progressFill = document.querySelector('#progress-fill');
const moduleProgress = document.querySelector('#module-progress');
let currentModule = 0;

function selectModule(index) {
  currentModule = index;
  const data = moduleData[index];
  moduleLinks.forEach((link, itemIndex) => {
    link.classList.toggle('active', itemIndex === index);
    link.querySelector('i').textContent = itemIndex === index ? '●' : '○';
  });
  [breadcrumb, moduleKicker, moduleTitle, moduleDescription].forEach((el) => { if (el) el.textContent = data[[breadcrumb, moduleKicker, moduleTitle, moduleDescription].indexOf(el)]; });
  const percent = Math.max(12, Math.round(((index + 1) / moduleData.length) * 100));
  if (progressLabel) progressLabel.textContent = `${percent}%`;
  if (progressFill) progressFill.style.width = `${percent}%`;
  if (moduleProgress) moduleProgress.style.width = `${index === 0 ? 12 : 0}%`;
  document.querySelectorAll('.lesson-tab').forEach((tab) => tab.classList.toggle('disabled', index !== 0));
}
moduleLinks.forEach((link) => link.addEventListener('click', () => selectModule(Number(link.dataset.module))));
document.querySelector('[data-module-next]')?.addEventListener('click', () => selectModule(Math.min(currentModule + 1, moduleData.length - 1)));

document.querySelectorAll('.lesson-tab').forEach((tab) => {
  tab.addEventListener('click', () => {
    if (tab.classList.contains('disabled')) return;
    document.querySelectorAll('.lesson-tab').forEach((item) => item.classList.toggle('active', item === tab));
    document.querySelectorAll('.tab-panel').forEach((panel) => panel.classList.toggle('active', panel.dataset.panel === tab.dataset.tab));
  });
});

const flowCopy = {
  source: ['01 / APPLICATION LAYER', 'Data lahir dari aktivitas nyata.', 'Transaksi, klik, stok, dan event dari aplikasi menjadi input awal pipeline.'],
  engineer: ['02 / DATA ENGINEER', 'Data dipindahkan dengan aturan.', 'Data engineer mengambil, membersihkan, memvalidasi, dan menyimpan data dengan cara yang bisa diulang.'],
  consumer: ['03 / DATA CONSUMERS', 'Data yang sama punya banyak pengguna.', 'Analyst, BI developer, dan data scientist memakai data yang sudah siap untuk kebutuhan berbeda.'],
  insight: ['04 / ACTIONABLE INSIGHT', 'Insight kembali ke bisnis.', 'Hasil analisis membantu tim memperbaiki operasi, menambah stok, atau membuat keputusan baru.']
};
document.querySelectorAll('.flow-node').forEach((node) => node.addEventListener('click', () => {
  document.querySelectorAll('.flow-node').forEach((item) => item.classList.toggle('active', item === node));
  const copy = flowCopy[node.dataset.flow];
  document.querySelector('#flow-explanation').innerHTML = `<span>${copy[0]}</span><strong>${copy[1]}</strong><p>${copy[2]}</p>`;
}));

const actionCopy = {
  extract: ['extract', '2,048 rows', 'CSV berhasil diambil ke bronze.raw_orders'],
  transform: ['transform', '1,992 clean rows', 'Schema validated · 56 invalid rows dipisahkan'],
  load: ['load', 'gold.mart_daily_orders', 'Data bersih berhasil dimuat ke warehouse'],
  run: ['pipeline complete', '98.7% success rate', 'Semua tahap ETL selesai tanpa error']
};
const consoleOutput = document.querySelector('#console-output');
document.querySelectorAll('.action-card').forEach((button) => button.addEventListener('click', () => {
  document.querySelectorAll('.action-card').forEach((item) => item.classList.remove('selected'));
  button.classList.add('selected');
  const [status, result, message] = actionCopy[button.dataset.action];
  document.querySelector('#run-status').textContent = status;
  consoleOutput.innerHTML = `<p><span>09:41:02</span> starting action: <b>${status}</b></p><p><span>09:41:03</span> <b class="ok">✓</b> ${message}</p>`;
  document.querySelector('#result-value').textContent = result;
  document.querySelector('#result-label').textContent = 'Output simulasi berhasil dibuat di belakang layar';
}));

document.querySelector('#complete-module')?.addEventListener('click', (event) => {
  event.currentTarget.innerHTML = 'Module completed <span>✓</span>';
  event.currentTarget.classList.add('completed');
  if (progressLabel) progressLabel.textContent = '25%';
  if (progressFill) progressFill.style.width = '25%';
});

document.querySelector('#video-control')?.addEventListener('click', (event) => {
  const button = event.currentTarget;
  button.textContent = button.textContent === 'Ⅱ' ? '▶' : 'Ⅱ';
  button.setAttribute('aria-label', button.textContent === 'Ⅱ' ? 'Pause lesson video' : 'Play lesson video');
});
