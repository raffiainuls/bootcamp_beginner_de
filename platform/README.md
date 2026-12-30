# DataFlow Academy — platform prototype

Prototype classroom untuk platform belajar data engineering yang menekankan pemahaman lewat visualisasi alur data.

## Jalankan lokal

```bash
python3 -m http.server 4174 --directory platform
```

Buka `http://localhost:4174`.

## Isi versi pertama

- Hero dengan animasi pipeline live: Source → Transform → Warehouse.
- Node pipeline dapat diklik untuk menjelaskan peran tiap tahap.
- Learning path 4 tahap: foundation, core skill, systems, capstone.
- Module library 8 tahap dari fundamental, Python, cleaning, SQL, ETL, ELT/dbt, orchestration, sampai capstone.
- Detail tiap modul berisi lessons, labs, tags materi, dan output belajar.
- Animated explainer Module 01 dengan scene data lahir → data engineer → data consumers → actionable insight, lengkap dengan play/pause/restart dan caption.
- Layout online classroom: sidebar menu modul, tab Video/Materi/Flow/Praktik, checklist, progress, dan panel output.
- Guided practice tanpa code: user memilih action, simulator menjalankan proses ETL di belakang, lalu console menampilkan hasil.

## Video Docker

Video animasi captioned tersedia di `exports/docker-analogy-explainer.mp4` dan sudah terhubung ke tab Video classroom. Untuk render ulang setelah mengubah storyboard:

```bash
python3 platform/render_docker_video.py
```
- Use case lab: operational command center, trending signals, inventory watchtower.
- Responsive layout dan dukungan `prefers-reduced-motion` melalui animasi yang tidak menjadi satu-satunya cara memahami konten.
