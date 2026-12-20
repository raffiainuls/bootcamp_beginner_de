const clock = document.querySelector('#clock');
let seconds = 0;
setInterval(() => {
  seconds += 1;
  const h = String(Math.floor(seconds / 3600)).padStart(2, '0');
  const m = String(Math.floor((seconds % 3600) / 60)).padStart(2, '0');
  const s = String(seconds % 60).padStart(2, '0');
  if (clock) clock.textContent = `${h}:${m}:${s}`;
}, 1000);

const nodes = document.querySelectorAll('.pipeline-node');
nodes.forEach((node, index) => {
  node.addEventListener('click', () => {
    nodes.forEach((item) => item.classList.remove('selected'));
    node.classList.add('selected');
    const labels = ['Source: data masuk dari CSV atau API.', 'Transform: data dibersihkan dan divalidasi.', 'Warehouse: data siap dianalisis.'];
    node.querySelector('b').textContent = labels[index];
  });
});

const revealItems = document.querySelectorAll('.feature-card, .path-step, .case-card');
const observer = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (entry.isIntersecting) {
      entry.target.classList.add('visible');
      observer.unobserve(entry.target);
    }
  });
}, { threshold: 0.14 });
revealItems.forEach((item) => observer.observe(item));

document.querySelectorAll('.module-trigger').forEach((trigger) => {
  trigger.addEventListener('click', () => {
    const item = trigger.closest('.module-item');
    const willOpen = !item.classList.contains('is-open');
    item.classList.toggle('is-open', willOpen);
    trigger.setAttribute('aria-expanded', String(willOpen));
    trigger.querySelector('.module-toggle').textContent = willOpen ? '−' : '+';
  });
});

const scenes = [...document.querySelectorAll('.explainer-video .scene')];
const videoPlay = document.querySelector('#video-play');
const videoRestart = document.querySelector('#video-restart');
const videoBar = document.querySelector('#video-progress-bar');
const videoCaption = document.querySelector('#video-caption');
const captions = [
  'Data lahir dari aplikasi dan sistem operasional.',
  'Data engineer membuat data lebih rapi, aman, dan siap digunakan.',
  'Analyst, BI, dan data scientist memakai data untuk kebutuhan berbeda.',
  'Insight dipakai kembali untuk membuat keputusan bisnis.'
];
let sceneIndex = 0;
let videoRunning = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
let videoTimer;
function renderScene() {
  scenes.forEach((scene, index) => scene.classList.toggle('is-active', index === sceneIndex));
  if (videoBar) videoBar.style.width = `${((sceneIndex + 1) / scenes.length) * 100}%`;
  if (videoCaption) videoCaption.textContent = captions[sceneIndex];
}
function scheduleScene() {
  clearInterval(videoTimer);
  if (videoRunning) videoTimer = setInterval(() => { sceneIndex = (sceneIndex + 1) % scenes.length; renderScene(); }, 3600);
}
videoPlay?.addEventListener('click', () => {
  videoRunning = !videoRunning;
  videoPlay.textContent = videoRunning ? 'Ⅱ' : '▶';
  videoPlay.setAttribute('aria-label', videoRunning ? 'Pause video animasi' : 'Play video animasi');
  scheduleScene();
});
videoRestart?.addEventListener('click', () => { sceneIndex = 0; videoRunning = true; videoPlay.textContent = 'Ⅱ'; renderScene(); scheduleScene(); });
renderScene();
scheduleScene();
