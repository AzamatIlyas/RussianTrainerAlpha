from __future__ import annotations

from dataclasses import dataclass
from math import atan2, cos, sin, pi
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont


OUT_DIR = Path("diploma_sections/diagrams")
SCALE = 2


def font_path(name: str) -> str:
    candidates = [
        Path(r"C:\Windows\Fonts") / name,
        Path("/usr/share/fonts/truetype/dejavu") / name,
    ]
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    return name


def font(size: int, bold: bool = False, serif: bool = False) -> ImageFont.FreeTypeFont:
    if serif:
        name = "timesbd.ttf" if bold else "times.ttf"
    else:
        name = "arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype(font_path(name), size * SCALE)


def sc(value: float) -> int:
    return round(value * SCALE)


def rect(values: Iterable[float]) -> tuple[int, int, int, int]:
    return tuple(sc(v) for v in values)


def text_size(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0], box[3] - box[1]


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    words = str(text).split()
    lines: list[str] = []
    line = ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if line and text_size(draw, candidate, fnt)[0] > max_width:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)
    return lines or [""]


def draw_text_center(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    text: str,
    fnt: ImageFont.FreeTypeFont,
    fill: str,
    max_width: float,
    line_gap: int = 5,
) -> None:
    lines = wrap(draw, text, fnt, sc(max_width))
    heights = [text_size(draw, line, fnt)[1] for line in lines]
    total_h = sum(heights) + sc(line_gap) * (len(lines) - 1)
    yy = sc(y) - total_h // 2
    for line, height in zip(lines, heights):
        width, _ = text_size(draw, line, fnt)
        draw.text((sc(x) - width // 2, yy), line, font=fnt, fill=fill)
        yy += height + sc(line_gap)


def draw_text_left(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    text: str,
    fnt: ImageFont.FreeTypeFont,
    fill: str,
    max_width: float,
    line_gap: int = 5,
) -> int:
    lines = wrap(draw, text, fnt, sc(max_width))
    yy = sc(y)
    for line in lines:
        draw.text((sc(x), yy), line, font=fnt, fill=fill)
        yy += text_size(draw, line, fnt)[1] + sc(line_gap)
    return yy


def shadow_round_rect(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float, float, float],
    radius: float,
    fill: str,
    outline: str | None = None,
    width: int = 2,
    shadow: bool = True,
) -> None:
    x1, y1, x2, y2 = xy
    if shadow:
        draw.rounded_rectangle(
            rect((x1 + 7, y1 + 10, x2 + 7, y2 + 10)),
            radius=sc(radius),
            fill=(15, 23, 42, 28),
        )
    draw.rounded_rectangle(
        rect(xy),
        radius=sc(radius),
        fill=fill,
        outline=outline,
        width=sc(width) if outline else 1,
    )


def arrow(
    draw: ImageDraw.ImageDraw,
    p1: tuple[float, float],
    p2: tuple[float, float],
    color: str = "#172033",
    width: int = 4,
) -> None:
    x1, y1 = p1
    x2, y2 = p2
    draw.line((sc(x1), sc(y1), sc(x2), sc(y2)), fill=color, width=sc(width))
    angle = atan2(y2 - y1, x2 - x1)
    size = 16
    a1 = angle + pi * 0.82
    a2 = angle - pi * 0.82
    points = [
        (sc(x2), sc(y2)),
        (sc(x2 + size * cos(a1)), sc(y2 + size * sin(a1))),
        (sc(x2 + size * cos(a2)), sc(y2 + size * sin(a2))),
    ]
    draw.polygon(points, fill=color)


def elbow(
    draw: ImageDraw.ImageDraw,
    points: list[tuple[float, float]],
    color: str = "#172033",
    width: int = 4,
) -> None:
    for start, end in zip(points, points[1:-1]):
        draw.line((sc(start[0]), sc(start[1]), sc(end[0]), sc(end[1])), fill=color, width=sc(width))
    arrow(draw, points[-2], points[-1], color=color, width=width)


def dashed_rect(draw: ImageDraw.ImageDraw, xy: tuple[float, float, float, float], color: str = "#7c3aed") -> None:
    x1, y1, x2, y2 = xy
    dash = 18
    gap = 14
    width = 4
    for x in range(sc(x1), sc(x2), sc(dash + gap)):
        draw.line((x, sc(y1), min(x + sc(dash), sc(x2)), sc(y1)), fill=color, width=sc(width))
        draw.line((x, sc(y2), min(x + sc(dash), sc(x2)), sc(y2)), fill=color, width=sc(width))
    for y in range(sc(y1), sc(y2), sc(dash + gap)):
        draw.line((sc(x1), y, sc(x1), min(y + sc(dash), sc(y2))), fill=color, width=sc(width))
        draw.line((sc(x2), y, sc(x2), min(y + sc(dash), sc(y2))), fill=color, width=sc(width))


def draw_icon(draw: ImageDraw.ImageDraw, kind: str, cx: float, cy: float, color: str = "#ffffff") -> None:
    cx_i, cy_i = sc(cx), sc(cy)
    if kind == "user":
        draw.ellipse(rect((cx - 12, cy - 24, cx + 12, cy - 1)), fill=color)
        draw.pieslice(rect((cx - 29, cy - 2, cx + 29, cy + 49)), 180, 360, fill=color)
    elif kind == "lock":
        draw.rounded_rectangle(rect((cx - 24, cy - 4, cx + 24, cy + 29)), radius=sc(7), fill=color)
        draw.arc(rect((cx - 18, cy - 35, cx + 18, cy + 9)), 180, 360, fill=color, width=sc(7))
        draw.ellipse(rect((cx - 4, cy + 9, cx + 4, cy + 17)), fill="#2563eb")
    elif kind == "home":
        draw.polygon([(sc(cx - 32), sc(cy)), (cx_i, sc(cy - 28)), (sc(cx + 32), sc(cy))], fill=color)
        draw.rectangle(rect((cx - 22, cy, cx + 22, cy + 30)), fill=color)
    elif kind == "cards":
        draw.rounded_rectangle(rect((cx - 26, cy - 20, cx + 10, cy + 32)), radius=sc(8), fill=color)
        draw.rounded_rectangle(rect((cx - 5, cy - 30, cx + 35, cy + 22)), radius=sc(8), fill="#dbeafe")
    elif kind == "check":
        draw.line((sc(cx - 29), sc(cy), sc(cx - 9), sc(cy + 21), sc(cx + 31), sc(cy - 24)), fill=color, width=sc(8), joint="curve")
    elif kind == "book":
        draw.rounded_rectangle(rect((cx - 34, cy - 26, cx - 2, cy + 28)), radius=sc(6), fill=color)
        draw.rounded_rectangle(rect((cx + 2, cy - 26, cx + 34, cy + 28)), radius=sc(6), fill="#ede9fe")
        draw.line((sc(cx), sc(cy - 24), sc(cx), sc(cy + 30)), fill="#7c3aed", width=sc(3))
    elif kind == "grammar":
        fnt = font(26, True, True)
        draw.text((cx_i - text_size(draw, "Aa", fnt)[0] // 2, cy_i - sc(24)), "Aa", font=fnt, fill=color)
    elif kind == "bot":
        draw.rounded_rectangle(rect((cx - 29, cy - 18, cx + 29, cy + 24)), radius=sc(13), fill=color)
        draw.ellipse(rect((cx - 14, cy, cx - 6, cy + 8)), fill="#0891b2")
        draw.ellipse(rect((cx + 6, cy, cx + 14, cy + 8)), fill="#0891b2")
        draw.line((cx_i, sc(cy - 18), cx_i, sc(cy - 34)), fill=color, width=sc(6))
        draw.ellipse(rect((cx - 6, cy - 41, cx + 6, cy - 29)), fill=color)
    elif kind == "profile":
        draw.ellipse(rect((cx - 16, cy - 28, cx + 16, cy + 4)), fill=color)
        draw.arc(rect((cx - 35, cy - 4, cx + 35, cy + 54)), 200, 340, fill=color, width=sc(9))
    elif kind == "db":
        draw.ellipse(rect((cx - 42, cy - 46, cx + 42, cy - 12)), fill=color)
        draw.rectangle(rect((cx - 42, cy - 29, cx + 42, cy + 32)), fill=color)
        draw.ellipse(rect((cx - 42, cy + 15, cx + 42, cy + 49)), fill=color)
        draw.arc(rect((cx - 42, cy - 7, cx + 42, cy + 27)), 0, 180, fill="#bae6fd", width=sc(4))
    elif kind == "cloud":
        draw.ellipse(rect((cx - 43, cy - 3, cx - 1, cy + 39)), fill=color)
        draw.ellipse(rect((cx - 18, cy - 27, cx + 42, cy + 39)), fill=color)
        draw.ellipse(rect((cx + 24, cy - 5, cx + 65, cy + 39)), fill=color)
        draw.rectangle(rect((cx - 43, cy + 16, cx + 65, cy + 39)), fill=color)
    elif kind == "shield":
        draw.polygon(
            [
                (cx_i, sc(cy - 43)),
                (sc(cx + 36), sc(cy - 27)),
                (sc(cx + 31), sc(cy + 20)),
                (cx_i, sc(cy + 49)),
                (sc(cx - 31), sc(cy + 20)),
                (sc(cx - 36), sc(cy - 27)),
            ],
            fill=color,
        )
    elif kind == "chart":
        draw.rounded_rectangle(rect((cx - 30, cy + 6, cx - 16, cy + 36)), radius=sc(3), fill=color)
        draw.rounded_rectangle(rect((cx - 7, cy - 24, cx + 7, cy + 36)), radius=sc(3), fill=color)
        draw.rounded_rectangle(rect((cx + 16, cy - 5, cx + 30, cy + 36)), radius=sc(3), fill=color)
    elif kind == "x":
        draw.line((sc(cx - 22), sc(cy - 22), sc(cx + 22), sc(cy + 22)), fill=color, width=sc(8))
        draw.line((sc(cx + 22), sc(cy - 22), sc(cx - 22), sc(cy + 22)), fill=color, width=sc(8))


@dataclass
class Node:
    x: float
    y: float
    w: float
    h: float
    title: str
    subtitle: str
    color: str
    icon: str


def draw_node(draw: ImageDraw.ImageDraw, node: Node, light: str = "#f8fbff") -> None:
    shadow_round_rect(draw, (node.x, node.y, node.x + node.w, node.y + node.h), 18, light, node.color, 3)
    draw.ellipse(rect((node.x + 25, node.y + node.h / 2 - 34, node.x + 93, node.y + node.h / 2 + 34)), fill=node.color)
    draw_icon(draw, node.icon, node.x + 59, node.y + node.h / 2)
    title_bottom = draw_text_left(draw, node.x + 122, node.y + 25, node.title, font(22, True), "#0f2743", node.w - 145, 4)
    subtitle_y = max(node.y + 58, title_bottom / SCALE + 7)
    draw_text_left(draw, node.x + 122, subtitle_y, node.subtitle, font(17), "#1f3b57", node.w - 145, 4)


def draw_card(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    title: str,
    subtitle: str,
    bullets: list[str],
    color: str,
    light: str,
    icon_kind: str,
) -> None:
    w, h = 300, 345
    shadow_round_rect(draw, (x, y, x + w, y + h), 18, light, color, 3)
    draw.rounded_rectangle(rect((x, y, x + w, y + 88)), radius=sc(18), fill=color)
    draw.ellipse(rect((x + 25, y + 16, x + 81, y + 72)), fill=(255, 255, 255, 55))
    draw_icon(draw, icon_kind, x + 53, y + 44)
    draw_text_center(draw, x + 165, y + 44, title, font(18, True), "#ffffff", 170, 2)
    draw_text_center(draw, x + w / 2, y + 110, subtitle, font(16, True), color, w - 30, 2)
    yy = y + 145
    for item in bullets:
        draw.ellipse(rect((x + 31, yy + 3, x + 40, yy + 12)), fill=color)
        yy2 = draw_text_left(draw, x + 53, yy, item, font(16), "#172033", w - 70, 3)
        yy = max(yy + 39, yy2 / SCALE + 8)


def base_canvas(width: int, height: int) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (width * SCALE, height * SCALE), "#f7fbff")
    draw = ImageDraw.Draw(img, "RGBA")
    draw.rounded_rectangle(rect((55, 55, width - 55, height - 55)), radius=sc(38), fill="#ffffff", outline="#dbeafe", width=sc(4))
    return img, draw


def save_image(img: Image.Image, path: Path, width: int, height: int) -> None:
    img = img.resize((width, height), Image.Resampling.LANCZOS)
    img.save(path, "PNG", optimize=True)


def schema1() -> None:
    width, height = 2400, 1450
    img, draw = base_canvas(width, height)
    dashed_rect(draw, (110, 260, 2290, 1215))
    draw_text_left(draw, 120, 90, "RUSSIANTRAINER ПЛАТФОРМАСЫНЫҢ ЖАЛПЫ АРХИТЕКТУРАСЫ", font(27, True), "#0f172a", 1500)
    draw_text_center(draw, 2260, 112, "Схема-1", font(30, True, True), "#0f172a", 200)

    draw_node(draw, Node(210, 205, 360, 98, "ПАЙДАЛАНУШЫ", "Кіру / оқу", "#f59e0b", "user"))
    draw_node(draw, Node(700, 205, 430, 98, "АВТОРИЗАЦИЯ", "Кіру / Тіркелу / Refresh token", "#2563eb", "lock"))
    draw_node(draw, Node(1260, 205, 430, 98, "СӘТТІ КІРУ", "Жүйеге рұқсат берілді", "#16a34a", "check"))
    draw_node(draw, Node(850, 335, 360, 88, "ҚАТЕ ДЕРЕКТЕР", "Қате хабарлама", "#dc2626", "x"), "#fff1f2")
    draw_node(draw, Node(870, 455, 640, 112, "БАСТЫ БЕТ (DASHBOARD)", "Жеке кабинет, XP, деңгей және негізгі статистика", "#7c3aed", "home"), "#f5f3ff")

    arrow(draw, (570, 254), (700, 254))
    arrow(draw, (1130, 254), (1260, 254), "#16a34a")
    elbow(draw, [(915, 303), (915, 335)], "#dc2626")
    elbow(draw, [(1475, 303), (1475, 408), (1510, 408), (1510, 455)], "#16a34a")

    modules = [
        (160, "СӨЗДІК ЖӘНЕ FLASHCARDS", "Сөз жаттау", ["Сөздерді қарау", "Жеке сөздікке қосу", "Дұрыс/қате жауап", "Learned күйін белгілеу"], "#2563eb", "#eff6ff", "cards"),
        (520, "ТЕСТТЕР", "Білімді тексеру", ["Тест сұрақтары", "Жауап жіберу", "Нәтиже алу", "Тест тарихы"], "#16a34a", "#f0fdf4", "check"),
        (880, "ГРАММАТИКА", "Теория және сұрақтар", ["Тақырыптарды қарау", "Ережелерді оқу", "Грамматика сұрақтары", "Тақырып бойынша практика"], "#f97316", "#fff7ed", "grammar"),
        (1240, "КІТАПТАР", "Оқу материалдары", ["Кітаптар тізімі", "PDF жүктеу", "Мұқаба суреттері", "R2 файл сақтау"], "#7c3aed", "#f5f3ff", "book"),
        (1600, "AI КӨМЕКШІ", "Тілдік практика", ["Сұрақ қою", "Жауап алу", "Қатені түзету", "Чат тарихы"], "#0891b2", "#ecfeff", "bot"),
        (1960, "ПРОФИЛЬ ЖӘНЕ СТАТИСТИКА", "Жеке прогресс", ["XP және деңгей", "Үйренілген сөздер", "Аяқталған тесттер", "Streak көрсеткіші"], "#f59e0b", "#fffbeb", "chart"),
    ]
    for x, title, subtitle, bullets, color, light, icon_kind in modules:
        draw_card(draw, x, 590, title, subtitle, bullets, color, light, icon_kind)
        elbow(draw, [(1190, 567), (1190, 610), (x + 150, 610), (x + 150, 590)], color)
        elbow(draw, [(x + 150, 935), (x + 150, 980), (1200, 980), (1200, 1030)], color, 3)

    draw_node(draw, Node(500, 1050, 390, 105, "ҚАУІПСІЗДІК", "JWT, role-based access, CORS", "#2563eb", "shield"), "#eff6ff")
    draw_node(draw, Node(945, 1030, 510, 125, "BACKEND API + ДЕРЕКҚОР", "FastAPI, SQLAlchemy, PostgreSQL/Neon", "#0ea5e9", "db"), "#f0f9ff")
    draw_node(draw, Node(1510, 1050, 390, 105, "ФАЙЛ САҚТАУ", "Cloudflare R2: PDF және мұқаба", "#0891b2", "cloud"), "#ecfeff")
    draw_node(draw, Node(1510, 1192, 390, 105, "AI ИНТЕГРАЦИЯ", "Groq API: жауап және түзету", "#9333ea", "bot"), "#faf5ff")
    draw_node(draw, Node(500, 1192, 390, 105, "ПРОГРЕСС", "XP, level, test history, streak", "#059669", "chart"), "#ecfdf5")

    arrow(draw, (890, 1102), (945, 1102), "#2563eb")
    arrow(draw, (1455, 1102), (1510, 1102))
    arrow(draw, (1455, 1244), (1510, 1244))
    arrow(draw, (945, 1244), (890, 1244), "#059669")
    elbow(draw, [(1900, 1102), (2210, 1102), (2210, 255), (1690, 255)], "#7c3aed", 3)
    draw_text_center(
        draw,
        1200,
        1365,
        "Frontend: React + TypeScript + Vite  •  Backend: FastAPI  •  Database: PostgreSQL/Neon  •  Storage: Cloudflare R2  •  AI: Groq API",
        font(18, True),
        "#334155",
        2100,
    )
    save_image(img, OUT_DIR / "russiantrainer_schema_1_architecture.png", width, height)


def module_stack(draw: ImageDraw.ImageDraw, x: float, y: float, color: str, light: str, title: str, icon_kind: str, items: list[str]) -> None:
    w, header_h, item_h, gap = 265, 86, 70, 16
    shadow_round_rect(draw, (x, y, x + w, y + header_h), 16, color, color, 1)
    draw.ellipse(rect((x + 19, y + 16, x + 73, y + 70)), fill=(255, 255, 255, 55))
    draw_icon(draw, icon_kind, x + 46, y + 43)
    draw_text_center(draw, x + 153, y + 43, title, font(17, True), "#ffffff", 135, 2)
    for index, item in enumerate(items):
        yy = y + header_h + 18 + index * (item_h + gap)
        shadow_round_rect(draw, (x, yy, x + w, yy + item_h), 14, light, color, 2)
        draw_text_center(draw, x + w / 2, yy + item_h / 2, item, font(15, True), "#172033", w - 28, 3)
        if index < len(items) - 1:
            arrow(draw, (x + w / 2, yy + item_h), (x + w / 2, yy + item_h + gap), color, 3)


def schema2() -> None:
    width, height = 1800, 2400
    img, draw = base_canvas(width, height)
    center = width / 2
    draw_text_left(draw, 110, 90, "RUSSIANTRAINER ПАЙДАЛАНУШЫ СЦЕНАРИЙІ", font(25, True), "#0f172a", 1100)
    draw_text_center(draw, 1690, 112, "Схема-2", font(30, True, True), "#0f172a", 200)

    draw_node(draw, Node(650, 175, 500, 104, "ПАЙДАЛАНУШЫ", "Орыс тілін үйренуші", "#0f4c81", "user"), "#e0f2fe")
    draw_node(draw, Node(610, 360, 580, 110, "АВТОРИЗАЦИЯ ЖҮЙЕСІ", "Кіру / Тіркелу / Token тексеру", "#7c3aed", "lock"), "#f5f3ff")
    arrow(draw, (center, 279), (center, 360))
    elbow(draw, [(center, 470), (center, 540), (525, 540), (525, 640)])
    elbow(draw, [(center, 540), (1275, 540), (1275, 640)])
    draw_text_center(draw, 480, 515, "Дұрыс деректер", font(17, True), "#16a34a", 220)
    draw_text_center(draw, 1285, 515, "Қате деректер", font(17, True), "#dc2626", 220)
    draw_node(draw, Node(375, 640, 500, 106, "БАСТЫ БЕТ", "Dashboard: XP, level, statistics", "#2563eb", "home"), "#eff6ff")
    draw_node(draw, Node(1095, 640, 500, 106, "ҚАТЕ ХАБАРЛАМА", "Қайта енгізу", "#dc2626", "x"), "#fff1f2")
    elbow(draw, [(1345, 746), (1345, 815), (1110, 815), (1110, 470)], "#dc2626")

    starts = [(265, 130), (572, 440), (884, 750), (1195, 1060), (1502, 1370)]
    for branch_x, module_x in starts:
        elbow(draw, [(625, 746), (625, 842), (branch_x, 842), (branch_x, 920)])

    modules = [
        (130, "#2563eb", "#eff6ff", "FLASHCARDS", "cards", ["Сөздерді алу", "Карточка көрсету", "Дұрыс/қате белгілеу"]),
        (440, "#16a34a", "#f0fdf4", "ТЕСТТЕР", "check", ["Тест таңдау", "Сұрақтарға жауап беру", "Нәтиже сақтау"]),
        (750, "#f97316", "#fff7ed", "ГРАММАТИКА", "grammar", ["Тақырып таңдау", "Ережені оқу", "Сұрақтарды орындау"]),
        (1060, "#7c3aed", "#f5f3ff", "КІТАПТАР", "book", ["Кітаптарды қарау", "PDF сілтемесін алу", "Материалды оқу"]),
        (1370, "#0891b2", "#ecfeff", "AI КӨМЕКШІ", "bot", ["Сұрақ қою", "AI жауап алады", "Қатені түзету"]),
    ]
    for x, color, light, title, icon_kind, items in modules:
        module_stack(draw, x, 920, color, light, title, icon_kind, items)
        last_y = 920 + 86 + 18 + 2 * (70 + 16) + 70
        elbow(draw, [(x + 132.5, last_y), (x + 132.5, 1520), (center, 1520), (center, 1605)], color, 3)

    draw_node(draw, Node(570, 1605, 660, 110, "ПРОГРЕСС ЖӘНЕ АНАЛИТИКА", "XP • деңгей • тест тарихы • learned words • streak", "#f59e0b", "chart"), "#fffbeb")
    draw_node(draw, Node(570, 1810, 660, 110, "ДЕРЕКТЕРДІ САҚТАУ", "PostgreSQL/Neon + SQLAlchemy models", "#0ea5e9", "db"), "#f0f9ff")
    draw_node(draw, Node(570, 2015, 660, 110, "ПАЙДАЛАНУШЫ ПРОФИЛІ", "Жеке мәліметтер • қауіпсіздік • жүйеден шығу", "#0891b2", "profile"), "#ecfeff")
    arrow(draw, (center, 1715), (center, 1810))
    arrow(draw, (center, 1920), (center, 2015))

    draw_node(draw, Node(130, 1760, 360, 112, "ҚАУІПСІЗДІК", "JWT, CORS, role access", "#2563eb", "shield"), "#eff6ff")
    draw_node(draw, Node(1280, 1760, 430, 118, "СЫРТҚЫ СЕРВИСТЕР", "Groq API және R2", "#9333ea", "cloud"), "#faf5ff")
    arrow(draw, (490, 1816), (570, 1816), "#2563eb")
    arrow(draw, (1230, 1816), (1280, 1816), "#9333ea")
    elbow(draw, [(1230, 2070), (1580, 2070), (1580, 2270), (85, 2270), (85, 230), (650, 230)], "#7c3aed", 3)
    draw_text_center(
        draw,
        center,
        2325,
        "Цикл: пайдаланушы жүйеге кіріп, оқу модульдерін қолданады; нәтиже дерекқорда сақталып, Dashboard пен Profile беттерінде көрсетіледі.",
        font(18, True),
        "#334155",
        1550,
    )
    save_image(img, OUT_DIR / "russiantrainer_schema_2_user_flow.png", width, height)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    schema1()
    schema2()
    (OUT_DIR / "README.md").write_text(
        "\n".join(
            [
                "# RussianTrainer диаграммалары",
                "",
                "- `russiantrainer_schema_1_architecture.png` — жалпы жүйе архитектурасы.",
                "- `russiantrainer_schema_2_user_flow.png` — пайдаланушы сценарийі.",
                "",
                "Word құжатына қою үшін PNG файлдарын қолдан.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    print(OUT_DIR / "russiantrainer_schema_1_architecture.png")
    print(OUT_DIR / "russiantrainer_schema_2_user_flow.png")


if __name__ == "__main__":
    main()
