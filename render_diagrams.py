from pathlib import Path
from html import escape
import cairosvg
from lxml import etree

ROOT = Path(__file__).parent
IMG = ROOT / "diagrams" / "images"
SRC = ROOT / "diagrams" / "source"
IMG.mkdir(parents=True, exist_ok=True)
SRC.mkdir(parents=True, exist_ok=True)


class SVG:
    """Small SVG diagram helper. PNGs are previews; SVGs stay crisp when zoomed."""
    def __init__(self, w, h, title, subtitle=""):
        self.w, self.h = w, h
        self.parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs>
  <marker id="arrow" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L10,5 L0,10 z" fill="#596b7d"/></marker>
  <marker id="arrowBlue" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L10,5 L0,10 z" fill="#2364aa"/></marker>
  <marker id="arrowPurple" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L10,5 L0,10 z" fill="#7652a8"/></marker>
  <marker id="arrowGreen" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L10,5 L0,10 z" fill="#2c8a65"/></marker>
  <filter id="shadow" x="-15%" y="-15%" width="130%" height="140%"><feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#0f172a" flood-opacity="0.08"/></filter>
</defs>
<rect width="100%" height="100%" fill="#ffffff"/>
''']
        self.text(55, 62, title, size=34, weight=700, fill="#152536")
        if subtitle:
            self.text(55, 101, subtitle, size=19, fill="#596a7c")

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, value, size=18, weight=400, fill="#243342", anchor="start", italic=False):
        style = "font-style:italic;" if italic else ""
        self.add(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, Arial, sans-serif" font-size="{size}px" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" style="{style}">{escape(str(value))}</text>')

    def multiline(self, x, y, lines, size=18, weight=400, fill="#243342", anchor="middle", line_h=None):
        if isinstance(lines, str):
            lines = [lines]
        line_h = line_h or int(size * 1.35)
        self.add(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, Arial, sans-serif" font-size="{size}px" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">')
        for i, line in enumerate(lines):
            self.add(f'<tspan x="{x}" dy="{0 if i == 0 else line_h}">{escape(str(line))}</tspan>')
        self.add("</text>")

    def rect(self, x, y, w, h, fill="#f4f6f8", stroke="#718096", radius=16, sw=2, shadow=False):
        filt = ' filter="url(#shadow)"' if shadow else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" ry="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{filt}/>')

    def task(self, x, y, w, h, title, lines=(), kind="normal"):
        colors = {
            "normal": ("#f4f7fb", "#60758c", "#243342"),
            "api": ("#e9f2ff", "#2364aa", "#123456"),
            "ml": ("#f1eaff", "#7652a8", "#382456"),
            "data": ("#e9f7f1", "#2c8a65", "#164b38"),
            "fallback": ("#fff5e8", "#b7791f", "#5b3a10"),
            "warning": ("#fff1f0", "#c75b55", "#682c29"),
            "feedback": ("#eef8f3", "#2c8a65", "#164b38"),
        }
        fill, stroke, color = colors[kind]
        self.rect(x, y, w, h, fill, stroke, 15, 2.2, True)
        title_lines = title.split("\n") if isinstance(title, str) else list(title)
        lines = list(lines)
        title_h = 26
        body_h = 23
        total = len(title_lines) * title_h + len(lines) * body_h
        start_y = y + (h - total) / 2 + 19
        self.multiline(x + w / 2, start_y, title_lines, size=20, weight=700, fill=color, line_h=title_h)
        if lines:
            self.multiline(x + w / 2, start_y + len(title_lines) * title_h + 5, lines, size=18, weight=400, fill=color, line_h=body_h)

    def lane(self, x, y, w, h, label, fill):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="#a8b4c0" stroke-width="1.5"/>')
        self.add(f'<rect x="{x}" y="{y}" width="180" height="{h}" fill="#edf1f5" stroke="#a8b4c0" stroke-width="1.5"/>')
        self.multiline(x + 90, y + h / 2 - 10, label, size=18, weight=700, fill="#435467", line_h=25)

    def event(self, cx, cy, r, label="", kind="start"):
        sw = 3 if kind in ("start", "message") else 5
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#ffffff" stroke="#34495e" stroke-width="{sw}"/>')
        if kind == "message":
            self.add(f'<rect x="{cx-14}" y="{cy-9}" width="28" height="18" rx="2" fill="none" stroke="#34495e" stroke-width="1.8"/>')
            self.add(f'<path d="M{cx-14},{cy-8} L{cx},{cy+2} L{cx+14},{cy-8}" fill="none" stroke="#34495e" stroke-width="1.8"/>')
        if label:
            self.multiline(cx, cy + r + 24, label, size=15, fill="#3c4d5e", line_h=19)

    def gateway(self, cx, cy, r, label):
        self.add(f'<polygon points="{cx},{cy-r} {cx+r},{cy} {cx},{cy+r} {cx-r},{cy}" fill="#fffaf0" stroke="#b7791f" stroke-width="2.5" filter="url(#shadow)"/>')
        self.add(f'<path d="M{cx-13},{cy-13} L{cx+13},{cy+13} M{cx+13},{cy-13} L{cx-13},{cy+13}" stroke="#9a6718" stroke-width="3"/>')
        self.multiline(cx, cy + r + 22, label, size=15, fill="#634a20", line_h=18)

    def path(self, pts, color="#596b7d", width=2.6, dash=False, marker="arrow", label=None, label_xy=None):
        p = " ".join(f"{x},{y}" for x, y in pts)
        d = ' stroke-dasharray="9 7"' if dash else ""
        self.add(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"{d} marker-end="url(#{marker})"/>')
        if label and label_xy:
            x, y = label_xy
            box_w = max(70, len(label) * 8.9 + 22)
            self.add(f'<rect x="{x-box_w/2}" y="{y-22}" width="{box_w}" height="30" rx="7" fill="#ffffff" stroke="#d5dde5" stroke-width="1.1"/>')
            self.text(x, y, label, size=16, weight=600, fill="#526273", anchor="middle")

    def pill(self, x, y, label, fill="#f4f6f8", stroke="#b5c0cb", color="#415365"):
        w = max(100, len(label) * 8.5 + 26)
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="32" rx="16" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>')
        self.text(x + w / 2, y + 21, label, size=14, weight=700, fill=color, anchor="middle")

    def save(self, name):
        self.add("</svg>")
        svg = "".join(self.parts)
        svg_path = IMG / f"{name}.svg"
        png_path = IMG / f"{name}.png"
        svg_path.write_text(svg, encoding="utf-8")
        cairosvg.svg2png(bytestring=svg.encode(), write_to=str(png_path), output_width=self.w * 1.15)
        return svg_path, png_path


# ---------------------------------------------------------------------------
# BPMN: one end-to-end process, three lanes, short action labels.
# ---------------------------------------------------------------------------
b = SVG(3200, 1680, "BPMN · Предварительный прогноз времени доставки Uber Eats",
        "Один сквозной процесс: запрос ETA → ML-прогноз или fallback → показ клиенту; ниже — асинхронная обратная связь")
b.lane(60, 145, 3070, 240, ["Клиент", "и приложение"], "#fbfcfe")
b.lane(60, 385, 3070, 690, ["Контур ETA", "(online)"], "#ffffff")
b.lane(60, 1075, 3070, 440, ["Обратная связь", "и обучение"], "#fbfdfb")

# Sequence flows are behind the nodes.
b.path([(262, 245), (320, 245)])
b.path([(640, 245), (620, 245), (620, 555), (650, 555)], color="#586779", label="запрос ETA", label_xy=(620, 420))
b.path([(870, 555), (920, 555)])
b.path([(1020, 555), (1050, 555)], color="#2c8a65", label="да", label_xy=(1035, 533), marker="arrowGreen")
b.path([(970, 605), (970, 700), (820, 700), (820, 750)], color="#b7791f", label="нет", label_xy=(930, 680))
b.path([(1080, 800), (1120, 800)])
b.path([(1300, 555), (1360, 555)])
b.path([(1610, 555), (1650, 555)])
b.path([(1700, 555), (1780, 555)], color="#2c8a65", label="да", label_xy=(1740, 533), marker="arrowGreen")
b.path([(1650, 605), (1650, 815), (1780, 815)], color="#b7791f", label="нет / timeout", label_xy=(1695, 700))
b.path([(2040, 555), (2480, 555)], color="#2c8a65", marker="arrowGreen")
b.path([(2070, 815), (2110, 815)], color="#b7791f")
b.path([(2160, 765), (2160, 740), (2230, 740)], color="#2c8a65", label="да", label_xy=(2190, 720), marker="arrowGreen")
b.path([(2160, 865), (2160, 955), (2230, 955)], color="#b7791f", label="нет", label_xy=(2190, 930))
b.path([(2480, 740), (2530, 740), (2530, 605)], color="#2c8a65", marker="arrowGreen")
b.path([(2480, 955), (2530, 955), (2530, 605)], color="#b7791f")
b.path([(2580, 555), (2660, 555)])
b.path([(2940, 555), (3010, 555), (3010, 165), (2490, 165), (2490, 245), (2500, 245)], color="#2364aa", marker="arrowBlue", label="ETA / статус", label_xy=(3010, 410))
b.path([(2720, 245), (2760, 245)])
b.path([(2990, 245), (3040, 245)])

# Main online tasks and events.
b.event(230, 245, 32, "Карточка открыта")
b.task(320, 190, 320, 110, "Сформировать запрос", ["ресторан · корзина", "адрес · время"], "api")
b.task(2500, 190, 220, 110, "Получить ответ", ["ETA или статус"], "api")
b.task(2760, 190, 230, 110, "Показать клиенту", ["время / уточнение"], "api")
b.event(3072, 245, 32, "Результат показан", "end")

b.task(650, 500, 220, 110, "Проверить запрос", ["адрес · ресторан", "корзина"], "api")
b.gateway(970, 555, 50, "Запрос валиден?")
b.task(690, 750, 260, 100, "Запросить уточнение", ["адреса или данных"], "warning")
b.event(1080, 800, 30, "Оценка отложена", "end")
b.task(1050, 500, 250, 110, "Собрать признаки", ["приготовление · маршрут", "трафик · доступность"], "data")
b.task(1360, 500, 250, 110, "ML: рассчитать ETA", ["GBDT inference", "P50 / P80"], "ml")
b.gateway(1650, 555, 50, "Ответ надёжен?")
b.task(1780, 500, 260, 110, "Принять прогноз", ["prediction_id", "model_version"], "api")
b.task(1780, 760, 290, 110, "Запустить fallback", ["предыдущая модель", "затем правила"], "fallback")
b.gateway(2160, 815, 50, "Fallback успешен?")
b.task(2230, 685, 250, 110, "Сформировать ETA", ["расширенный интервал", "по модели / правилам"], "fallback")
b.task(2230, 900, 250, 110, "Вернуть статус", ["время уточним после", "подтверждения ресторана"], "warning")
b.gateway(2530, 555, 50, "Объединить")
b.task(2660, 500, 280, 110, "Передать результат", ["диапазон ETA / статус", "в приложение"], "api")

# Asynchronous feedback lane.
b.path([(262, 1300), (330, 1300)], color="#2c8a65", dash=True, marker="arrowGreen")
b.path([(590, 1300), (640, 1300)], color="#2c8a65", dash=True, marker="arrowGreen")
b.path([(740, 1300), (790, 1300)], color="#2c8a65", dash=True, marker="arrowGreen", label="да", label_xy=(765, 1278))
b.path([(690, 1350), (690, 1450), (790, 1450)], color="#b7791f", dash=True)
b.path([(1020, 1300), (1070, 1300)], color="#2c8a65", dash=True, marker="arrowGreen")
b.path([(1300, 1300), (1350, 1300)], color="#2c8a65", dash=True, marker="arrowGreen")
b.path([(1650, 1300), (1720, 1300)], color="#2c8a65", dash=True, marker="arrowGreen")
b.path([(1040, 1450), (1110, 1450)], color="#b7791f", dash=True)
b.event(230, 1300, 32, "delivery_completed", "message")
b.task(330, 1245, 260, 110, "Связать прогноз и факт", ["prediction_id ↔ order_id", "временные отметки"], "feedback")
b.gateway(690, 1300, 50, "Есть полный label?")
b.task(790, 1245, 230, 110, "Сформировать target", ["фактическая длительность", "доставки"], "feedback")
b.task(1070, 1245, 230, 110, "Опубликовать label", ["признаки + прогноз + факт"], "data")
b.task(1350, 1245, 300, 110, "Оценить качество", ["MAE · bias · coverage", "fallback rate"], "feedback")
b.event(1752, 1300, 32, "Сигнал для обучения", "end")
b.task(790, 1400, 250, 100, "Пропустить метку", ["заказ не завершён"], "warning")
b.event(1142, 1450, 30, "Метка не создана", "end")

b.pill(2050, 1570, "ML inference", "#f1eaff", "#7652a8", "#382456")
b.pill(2220, 1570, "Fallback", "#fff5e8", "#b7791f", "#5b3a10")
b.pill(2350, 1570, "Асинхронная обратная связь", "#eef8f3", "#2c8a65", "#164b38")
b.text(60, 1640, "Порог этой реконструкции: P80 − P50 ≤ 12 мин; при нарушении — предыдущая стабильная модель, затем правила. Пунктир = отдельный поток после доставки.", size=16, fill="#596a7c")
b.save("bpmn-etd")


# ---------------------------------------------------------------------------
# C4 Level 1 — Context: one system, people and external systems only.
# ---------------------------------------------------------------------------
c = SVG(2800, 1500, "C4 · Level 1 — System Context",
        "Одна система в фокусе; справа — внешние источники данных, внутри системы нет детализации сервисов")
# Left: person and app.
c.rect(65, 640, 245, 170, "#fff7e8", "#b7791f", 18, 2.4, True)
c.multiline(187, 705, ["Клиент", "Uber Eats"], size=23, weight=700, fill="#5b3a10", line_h=31)
c.multiline(187, 775, ["выбирает ресторан"], size=16, fill="#6b5330")
c.rect(380, 640, 330, 170, "#f4f6f8", "#718096", 18, 2.4, True)
c.multiline(545, 700, ["Uber Eats", "Consumer App"], size=23, weight=700, fill="#243342", line_h=31)
c.multiline(545, 775, ["карточка ресторана"], size=16, fill="#526273")
# Main system.
c.rect(900, 340, 730, 810, "#e9f2ff", "#2364aa", 26, 3, True)
c.pill(960, 375, "СИСТЕМА В РАССМОТРЕНИИ", "#dceaff", "#2364aa", "#174c84")
c.multiline(1265, 565, ["Uber Eats ETD", "Estimation System"], size=31, weight=700, fill="#123456", line_h=42)
c.multiline(1265, 700, ["Формирует предварительное", "время доставки еды", "и возвращает ETA клиенту"], size=22, fill="#34516b", line_h=34)
c.multiline(1265, 985, ["Результат: диапазон времени", "или статус «уточним позже»"], size=18, fill="#34516b", line_h=28)
# User and app relations.
c.path([(310, 725), (380, 725)], color="#596b7d")
c.path([(710, 690), (900, 690)], color="#2364aa", marker="arrowBlue", label="запрос ETA", label_xy=(805, 665))
c.path([(900, 790), (710, 790)], color="#2364aa", marker="arrowBlue", label="ETA / статус", label_xy=(805, 845))
# External logical systems, each with a single, clear data-provision relationship to the ETD system.
external = [
    (2020, 280, "Restaurant & Menu Service", ["меню и состав корзины", "prep-time и backlog"] , "признаки ресторана"),
    (2020, 500, "Maps & Traffic Service", ["маршрут и дорожная", "обстановка"], "route ETA и traffic"),
    (2020, 720, "Marketplace State Service", ["нагрузка ресторанов", "доступность курьеров"], "supply и workload"),
    (2020, 940, "Order & Delivery Lifecycle", ["статусы заказа", "фактические timestamps"], "события и фактическое время"),
]
for x, y, title, body, relation in external:
    c.rect(x, y, 650, 155, "#f4f6f8", "#718096", 18, 2.2, True)
    c.multiline(x + 325, y + 48, [title], size=22, weight=700, fill="#243342")
    c.multiline(x + 325, y + 87, body, size=17, fill="#526273", line_h=23)
    cy = y + 77
    c.path([(x, cy), (1630, cy)], color="#596b7d", marker="arrow", width=2.5)
    c.rect(1690, cy - 19, 300, 36, "#ffffff", "#d5dde5", 7, 1.0, False)
    c.text(1840, cy + 6, relation, size=16, weight=600, fill="#526273", anchor="middle")
c.text(65, 1370, "Запрос и ETA-ответ показаны отдельно; остальные связи передают данные в систему. Внешние сервисы — логические обозначения реконструкции.", size=16, fill="#596a7c")
c.pill(65, 1410, "Клиент", "#fff7e8", "#b7791f", "#5b3a10")
c.pill(190, 1410, "Внешние системы", "#f4f6f8", "#718096", "#243342")
c.pill(390, 1410, "Система в фокусе", "#e9f2ff", "#2364aa", "#123456")
c.save("c4-context")


# ---------------------------------------------------------------------------
# C4 Level 2 — Containers: separate online inference and feedback/training.
# ---------------------------------------------------------------------------
co = SVG(3200, 1980, "C4 · Level 2 — Containers",
         "Контейнеры и технологии для online-ответа, резервного пути, потоковых признаков и отложенного обучения")
# External actors on the left.
co.rect(55, 330, 345, 160, "#f4f6f8", "#718096", 18, 2.2, True)
co.multiline(227, 385, ["Uber Eats", "Consumer App"], size=22, weight=700, fill="#243342", line_h=30)
co.multiline(227, 455, ["запрос ETA / показ результата"], size=15, fill="#526273")
co.rect(55, 730, 345, 190, "#f4f6f8", "#718096", 18, 2.2, True)
co.multiline(227, 790, ["Внешние источники", "признаков"], size=21, weight=700, fill="#243342", line_h=29)
co.multiline(227, 870, ["Restaurant · Maps · Marketplace"], size=15, fill="#526273")
co.rect(55, 1390, 345, 160, "#f4f6f8", "#718096", 18, 2.2, True)
co.multiline(227, 1445, ["Order & Delivery", "Lifecycle"], size=21, weight=700, fill="#243342", line_h=29)
co.multiline(227, 1510, ["фактические события доставки"], size=15, fill="#526273")
# System boundary and zones.
co.rect(465, 165, 2670, 1700, "#fbfcfe", "#2364aa", 25, 3, False)
co.pill(520, 190, "UBER EATS ETD ESTIMATION SYSTEM", "#dceaff", "#2364aa", "#174c84")
co.rect(520, 270, 2540, 560, "#f8fbff", "#b8cce4", 20, 1.5, False)
co.text(555, 315, "ONLINE · ответ пользователю", size=20, weight=700, fill="#275d91")
co.rect(520, 900, 2540, 850, "#f8fcfa", "#b8daca", 20, 1.5, False)
co.text(555, 945, "EVENTS, FEATURES И TRAINING · отложенный контур", size=20, weight=700, fill="#247452")
# Online containers.
co.task(590, 390, 350, 190, "ETA Request API &\nOrchestrator", ["Go / Java · REST/gRPC", "валидация · timeout", "выбор основного / fallback"], "api")
co.task(1060, 390, 360, 190, "Feature Aggregator", ["Go / Java · gRPC", "сбор online и historical", "формирование feature vector"], "api")
co.task(1550, 390, 370, 190, "ETA Model Serving", ["Michelangelo serving", "GBDT / XGBoost runtime", "активная версия → ETA"], "ml")
co.task(2180, 390, 430, 190, "Model Registry & Deployment", ["Michelangelo (платформа)", "версии и offline validation", "active / last-known-good"], "ml")
co.task(590, 665, 350, 130, "Fallback ETA Engine", ["предыдущая модель", "затем расчёт по правилам"], "fallback")
co.task(1060, 665, 360, 130, "Online Feature Store", ["Cassandra / Redis", "агрегаты ресторана и рынка"], "data")
# Async containers.
co.task(1550, 1040, 370, 155, "Event Bus", ["Kafka", "логи прогнозов и события"], "data")
co.task(2180, 1040, 430, 155, "Feature Stream Processor", ["Samza / Spark Streaming", "обновляет near-real-time", "агрегаты"], "data")
co.task(1060, 1460, 360, 155, "Historical Data Lake", ["HDFS / object storage", "снимки признаков, labels", "обучающие выборки"], "data")
co.task(1550, 1460, 370, 155, "Feedback & Training\nPipeline", ["Spark / batch jobs", "prediction ↔ actual", "метрики и candidate dataset"], "feedback")
# Online flow and feature dependencies. Each relation has its own routing corridor.
co.path([(400, 410), (590, 410)], color="#2364aa", marker="arrowBlue", label="запрос ETA", label_xy=(495, 385))
co.path([(590, 525), (495, 525), (495, 555), (400, 555)], color="#2364aa", marker="arrowBlue", label="ETA / статус", label_xy=(495, 585))
# External feature sources enter from above, not through the online row.
co.path([(400, 825), (470, 825), (470, 350), (1240, 350), (1240, 390)], color="#596b7d", label="оперативные данные", label_xy=(850, 340))
co.path([(940, 480), (1060, 480)], color="#2364aa", marker="arrowBlue", label="запрос фичей", label_xy=(1000, 455))
co.path([(1420, 480), (1550, 480)], color="#7652a8", marker="arrowPurple", label="feature vector", label_xy=(1485, 455))
co.path([(2180, 480), (1920, 480)], color="#7652a8", marker="arrowPurple", label="модель + версия", label_xy=(2050, 455))
# Model response returns to the orchestrator along a separate lower corridor.
co.path([(1550, 550), (1500, 550), (1500, 625), (700, 625), (700, 580)], color="#2364aa", marker="arrowBlue", label="P50 / P80 / version", label_xy=(1120, 650))
# Fallback is called by the orchestrator; the synchronous response is returned by that call.
co.path([(900, 580), (900, 665)], color="#b7791f", label="fallback call", label_xy=(990, 635))
co.path([(1240, 665), (1240, 625), (1240, 580)], color="#2c8a65", marker="arrowGreen", label="чтение агрегатов", label_xy=(1350, 635))
# Lifecycle events and prediction logs enter the Event Bus from different sides.
co.path([(400, 1470), (470, 1470), (470, 1120), (1550, 1120)], color="#2c8a65", marker="arrowGreen", label="delivery events / actual", label_xy=(1050, 1095))
co.path([(940, 550), (1000, 550), (1000, 1280), (1635, 1280), (1635, 1195)], color="#2c8a65", marker="arrowGreen", label="prediction log", label_xy=(1320, 1255))
# Bus fan-out: stream aggregation and delayed model-quality feedback.
co.path([(1920, 1115), (2180, 1115)], color="#2c8a65", marker="arrowGreen", label="события для агрегатов", label_xy=(2050, 1090))
co.path([(2395, 1040), (2395, 850), (1240, 850), (1240, 795)], color="#2c8a65", marker="arrowGreen", label="обновление Feature Store", label_xy=(1800, 830))
co.path([(1835, 1195), (1835, 1460)], color="#2c8a65", marker="arrowGreen", label="прогноз + факт", label_xy=(1960, 1340))
co.path([(1420, 1535), (1550, 1535)], color="#2c8a65", marker="arrowGreen", label="dataset", label_xy=(1485, 1508))
co.path([(1920, 1535), (2750, 1535), (2750, 620), (2395, 620), (2395, 580)], color="#7652a8", marker="arrowPurple", label="одобренная новая версия", label_xy=(2920, 1110))
co.text(520, 1815, "Online inference не ждёт batch training. Фактическое время доставки становится меткой только после завершённого заказа.", size=16, fill="#596a7c")
co.pill(520, 1880, "API / orchestration", "#e9f2ff", "#2364aa", "#123456")
co.pill(760, 1880, "ML / model serving", "#f1eaff", "#7652a8", "#382456")
co.pill(1000, 1880, "Data / feedback", "#e9f7f1", "#2c8a65", "#164b38")
co.pill(1210, 1880, "Fallback", "#fff5e8", "#b7791f", "#5b3a10")
co.pill(1345, 1880, "Внешние системы", "#f4f6f8", "#718096", "#243342")
co.save("c4-containers")


# ---------------------------------------------------------------------------
# C4 Level 3 — Components inside ETA Model Serving only.
# ---------------------------------------------------------------------------
cc = SVG(2800, 1650, "C4 · Level 3 — Components внутри ETA Model Serving",
         "Детализация только одного контейнера: вход → признаки → версия модели → inference → ответ и логирование")
# External dependencies.
cc.rect(60, 500, 330, 170, "#f4f6f8", "#718096", 18, 2.2, True)
cc.multiline(225, 560, ["Feature Aggregator"], size=21, weight=700, fill="#243342")
cc.multiline(225, 610, ["feature vector + schema"], size=16, fill="#526273")
cc.rect(60, 1030, 330, 170, "#f4f6f8", "#718096", 18, 2.2, True)
cc.multiline(225, 1085, ["Model Registry &", "Deployment"], size=21, weight=700, fill="#243342", line_h=29)
cc.multiline(225, 1150, ["manifest + model artifact"], size=16, fill="#526273")
cc.rect(2410, 500, 330, 170, "#e9f2ff", "#2364aa", 18, 2.2, True)
cc.multiline(2575, 550, ["ETA Request API &", "Orchestrator"], size=20, weight=700, fill="#123456", line_h=27)
cc.multiline(2575, 610, ["ответ бизнес-процессу"], size=16, fill="#34516b")
cc.rect(2410, 1030, 330, 170, "#e9f7f1", "#2c8a65", 18, 2.2, True)
cc.multiline(2575, 1085, ["Event Bus / Log"], size=21, weight=700, fill="#164b38")
cc.multiline(2575, 1135, ["prediction_id + metadata"], size=16, fill="#326650")
# Container boundary.
cc.rect(470, 260, 1880, 1120, "#fbf9ff", "#7652a8", 26, 3, False)
cc.pill(525, 285, "CONTAINER: ETA MODEL SERVING", "#eee5ff", "#7652a8", "#382456")
# Main inference chain.
cc.task(540, 500, 300, 180, "Inference API", ["проверка schema", "request_id и версии фичей"], "ml")
cc.task(895, 500, 300, 180, "Feature Adapter", ["порядок и типы полей", "defaults / missing values"], "ml")
cc.task(1250, 500, 300, 180, "GBDT Runtime", ["загрузка выбранной версии", "расчёт ETA score"], "ml")
cc.task(1605, 500, 300, 180, "Prediction Calibrator", ["формирование P50 / P80", "проверка ширины интервала"], "ml")
cc.task(1960, 500, 300, 180, "Response Composer", ["диапазон ETA", "версия и diagnostics"], "ml")
# Supporting components.
cc.task(1250, 930, 300, 180, "Model Version Resolver", ["active version", "last-known-good pointer"], "ml")
cc.task(1960, 930, 300, 180, "Inference Logger", ["prediction_id", "latency / model tag"], "ml")
# Main internal flow.
cc.path([(840, 590), (895, 590)], color="#7652a8", marker="arrowPurple")
cc.path([(1195, 590), (1250, 590)], color="#7652a8", marker="arrowPurple")
cc.path([(1550, 590), (1605, 590)], color="#7652a8", marker="arrowPurple")
cc.path([(1905, 590), (1960, 590)], color="#7652a8", marker="arrowPurple")
cc.path([(1400, 930), (1400, 680)], color="#7652a8", marker="arrowPurple", label="загруженная версия", label_xy=(1530, 810))
cc.path([(2110, 680), (2110, 930)], color="#7652a8", marker="arrowPurple", label="ответ для логирования", label_xy=(2260, 810))
# External relations.
cc.path([(390, 585), (540, 585)], color="#596b7d", marker="arrow")
cc.path([(390, 1115), (470, 1115), (470, 1160), (1250, 1160), (1250, 1110)], color="#596b7d", marker="arrow", label="manifest + artifact", label_xy=(870, 1137))
cc.path([(2260, 590), (2410, 590)], color="#2364aa", marker="arrowBlue", label="ETA + version", label_xy=(2335, 565))
cc.path([(2260, 1020), (2410, 1020)], color="#2c8a65", marker="arrowGreen", label="prediction log", label_xy=(2335, 995))
cc.text(60, 1470, "Порядок расчёта: валидация → адаптация признаков → выбор версии → GBDT inference → калибровка → ответ и лог.", size=16, fill="#596a7c")
cc.pill(60, 1530, "ML-компоненты", "#f1eaff", "#7652a8", "#382456")
cc.pill(250, 1530, "Внешняя зависимость", "#f4f6f8", "#718096", "#243342")
cc.pill(485, 1530, "Ответ бизнес-процессу", "#e9f2ff", "#2364aa", "#123456")
cc.pill(755, 1530, "Лог / события", "#e9f7f1", "#2c8a65", "#164b38")
cc.save("c4-components")


# ---------------------------------------------------------------------------
# BPMN 2.0 XML source with DI coordinates matching the BPMN preview.
# ---------------------------------------------------------------------------
NS = "http://www.omg.org/spec/BPMN/20100524/MODEL"
DC = "http://www.omg.org/spec/DD/20100524/DC"
DI = "http://www.omg.org/spec/DD/20100524/DI"
BPMNDI = "http://www.omg.org/spec/BPMN/20100524/DI"
nsmap = {"bpmn": NS, "bpmndi": BPMNDI, "dc": DC, "di": DI}
q = lambda ns, tag: f"{{{ns}}}{tag}"
root = etree.Element(q(NS, "definitions"), nsmap=nsmap, id="Definitions_uber_etd", targetNamespace="https://example.org/uber-eats-etd")
msg = etree.SubElement(root, q(NS, "message"), id="Message_DeliveryCompleted", name="Delivery completed event")
proc = etree.SubElement(root, q(NS, "process"), id="Process_UberEatsETD", name="Uber Eats — предварительный прогноз ETA", isExecutable="false")
lset = etree.SubElement(proc, q(NS, "laneSet"), id="LaneSet_ETD")
lanes = {
    "Lane_Customer": ("Клиент и приложение", ["Start_Browse", "Task_RequestETA", "Task_ReceiveETA", "Task_DisplayETA", "End_ResultShown"]),
    "Lane_Online": ("Контур ETA (online)", ["Task_ValidateRequest", "Gateway_RequestValid", "Task_Clarify", "End_RequestDeferred", "Task_BuildFeatures", "Task_MLInference", "Gateway_ModelQuality", "Task_AcceptPrediction", "Task_Fallback", "Gateway_FallbackOK", "Task_FallbackWindow", "Task_NoEstimate", "Gateway_Merge", "Task_ReturnResult"]),
    "Lane_Feedback": ("Обратная связь и обучение", ["Start_DeliveryCompleted", "Task_LinkPredictionActual", "Gateway_LabelAvailable", "Task_CreateLabel", "Task_PublishLabel", "Task_UpdateQuality", "End_QualitySignal", "Task_SkipLabel", "End_LabelSkipped"]),
}
for lid, (name, refs) in lanes.items():
    lane = etree.SubElement(lset, q(NS, "lane"), id=lid, name=name)
    for ref in refs:
        etree.SubElement(lane, q(NS, "flowNodeRef")).text = ref

node_geom = {}
def add_event(tag, id, name, x, y, w=64, h=64, message=False):
    n = etree.SubElement(proc, q(NS, tag), id=id, name=name)
    node_geom[id] = (x, y, w, h)
    if message:
        etree.SubElement(n, q(NS, "messageEventDefinition"), id="MessageDef_DeliveryCompleted", messageRef="Message_DeliveryCompleted")
    return n

def add_task(id, name, x, y, w, h, typ="serviceTask"):
    n = etree.SubElement(proc, q(NS, typ), id=id, name=name)
    node_geom[id] = (x, y, w, h)
    return n

def add_gateway(id, name, x, y, w=100, h=100):
    n = etree.SubElement(proc, q(NS, "exclusiveGateway"), id=id, name=name, gatewayDirection="Diverging")
    node_geom[id] = (x, y, w, h)
    return n

add_event("startEvent", "Start_Browse", "Клиент открыл карточку ресторана", 198, 213)
add_task("Task_RequestETA", "Сформировать запрос ETA: ресторан, корзина, адрес, время", 320, 190, 320, 110, "userTask")
add_task("Task_ReceiveETA", "Получить ETA или статус", 2500, 190, 220, 110, "userTask")
add_task("Task_DisplayETA", "Показать клиенту время или статус", 2760, 190, 230, 110, "userTask")
add_event("endEvent", "End_ResultShown", "Результат показан клиенту", 3040, 213)
add_task("Task_ValidateRequest", "Проверить запрос: адрес, ресторан, корзина", 650, 500, 220, 110)
add_gateway("Gateway_RequestValid", "Запрос валиден?", 920, 505)
add_task("Task_Clarify", "Запросить уточнение адреса или данных", 690, 750, 260, 100, "sendTask")
add_event("endEvent", "End_RequestDeferred", "Оценка отложена", 1050, 768)
add_task("Task_BuildFeatures", "Собрать признаки: приготовление, маршрут, трафик, доступность", 1050, 500, 250, 110)
add_task("Task_MLInference", "ML: рассчитать ETA: GBDT inference, P50/P80", 1360, 500, 250, 110)
add_gateway("Gateway_ModelQuality", "Ответ надёжен?", 1650, 505)
add_task("Task_AcceptPrediction", "Принять прогноз: prediction_id, model_version", 1780, 500, 260, 110)
add_task("Task_Fallback", "Запустить fallback: предыдущая модель, затем правила", 1780, 760, 290, 110)
add_gateway("Gateway_FallbackOK", "Fallback успешен?", 2110, 765)
add_task("Task_FallbackWindow", "Сформировать ETA с расширенным интервалом", 2230, 685, 250, 110)
add_task("Task_NoEstimate", "Вернуть статус: время уточним после подтверждения", 2230, 900, 250, 110)
merge = etree.SubElement(proc, q(NS, "exclusiveGateway"), id="Gateway_Merge", name="Объединить результат", gatewayDirection="Converging")
node_geom["Gateway_Merge"] = (2480, 505, 100, 100)
add_task("Task_ReturnResult", "Передать диапазон ETA или статус в приложение", 2660, 500, 280, 110, "sendTask")
add_event("startEvent", "Start_DeliveryCompleted", "Получено событие delivery_completed", 198, 1268, message=True)
add_task("Task_LinkPredictionActual", "Связать prediction_id с order_id и timestamps", 330, 1245, 260, 110)
add_gateway("Gateway_LabelAvailable", "Есть полный label?", 640, 1250)
add_task("Task_CreateLabel", "Сформировать target: фактическая длительность доставки", 790, 1245, 230, 110)
add_task("Task_PublishLabel", "Опубликовать label и признаки", 1070, 1245, 230, 110)
add_task("Task_UpdateQuality", "Оценить качество: MAE, bias, coverage, fallback rate", 1350, 1245, 300, 110)
add_event("endEvent", "End_QualitySignal", "Сигнал для следующего обучения", 1720, 1268)
add_task("Task_SkipLabel", "Пропустить метку незавершённого заказа", 790, 1400, 250, 100)
add_event("endEvent", "End_LabelSkipped", "Метка не создана", 1110, 1418)

flows = [
    ("Flow_01", "Start_Browse", "Task_RequestETA", ""),
    ("Flow_02", "Task_RequestETA", "Task_ValidateRequest", "запрос ETA"),
    ("Flow_03", "Task_ValidateRequest", "Gateway_RequestValid", ""),
    ("Flow_04", "Gateway_RequestValid", "Task_BuildFeatures", "да"),
    ("Flow_05", "Gateway_RequestValid", "Task_Clarify", "нет"),
    ("Flow_06", "Task_Clarify", "End_RequestDeferred", ""),
    ("Flow_07", "Task_BuildFeatures", "Task_MLInference", ""),
    ("Flow_08", "Task_MLInference", "Gateway_ModelQuality", ""),
    ("Flow_09", "Gateway_ModelQuality", "Task_AcceptPrediction", "да: P80 − P50 ≤ 12 мин"),
    ("Flow_10", "Gateway_ModelQuality", "Task_Fallback", "нет / timeout"),
    ("Flow_11", "Task_AcceptPrediction", "Gateway_Merge", ""),
    ("Flow_12", "Task_Fallback", "Gateway_FallbackOK", ""),
    ("Flow_13", "Gateway_FallbackOK", "Task_FallbackWindow", "да"),
    ("Flow_14", "Gateway_FallbackOK", "Task_NoEstimate", "нет"),
    ("Flow_15", "Task_FallbackWindow", "Gateway_Merge", ""),
    ("Flow_16", "Task_NoEstimate", "Gateway_Merge", ""),
    ("Flow_17", "Gateway_Merge", "Task_ReturnResult", ""),
    ("Flow_18", "Task_ReturnResult", "Task_ReceiveETA", ""),
    ("Flow_19", "Task_ReceiveETA", "Task_DisplayETA", ""),
    ("Flow_20", "Task_DisplayETA", "End_ResultShown", ""),
    ("Flow_21", "Start_DeliveryCompleted", "Task_LinkPredictionActual", ""),
    ("Flow_22", "Task_LinkPredictionActual", "Gateway_LabelAvailable", ""),
    ("Flow_23", "Gateway_LabelAvailable", "Task_CreateLabel", "да"),
    ("Flow_24", "Gateway_LabelAvailable", "Task_SkipLabel", "нет"),
    ("Flow_25", "Task_CreateLabel", "Task_PublishLabel", ""),
    ("Flow_26", "Task_PublishLabel", "Task_UpdateQuality", ""),
    ("Flow_27", "Task_UpdateQuality", "End_QualitySignal", ""),
    ("Flow_28", "Task_SkipLabel", "End_LabelSkipped", ""),
]
for fid, src, tgt, name in flows:
    etree.SubElement(proc, q(NS, "sequenceFlow"), id=fid, sourceRef=src, targetRef=tgt, **({"name": name} if name else {}))
proc.find(f".//{q(NS, 'exclusiveGateway')}[@id='Gateway_RequestValid']").set("default", "Flow_05")
proc.find(f".//{q(NS, 'exclusiveGateway')}[@id='Gateway_ModelQuality']").set("default", "Flow_10")
proc.find(f".//{q(NS, 'exclusiveGateway')}[@id='Gateway_FallbackOK']").set("default", "Flow_14")
proc.find(f".//{q(NS, 'exclusiveGateway')}[@id='Gateway_LabelAvailable']").set("default", "Flow_24")
collab = etree.SubElement(root, q(NS, "collaboration"), id="Collaboration_ETD")
etree.SubElement(collab, q(NS, "participant"), id="Participant_UberEats", name="Uber Eats · предварительный прогноз ETA", processRef="Process_UberEatsETD")

D = etree.SubElement(root, q(BPMNDI, "BPMNDiagram"), id="Diagram_ETD")
plane = etree.SubElement(D, q(BPMNDI, "BPMNPlane"), id="Plane_ETD", bpmnElement="Collaboration_ETD")
def shape(bpmn_id, x, y, w, h):
    attrs = {"id": f"Shape_{bpmn_id}", "bpmnElement": bpmn_id}
    if bpmn_id.startswith("Participant_") or bpmn_id.startswith("Lane_"):
        attrs["isHorizontal"] = "true"
    sh = etree.SubElement(plane, q(BPMNDI, "BPMNShape"), **attrs)
    etree.SubElement(sh, q(DC, "Bounds"), x=str(x), y=str(y), width=str(w), height=str(h))

shape("Participant_UberEats", 60, 145, 3070, 1370)
shape("Lane_Customer", 60, 145, 3070, 240)
shape("Lane_Online", 60, 385, 3070, 690)
shape("Lane_Feedback", 60, 1075, 3070, 440)
for nid, geom in node_geom.items():
    shape(nid, *geom)

edge_paths = {
    "Flow_01": [(262, 245), (320, 245)],
    "Flow_02": [(640, 245), (620, 245), (620, 555), (650, 555)],
    "Flow_03": [(870, 555), (920, 555)],
    "Flow_04": [(1020, 555), (1050, 555)],
    "Flow_05": [(970, 605), (970, 700), (820, 700), (820, 750)],
    "Flow_06": [(950, 800), (1050, 800)],
    "Flow_07": [(1300, 555), (1360, 555)],
    "Flow_08": [(1610, 555), (1650, 555)],
    "Flow_09": [(1700, 555), (1780, 555)],
    "Flow_10": [(1650, 605), (1650, 815), (1780, 815)],
    "Flow_11": [(2040, 555), (2480, 555)],
    "Flow_12": [(2070, 815), (2110, 815)],
    "Flow_13": [(2160, 765), (2160, 740), (2230, 740)],
    "Flow_14": [(2160, 865), (2160, 955), (2230, 955)],
    "Flow_15": [(2480, 740), (2530, 740), (2530, 605)],
    "Flow_16": [(2480, 955), (2530, 955), (2530, 605)],
    "Flow_17": [(2580, 555), (2660, 555)],
    "Flow_18": [(2940, 555), (2980, 555), (2980, 245), (2720, 245)],
    "Flow_19": [(2720, 245), (2760, 245)],
    "Flow_20": [(2990, 245), (3040, 245)],
    "Flow_21": [(262, 1300), (330, 1300)],
    "Flow_22": [(590, 1300), (640, 1300)],
    "Flow_23": [(740, 1300), (790, 1300)],
    "Flow_24": [(690, 1350), (690, 1450), (790, 1450)],
    "Flow_25": [(1020, 1300), (1070, 1300)],
    "Flow_26": [(1300, 1300), (1350, 1300)],
    "Flow_27": [(1650, 1300), (1720, 1300)],
    "Flow_28": [(1040, 1450), (1110, 1450)],
}
for fid, pts in edge_paths.items():
    ed = etree.SubElement(plane, q(BPMNDI, "BPMNEdge"), id=f"Edge_{fid}", bpmnElement=fid)
    for x, y in pts:
        etree.SubElement(ed, q(DI, "waypoint"), x=str(x), y=str(y))
(SRC / "bpmn-etd.bpmn").write_bytes(etree.tostring(root, xml_declaration=True, encoding="UTF-8", pretty_print=True))

print("Rendered 4 diagrams (SVG + PNG) and updated BPMN 2.0 source.")
