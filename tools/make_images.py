#!/usr/bin/env python3
"""Генератор иллюстраций товаров: python tools/make_images.py
Каждая картинка — векторный SVG (лёгкая, чёткая на любом экране), собранный из фигур."""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "app" / "static" / "img" / "products"


def svg(bg1, bg2, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" role="img">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/></linearGradient></defs>
<rect width="400" height="400" fill="url(#bg)"/>
<circle cx="330" cy="70" r="90" fill="#fff" opacity=".12"/><circle cx="60" cy="350" r="110" fill="#fff" opacity=".10"/>
<ellipse cx="200" cy="334" rx="115" ry="13" fill="#000" opacity=".18"/>
{body}
</svg>
"""


def headphones():
    return """<path d="M105 250 C105 90 295 90 295 250" stroke="#1e272e" stroke-width="20" fill="none" stroke-linecap="round"/>
<rect x="82" y="232" width="54" height="98" rx="26" fill="#ff7675"/><rect x="264" y="232" width="54" height="98" rx="26" fill="#ff7675"/>
<rect x="96" y="250" width="26" height="62" rx="13" fill="#2d3436"/><rect x="278" y="250" width="26" height="62" rx="13" fill="#2d3436"/>"""


def smartwatch():
    return """<rect x="165" y="60" width="70" height="115" rx="14" fill="#2d3436"/><rect x="165" y="225" width="70" height="105" rx="14" fill="#2d3436"/>
<circle cx="200" cy="300" r="4" fill="#636e72"/><circle cx="200" cy="316" r="4" fill="#636e72"/>
<rect x="135" y="140" width="130" height="130" rx="34" fill="#1e272e"/><rect x="148" y="153" width="104" height="104" rx="26" fill="#0b1a2b"/>
<text x="200" y="215" font-family="sans-serif" font-size="30" font-weight="bold" fill="#55efc4" text-anchor="middle">10:09</text>
<rect x="265" y="185" width="10" height="28" rx="4" fill="#636e72"/>"""


def speaker():
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="#0f1830" opacity=".75"/>'
                   for x in range(150, 251, 25) for y in range(210, 301, 25))
    return f"""<path d="M150 172 C150 118 250 118 250 172" stroke="#1b2338" stroke-width="10" fill="none" stroke-linecap="round"/>
<rect x="95" y="170" width="210" height="160" rx="70" fill="#2d3a5a"/>{dots}
<circle cx="200" cy="188" r="6" fill="#74b9ff"/>"""


def powerbank():
    leds = "".join(f'<rect x="{160 + i * 22}" y="140" width="16" height="10" rx="3" fill="{"#2ed573" if i < 3 else "#ced6e0"}"/>' for i in range(4))
    return f"""<rect x="140" y="80" width="120" height="250" rx="22" fill="#f1f2f6" stroke="#ced6e0" stroke-width="3"/>
<rect x="160" y="92" width="26" height="8" rx="3" fill="#2f3542"/><rect x="200" y="92" width="26" height="8" rx="3" fill="#2f3542"/>{leds}
<text x="200" y="230" font-family="sans-serif" font-size="30" font-weight="bold" fill="#2f3542" text-anchor="middle">20000</text>
<text x="200" y="256" font-family="sans-serif" font-size="16" fill="#57606f" text-anchor="middle">mAh</text>
<rect x="140" y="296" width="120" height="14" fill="#ff6b6b"/>"""


def hoodie():
    return """<polygon points="130,160 70,300 105,318 140,230" fill="#5b4cd6"/><polygon points="270,160 330,300 295,318 260,230" fill="#5b4cd6"/>
<rect x="125" y="150" width="150" height="180" rx="22" fill="#6c5ce7"/>
<path d="M150 152 C150 78 250 78 250 152 C232 124 168 124 150 152 Z" fill="#4a3cc2"/>
<path d="M185 150 V205 M215 150 V205" stroke="#dfe6e9" stroke-width="4" stroke-linecap="round"/>
<rect x="155" y="262" width="90" height="46" rx="10" fill="#5b4cd6"/>"""


def sneakers():
    return """<path d="M80 296 V215 C120 215 140 180 180 180 L220 215 C250 235 300 245 335 270 C340 285 340 296 340 296 Z" fill="#e17055"/>
<polygon points="160,185 190,162 215,196" fill="#d35a40"/>
<path d="M165 205 l30 12 M185 192 l28 16 M205 215 l24 12" stroke="#fff" stroke-width="5" stroke-linecap="round"/>
<path d="M110 272 C170 272 210 250 240 292" stroke="#fff" stroke-width="8" fill="none" stroke-linecap="round"/>
<rect x="70" y="294" width="270" height="36" rx="18" fill="#fff"/>"""


def backpack():
    return """<path d="M170 102 C170 58 230 58 230 102" stroke="#019875" stroke-width="12" fill="none" stroke-linecap="round"/>
<rect x="96" y="240" width="26" height="72" rx="11" fill="#019875"/><rect x="278" y="240" width="26" height="72" rx="11" fill="#019875"/>
<rect x="110" y="95" width="180" height="235" rx="60" fill="#00b894"/>
<path d="M122 150 C160 192 240 192 278 150" stroke="#019875" stroke-width="6" fill="none"/>
<rect x="135" y="215" width="130" height="95" rx="24" fill="#019875"/>
<path d="M152 240 H248" stroke="#dff9f0" stroke-width="4" stroke-dasharray="8 6"/><circle cx="200" cy="262" r="6" fill="#dff9f0"/>"""


def python_book():
    return """<rect x="120" y="75" width="160" height="255" rx="10" fill="#0984e3"/><rect x="120" y="75" width="18" height="255" rx="6" fill="#0652a0"/>
<rect x="278" y="84" width="8" height="238" fill="#f1f2f6"/>
<text x="209" y="150" font-family="sans-serif" font-size="34" font-weight="bold" fill="#fff" text-anchor="middle">Python</text>
<text x="209" y="176" font-family="sans-serif" font-size="14" fill="#dfe6e9" text-anchor="middle">для начинающих</text>
<rect x="168" y="215" width="44" height="44" rx="14" fill="#fdcb6e"/><rect x="198" y="245" width="44" height="44" rx="14" fill="#74b9ff" opacity=".92"/>
<circle cx="182" cy="229" r="4" fill="#fff"/><circle cx="228" cy="275" r="4" fill="#fff"/>"""


def clean_code():
    return """<rect x="120" y="75" width="160" height="255" rx="10" fill="#2d3436"/><rect x="120" y="75" width="18" height="255" rx="6" fill="#00b894"/>
<rect x="278" y="84" width="8" height="238" fill="#f1f2f6"/>
<text x="209" y="140" font-family="sans-serif" font-size="36" font-weight="bold" fill="#fff" text-anchor="middle">Clean</text>
<text x="209" y="180" font-family="sans-serif" font-size="36" font-weight="bold" fill="#00b894" text-anchor="middle">Code</text>
<text x="209" y="280" font-family="monospace" font-size="74" font-weight="bold" fill="#00b894" text-anchor="middle" opacity=".9">{ }</text>"""


def notebook():
    rings = "".join(f'<circle cx="125" cy="{105 + i * 27}" r="7" fill="#636e72"/>' for i in range(9))
    return f"""<rect x="125" y="80" width="150" height="250" rx="12" fill="#fdcb6e"/><rect x="125" y="80" width="28" height="250" rx="10" fill="#e1a43f"/>{rings}
<rect x="170" y="130" width="92" height="64" rx="8" fill="#fff" opacity=".92"/>
<rect x="180" y="146" width="70" height="5" fill="#b2bec3"/><rect x="180" y="162" width="70" height="5" fill="#b2bec3"/><rect x="180" y="176" width="46" height="5" fill="#b2bec3"/>"""


def kettle():
    return """<rect x="125" y="298" width="130" height="32" rx="10" fill="#2d3436"/>
<path d="M250 170 C312 170 312 282 250 282" stroke="#2d3436" stroke-width="14" fill="none" stroke-linecap="round"/>
<polygon points="130,172 92,138 92,156 130,205" fill="#b2bec3"/>
<rect x="130" y="150" width="120" height="152" rx="28" fill="#b2bec3"/><rect x="146" y="170" width="14" height="112" rx="7" fill="#fff" opacity=".45"/>
<rect x="150" y="124" width="80" height="32" rx="14" fill="#636e72"/><circle cx="190" cy="118" r="8" fill="#2d3436"/>
<circle cx="190" cy="314" r="5" fill="#ff7675"/>"""


def mugs():
    return """<path d="M180 215 C225 215 225 285 180 285" stroke="#fab1a0" stroke-width="14" fill="none"/>
<rect x="85" y="190" width="96" height="140" rx="16" fill="#fab1a0"/><rect x="85" y="238" width="96" height="14" fill="#e17055"/>
<path d="M320 240 C358 240 358 295 320 295" stroke="#74b9ff" stroke-width="13" fill="none"/>
<rect x="240" y="215" width="80" height="115" rx="16" fill="#74b9ff"/><rect x="240" y="266" width="80" height="12" fill="#0984e3"/>
<path d="M118 170 C103 150 133 140 118 120 M148 170 C133 150 163 140 148 120" stroke="#fff" stroke-width="5" fill="none" opacity=".6" stroke-linecap="round"/>"""


def lamp():
    return """<polygon points="245,185 305,165 345,330 200,330" fill="#ffeaa7" opacity=".28"/>
<rect x="90" y="312" width="120" height="18" rx="9" fill="#b2bec3"/>
<polyline points="150,312 150,210 235,140" stroke="#b2bec3" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<circle cx="150" cy="210" r="9" fill="#dfe6e9"/><circle cx="235" cy="140" r="9" fill="#dfe6e9"/>
<polygon points="205,115 265,98 305,165 245,187" fill="#fdcb6e"/>"""


ITEMS = {
    "headphones": ("#74b9ff", "#a29bfe", headphones), "smartwatch": ("#ffeaa7", "#fab1a0", smartwatch),
    "speaker": ("#81ecec", "#74b9ff", speaker), "powerbank": ("#fab1a0", "#ff7675", powerbank),
    "hoodie": ("#dfe6e9", "#b2bec3", hoodie), "sneakers": ("#81ecec", "#00cec9", sneakers),
    "backpack": ("#ffeaa7", "#fdcb6e", backpack), "python-book": ("#ffeaa7", "#fab1a0", python_book),
    "clean-code": ("#a29bfe", "#6c5ce7", clean_code), "notebook": ("#74b9ff", "#0984e3", notebook),
    "kettle": ("#fab1a0", "#e17055", kettle), "mugs": ("#a29bfe", "#74b9ff", mugs),
    "lamp": ("#2d3436", "#636e72", lamp),
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for slug, (c1, c2, draw) in ITEMS.items():
        (OUT / f"{slug}.svg").write_text(svg(c1, c2, draw()), encoding="utf-8")
    print(f"Готово: {len(ITEMS)} картинок в {OUT}")
