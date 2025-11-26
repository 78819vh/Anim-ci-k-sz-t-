"""
Demo Generator modul
Minta SVG és szín fájlok létrehozása teszteléshez.
"""

from pathlib import Path
import csv


def create_demo_svg(output_path: str) -> str:
    """
    Létrehoz egy egyszerű virágos demo SVG-t számfestő stílusban.
    """
    svg_content = '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400">
  <!-- Háttér -->
  <rect id="bg" x="0" y="0" width="400" height="400" fill="#FFFFFF" stroke="none"/>

  <!-- Ég - 1-es szín (világoskék) -->
  <path id="region_1" d="M0,0 L400,0 L400,200 Q300,180 200,200 Q100,220 0,200 Z"
        fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Nap - 2-es szín (sárga) -->
  <circle id="region_2" cx="320" cy="70" r="40"
          fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Napsugarak - 2-es szín (sárga) -->
  <path id="region_2b" d="M320,20 L325,35 L315,35 Z M360,70 L345,75 L345,65 Z M320,120 L315,105 L325,105 Z M280,70 L295,65 L295,75 Z"
        fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Fű/talaj - 3-as szín (zöld) -->
  <path id="region_3" d="M0,200 Q100,220 200,200 Q300,180 400,200 L400,400 L0,400 Z"
        fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Virág szár 1 - 4-es szín (sötétzöld) -->
  <path id="region_4a" d="M100,380 Q95,300 100,250 L110,250 Q105,300 110,380 Z"
        fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Virág szár 2 - 4-es szín (sötétzöld) -->
  <path id="region_4b" d="M200,380 Q195,320 200,270 L210,270 Q205,320 210,380 Z"
        fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Virág szár 3 - 4-es szín (sötétzöld) -->
  <path id="region_4c" d="M300,380 Q295,310 300,240 L310,240 Q305,310 310,380 Z"
        fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Levél 1 - 4-es szín (sötétzöld) -->
  <ellipse id="region_4d" cx="85" cy="320" rx="20" ry="8" transform="rotate(-30 85 320)"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Levél 2 - 4-es szín (sötétzöld) -->
  <ellipse id="region_4e" cx="220" cy="340" rx="18" ry="7" transform="rotate(25 220 340)"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Virág 1 szirmok - 5-ös szín (piros) -->
  <ellipse id="region_5a" cx="80" cy="230" rx="20" ry="12" transform="rotate(-20 80 230)"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>
  <ellipse id="region_5b" cx="120" cy="230" rx="20" ry="12" transform="rotate(20 120 230)"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>
  <ellipse id="region_5c" cx="100" cy="215" rx="20" ry="12"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>
  <ellipse id="region_5d" cx="85" cy="250" rx="18" ry="10" transform="rotate(40 85 250)"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>
  <ellipse id="region_5e" cx="115" cy="250" rx="18" ry="10" transform="rotate(-40 115 250)"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Virág 1 közepe - 6-os szín (narancssárga) -->
  <circle id="region_6a" cx="100" cy="235" r="12"
          fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Virág 2 szirmok - 7-es szín (rózsaszín) -->
  <ellipse id="region_7a" cx="180" cy="250" rx="18" ry="10" transform="rotate(-25 180 250)"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>
  <ellipse id="region_7b" cx="220" cy="250" rx="18" ry="10" transform="rotate(25 220 250)"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>
  <ellipse id="region_7c" cx="200" cy="235" rx="18" ry="10"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>
  <ellipse id="region_7d" cx="185" cy="270" rx="16" ry="9" transform="rotate(35 185 270)"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>
  <ellipse id="region_7e" cx="215" cy="270" rx="16" ry="9" transform="rotate(-35 215 270)"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Virág 2 közepe - 8-as szín (lila) -->
  <circle id="region_8a" cx="200" cy="255" r="10"
          fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Virág 3 szirmok - 9-es szín (kék) -->
  <ellipse id="region_9a" cx="280" cy="220" rx="22" ry="13" transform="rotate(-15 280 220)"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>
  <ellipse id="region_9b" cx="320" cy="220" rx="22" ry="13" transform="rotate(15 320 220)"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>
  <ellipse id="region_9c" cx="300" cy="200" rx="22" ry="13"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>
  <ellipse id="region_9d" cx="285" cy="245" rx="20" ry="11" transform="rotate(30 285 245)"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>
  <ellipse id="region_9e" cx="315" cy="245" rx="20" ry="11" transform="rotate(-30 315 245)"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Virág 3 közepe - 6-os szín (narancssárga) -->
  <circle id="region_6b" cx="300" cy="225" r="14"
          fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Felhő 1 - 10-es szín (fehér/halványszürke) -->
  <ellipse id="region_10a" cx="60" cy="50" rx="35" ry="20"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>
  <ellipse id="region_10b" cx="90" cy="45" rx="30" ry="18"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>
  <ellipse id="region_10c" cx="75" cy="60" rx="25" ry="15"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Felhő 2 - 10-es szín -->
  <ellipse id="region_10d" cx="180" cy="35" rx="40" ry="22"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>
  <ellipse id="region_10e" cx="215" cy="30" rx="35" ry="20"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>
  <ellipse id="region_10f" cx="195" cy="48" rx="30" ry="16"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Pillangó test - 11-es szín (barna) -->
  <ellipse id="region_11" cx="150" cy="150" rx="5" ry="15"
           fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Pillangó szárny bal - 12-es szín (narancssárga-piros) -->
  <path id="region_12a" d="M145,145 Q120,130 125,150 Q120,170 145,155 Z"
        fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Pillangó szárny jobb - 12-es szín -->
  <path id="region_12b" d="M155,145 Q180,130 175,150 Q180,170 155,155 Z"
        fill="#FFFFFF" stroke="#333333" stroke-width="1"/>

  <!-- Számok overlay (opcionális - megjelenítéshez) -->
  <g id="numbers" font-family="Arial" font-size="8" fill="#666666" text-anchor="middle">
    <text x="200" y="100">1</text>
    <text x="320" y="73">2</text>
    <text x="200" y="300">3</text>
    <text x="105" y="320">4</text>
    <text x="100" y="235">5</text>
    <text x="100" y="238">6</text>
    <text x="200" y="255">7</text>
    <text x="200" y="258">8</text>
    <text x="300" y="225">9</text>
    <text x="150" y="45">10</text>
    <text x="150" y="153">11</text>
    <text x="135" y="150">12</text>
  </g>
</svg>'''

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(svg_content, encoding='utf-8')

    return str(output)


def create_demo_colors(output_path: str) -> str:
    """
    Létrehozza a demo színpalettát CSV formátumban.
    """
    colors = [
        (1, '#87CEEB', 'Égkék'),
        (2, '#FFD700', 'Napfény sárga'),
        (3, '#90EE90', 'Fűzöld'),
        (4, '#228B22', 'Erdőzöld'),
        (5, '#DC143C', 'Pipacs piros'),
        (6, '#FFA500', 'Narancssárga'),
        (7, '#FF69B4', 'Rózsaszín'),
        (8, '#9932CC', 'Orchidea lila'),
        (9, '#4169E1', 'Királykék'),
        (10, '#F5F5F5', 'Felhő fehér'),
        (11, '#8B4513', 'Barna'),
        (12, '#FF6347', 'Paradicsom'),
    ]

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    with open(output, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['color_id', 'hex_color', 'color_name'])
        for color in colors:
            writer.writerow(color)

    return str(output)


def create_complex_demo(output_dir: str) -> tuple:
    """
    Létrehoz egy komplexebb demo készletet.
    """
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    svg_path = create_demo_svg(output / 'demo.svg')
    colors_path = create_demo_colors(output / 'colors.csv')

    return svg_path, colors_path


if __name__ == "__main__":
    import sys
    output_dir = sys.argv[1] if len(sys.argv) > 1 else 'data/sample'

    svg_path, colors_path = create_complex_demo(output_dir)
    print(f"Demo SVG: {svg_path}")
    print(f"Demo Colors: {colors_path}")
