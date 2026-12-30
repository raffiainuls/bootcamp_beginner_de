"""Render a short, captioned Docker explainer video for Module 01."""
from pathlib import Path
import math
import shutil
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "platform" / "exports" / "docker-analogy-explainer.mp4"
REFERENCE = ROOT / "pertemuan-1" / "assets" / "analogi-docker.jpeg"
W, H, FPS = 1280, 720, 24
BG = "#0d0f0e"
PANEL = "#172019"
INK = "#f1f4ed"
MUTED = "#a2ada3"
GREEN = "#b7f34a"
BLUE = "#77b7ff"
ORANGE = "#ff9d54"
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
MONO = "/System/Library/Fonts/Menlo.ttc"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(text, width, f):
    words, lines, line = text.split(), [], ""
    for word in words:
        trial = f"{line} {word}".strip()
        if ImageDraw.Draw(Image.new("RGB", (1, 1))).textbbox((0, 0), trial, font=f)[2] <= width:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def text_center(draw, xy, text, f, fill=INK, spacing=8):
    x, y = xy
    lines = text.split("\n")
    boxes = [draw.textbbox((0, 0), line, font=f) for line in lines]
    total = sum(b[3] - b[1] for b in boxes) + spacing * (len(lines) - 1)
    top = y - total / 2
    for line, box in zip(lines, boxes):
        draw.text((x - (box[2] - box[0]) / 2, top), line, font=f, fill=fill)
        top += box[3] - box[1] + spacing


def text_box(draw, xy, text, width, f, fill=MUTED, spacing=8):
    x, y = xy
    lines = wrap(text, width, f)
    for line in lines:
        draw.text((x, y), line, font=f, fill=fill)
        y += f.size + spacing


def rounded(draw, box, fill, outline=None, radius=18, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def background(draw, t):
    draw.rectangle((0, 0, W, H), fill=BG)
    for x in range(0, W, 48):
        draw.line((x, 0, x, H), fill="#152019", width=1)
    for y in range(0, H, 48):
        draw.line((0, y, W, y), fill="#152019", width=1)
    draw.ellipse((W - 390, -230, W + 160, 320), fill="#1a2c1b")
    draw.ellipse((-250, H - 240, 300, H + 260), fill="#101c27")


def header(draw, scene, title):
    draw.text((54, 38), "DATAFLOW ACADEMY", font=font(FONT_BOLD, 18), fill=GREEN)
    draw.text((W - 410, 42), f"MODULE 01  ·  SCENE {scene:02d}", font=font(MONO, 14), fill=MUTED)
    draw.line((54, 78, W - 54, 78), fill="#2b392e", width=1)
    draw.text((54, 108), title, font=font(FONT_BOLD, 31), fill=INK)


def footer(draw, caption, progress):
    draw.rectangle((0, H - 90, W, H), fill="#101411")
    draw.line((54, H - 90, W - 54, H - 90), fill="#2b392e", width=1)
    draw.text((54, H - 68), "NARASI", font=font(MONO, 12), fill=GREEN)
    text_box(draw, (150, H - 71), caption, W - 300, font(FONT, 16), fill=INK, spacing=3)
    draw.rectangle((54, H - 12, W - 54, H - 8), fill="#2b392e")
    draw.rectangle((54, H - 12, 54 + int((W - 108) * progress), H - 8), fill=GREEN)


def bowl(draw, cx, cy, happy, label):
    draw.ellipse((cx - 76, cy - 10, cx + 76, cy + 34), fill="#f3c27b", outline="#9c713e", width=3)
    draw.arc((cx - 76, cy - 10, cx + 76, cy + 73), 0, 180, fill="#f7dfbc", width=8)
    draw.line((cx - 52, cy + 22, cx + 52, cy + 22), fill="#bb7a3f", width=3)
    draw.ellipse((cx - 11, cy + 22, cx - 4, cy + 29), fill="#1b211c")
    draw.ellipse((cx + 4, cy + 22, cx + 11, cy + 29), fill="#1b211c")
    if happy:
        draw.arc((cx - 17, cy + 25, cx + 17, cy + 45), 0, 180, fill="#1b211c", width=3)
    else:
        draw.arc((cx - 17, cy + 33, cx + 17, cy + 48), 180, 360, fill="#1b211c", width=3)
    text_center(draw, (cx, cy + 95), label, font(FONT_BOLD, 20), GREEN if happy else ORANGE)


def person(draw, cx, cy, color):
    draw.ellipse((cx - 22, cy - 90, cx + 22, cy - 46), fill="#f0b38f")
    draw.ellipse((cx - 27, cy - 98, cx + 27, cy - 68), fill="#3a2821")
    draw.rounded_rectangle((cx - 38, cy - 43, cx + 38, cy + 38), radius=17, fill=color)
    draw.line((cx - 25, cy + 38, cx - 42, cy + 88), fill=color, width=12)
    draw.line((cx + 25, cy + 38, cx + 42, cy + 88), fill=color, width=12)
    draw.line((cx - 38, cy - 15, cx - 74, cy + 25), fill="#f0b38f", width=9)
    draw.line((cx + 38, cy - 15, cx + 74, cy + 25), fill="#f0b38f", width=9)


def scene_intro(frame, p):
    d = ImageDraw.Draw(frame); background(d, p); header(d, 1, "Mengapa kita membutuhkan Docker?")
    text_center(d, (W / 2, 315), "Resep sama.\nHasil bisa berbeda.", font(FONT_BOLD, 56), INK, 10)
    text_center(d, (W / 2, 470), "Analogi Docker dengan memasak mie instan", font(FONT, 24), GREEN)
    footer(d, "Sebelum memahami Docker, kita lihat dulu masalah yang terjadi ketika environment berbeda.", p)


def scene_without(frame, p):
    d = ImageDraw.Draw(frame); background(d, p); header(d, 2, "Tanpa Docker: environment berbeda")
    rounded(d, (70, 180, 600, 565), PANEL, "#36453a", 20, 2); rounded(d, (680, 180, 1210, 565), PANEL, "#36453a", 20, 2)
    text_center(d, (335, 220), "Dapur Ina", font(FONT_BOLD, 25), BLUE)
    text_center(d, (945, 220), "Dapur Tina", font(FONT_BOLD, 25), ORANGE)
    person(d, 235, 350, "#397d77"); person(d, 845, 350, "#a4634e")
    for x, y, txt in [(130, 285, "air bersih"), (365, 285, "kompor baik"), (740, 285, "air berbeda"), (975, 285, "kompor berbeda")]:
        text_center(d, (x, y), txt, font(MONO, 13), MUTED)
    bowl(d, 350, 435, True, "Lezat"); bowl(d, 955, 435, False, "Kurang lezat")
    footer(d, "Dengan alat, bahan, dan lingkungan yang berbeda, hasil memasak mie bisa berbeda.", p)


def scene_package(frame, p):
    d = ImageDraw.Draw(frame); background(d, p); header(d, 3, "Docker: semua kebutuhan dibungkus bersama")
    rounded(d, (250, 180, 1030, 525), "#182a1b", GREEN, 24, 3)
    text_center(d, (640, 220), "DOCKER CONTAINER", font(MONO, 24), GREEN)
    items = [(360, 300, "air"), (520, 300, "mie"), (680, 300, "telur"), (840, 300, "bumbu"), (500, 420, "alat"), (780, 420, "resep")]
    for x, y, label in items:
        rounded(d, (x - 52, y - 27, x + 52, y + 27), "#263b29", "#587555", 12, 1)
        text_center(d, (x, y), label, font(MONO, 14), INK)
    text_center(d, (640, 595), "Bahan + alat + aturan memasak = environment yang sama", font(FONT_BOLD, 23), INK)
    footer(d, "Container Docker membungkus aplikasi, dependency, konfigurasi, dan kebutuhan runtime dalam satu environment.", p)


def scene_with(frame, p):
    d = ImageDraw.Draw(frame); background(d, p); header(d, 4, "Dengan Docker: hasil lebih konsisten")
    rounded(d, (70, 180, 600, 565), PANEL, "#496443", 20, 2); rounded(d, (680, 180, 1210, 565), PANEL, "#496443", 20, 2)
    text_center(d, (335, 220), "Ina + container yang sama", font(FONT_BOLD, 22), GREEN)
    text_center(d, (945, 220), "Tina + container yang sama", font(FONT_BOLD, 22), GREEN)
    person(d, 235, 350, "#397d77"); person(d, 845, 350, "#a4634e")
    rounded(d, (310, 265, 500, 355), "#1d321f", GREEN, 14, 2); rounded(d, (920, 265, 1110, 355), "#1d321f", GREEN, 14, 2)
    text_center(d, (405, 310), "Docker\ncontainer", font(MONO, 15), GREEN)
    text_center(d, (1015, 310), "Docker\ncontainer", font(MONO, 15), GREEN)
    bowl(d, 350, 435, True, "Lezat"); bowl(d, 955, 435, True, "Lezat")
    footer(d, "Karena environment-nya sama, proses dapat berjalan lebih konsisten di komputer yang berbeda.", p)


def scene_software(frame, p):
    d = ImageDraw.Draw(frame); background(d, p); header(d, 5, "Dari analogi mie ke aplikasi")
    rounded(d, (235, 170, 1045, 535), "#182a1b", GREEN, 24, 3)
    text_center(d, (640, 215), "DOCKER CONTAINER", font(MONO, 24), GREEN)
    labels = [(380, 310, "application"), (640, 310, "libraries"), (900, 310, "dependencies"), (510, 440, "configuration"), (770, 440, "runtime")]
    for x, y, label in labels:
        rounded(d, (x - 90, y - 27, x + 90, y + 27), "#263b29", "#587555", 12, 1)
        text_center(d, (x, y), label, font(MONO, 14), INK)
    text_center(d, (640, 600), "Aplikasi berjalan dengan kebutuhan yang sama", font(FONT_BOLD, 23), INK)
    footer(d, "Di software, isi container bukan bahan masakan, tetapi aplikasi dan seluruh kebutuhan yang membuatnya bisa berjalan.", p)


def scene_data(frame, p):
    d = ImageDraw.Draw(frame); background(d, p); header(d, 6, "Docker dalam data engineering")
    names = ["PostgreSQL", "Python ETL", "Kafka", "Airflow"]
    xs = [160, 465, 770, 1075]
    for x, name in zip(xs, names):
        rounded(d, (x - 110, 260, x + 110, 420), "#182a1b", GREEN, 18, 2)
        text_center(d, (x, 315), "CONTAINER", font(MONO, 12), GREEN)
        text_center(d, (x, 370), name, font(FONT_BOLD, 19), INK)
    for start in xs[:-1]:
        d.line((start + 112, 340, start + 190, 340), fill=BLUE, width=3)
        d.polygon([(start + 190, 340), (start + 177, 333), (start + 177, 347)], fill=BLUE)
    text_center(d, (640, 530), "Beberapa service dapat dijalankan terisolasi", font(FONT_BOLD, 27), INK)
    footer(d, "Docker membantu menjalankan PostgreSQL, Python ETL, Kafka, Airflow, dan service pipeline lainnya.", p)


def scene_end(frame, p):
    d = ImageDraw.Draw(frame); background(d, p); header(d, 7, "Kesimpulan")
    cards = [(115, "Tanpa Docker", "environment\nberbeda", ORANGE), (460, "Dengan Docker", "kebutuhan\ndibungkus", GREEN), (805, "Hasil", "lebih\nkonsisten", BLUE)]
    for x, title, body, color in cards:
        rounded(d, (x, 205, x + 260, 475), PANEL, color, 20, 2)
        text_center(d, (x + 130, 255), title, font(FONT_BOLD, 20), color)
        text_center(d, (x + 130, 345), body, font(FONT_BOLD, 31), INK)
    d.line((375, 340, 445, 340), fill=MUTED, width=3); d.line((725, 340, 795, 340), fill=MUTED, width=3)
    text_center(d, (640, 565), "Docker membantu menjaga environment tetap konsisten.", font(FONT_BOLD, 25), GREEN)
    footer(d, "Seperti pembungkus yang membawa bahan dan alat yang sama, Docker membawa kebutuhan aplikasi agar hasilnya konsisten.", p)


def render_frame(index, total):
    frame = Image.new("RGB", (W, H), BG)
    progress = index / max(1, total - 1)
    duration = 6 * FPS
    scene = min(index // duration, 6)
    local = (index % duration) / duration
    renderers = [scene_intro, scene_without, scene_package, scene_with, scene_software, scene_data, scene_end]
    renderers[scene](frame, progress)
    if local < 0.18 and scene > 0:
        overlay = Image.new("RGBA", (W, H), (13, 15, 14, int((0.18 - local) / 0.18 * 255)))
        frame = Image.alpha_composite(frame.convert("RGBA"), overlay).convert("RGB")
    return frame


def main():
    total = 7 * 6 * FPS
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="docker-video-") as tmp:
        tmp_path = Path(tmp)
        for index in range(total):
            render_frame(index, total).save(tmp_path / f"frame_{index:05d}.png")
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
            "-i", str(tmp_path / "frame_%05d.png"), "-c:v", "libx264",
            "-pix_fmt", "yuv420p", "-crf", "19", "-movflags", "+faststart", str(OUT)
        ], check=True)
    print(f"Created {OUT} ({OUT.stat().st_size / 1024 / 1024:.1f} MB)")


if __name__ == "__main__":
    main()
