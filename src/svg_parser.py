"""
SVG Parser modul
Beolvassa az SVG fájlokat és azonosítja a kifesthető mezőket.
"""

import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from lxml import etree
from dataclasses import dataclass, field


@dataclass
class SvgRegion:
    """Egy kifesthető mező az SVG-ben."""
    id: str
    element_type: str  # path, rect, circle, polygon, etc.
    color_id: Optional[int] = None
    original_fill: str = "#FFFFFF"
    target_fill: str = "#FFFFFF"
    path_data: str = ""
    attributes: Dict = field(default_factory=dict)


class SvgParser:
    """SVG fájlok feldolgozása számfestő animációhoz."""

    # SVG namespace
    SVG_NS = "http://www.w3.org/2000/svg"
    NSMAP = {'svg': SVG_NS}

    def __init__(self, svg_path: str):
        self.svg_path = Path(svg_path)
        self.tree = None
        self.root = None
        self.regions: List[SvgRegion] = []
        self.viewbox: Tuple[float, float, float, float] = (0, 0, 500, 500)
        self.width: float = 500
        self.height: float = 500

    def parse(self) -> 'SvgParser':
        """Beolvassa és feldolgozza az SVG fájlt."""
        if not self.svg_path.exists():
            raise FileNotFoundError(f"SVG fájl nem található: {self.svg_path}")

        # SVG beolvasása
        parser = etree.XMLParser(remove_blank_text=True)
        self.tree = etree.parse(str(self.svg_path), parser)
        self.root = self.tree.getroot()

        # Méretek kinyerése
        self._parse_dimensions()

        # Mezők azonosítása
        self._parse_regions()

        return self

    def _parse_dimensions(self):
        """Kinyeri az SVG méreteit."""
        # ViewBox
        viewbox = self.root.get('viewBox')
        if viewbox:
            parts = viewbox.replace(',', ' ').split()
            if len(parts) == 4:
                self.viewbox = tuple(float(p) for p in parts)

        # Width/Height
        width = self.root.get('width', str(self.viewbox[2]))
        height = self.root.get('height', str(self.viewbox[3]))

        # Egységek eltávolítása (px, pt, etc.)
        self.width = float(re.sub(r'[^\d.]', '', width) or self.viewbox[2])
        self.height = float(re.sub(r'[^\d.]', '', height) or self.viewbox[3])

    def _parse_regions(self):
        """Azonosítja a kifesthető mezőket."""
        self.regions = []

        # Különböző alakzat típusok keresése
        shape_types = ['path', 'rect', 'circle', 'ellipse', 'polygon', 'polyline']

        for shape_type in shape_types:
            # Keresés namespace-szel és anélkül
            elements = self.root.findall(f'.//{{{self.SVG_NS}}}{shape_type}')
            elements.extend(self.root.findall(f'.//{shape_type}'))

            for elem in elements:
                region = self._parse_element(elem, shape_type)
                if region:
                    self.regions.append(region)

        # Rendezés ID alapján (ha van szám az ID-ban)
        self.regions.sort(key=lambda r: self._extract_number(r.id))

    def _parse_element(self, elem: etree.Element, shape_type: str) -> Optional[SvgRegion]:
        """Feldolgoz egy SVG elemet."""
        elem_id = elem.get('id', f'{shape_type}_{len(self.regions)}')

        # Fill szín kinyerése
        fill = self._get_fill(elem)

        # Ha a fill 'none' vagy átlátszó, kihagyjuk (valószínűleg kontúr)
        if fill.lower() in ('none', 'transparent'):
            return None

        # Path data (path elemekhez)
        path_data = elem.get('d', '')

        # Szín ID kinyerése az ID-ból (pl. "region_5" -> 5)
        color_id = self._extract_number(elem_id)

        # Attribútumok mentése
        attrs = dict(elem.attrib)

        return SvgRegion(
            id=elem_id,
            element_type=shape_type,
            color_id=color_id,
            original_fill=fill,
            target_fill=fill,
            path_data=path_data,
            attributes=attrs
        )

    def _get_fill(self, elem: etree.Element) -> str:
        """Kinyeri a fill színt egy elemből."""
        # Inline fill attribútum
        fill = elem.get('fill', '')
        if fill:
            return fill

        # Style attribútumból
        style = elem.get('style', '')
        if style:
            match = re.search(r'fill:\s*([^;]+)', style)
            if match:
                return match.group(1).strip()

        return "#FFFFFF"

    def _extract_number(self, text: str) -> int:
        """Kinyeri az első számot egy szövegből."""
        match = re.search(r'\d+', text)
        return int(match.group()) if match else 0

    def get_regions_by_color(self, color_map: Dict[int, str]) -> Dict[str, List[SvgRegion]]:
        """Csoportosítja a mezőket szín szerint."""
        color_groups: Dict[str, List[SvgRegion]] = {}

        for region in self.regions:
            if region.color_id in color_map:
                color = color_map[region.color_id]
                region.target_fill = color
                if color not in color_groups:
                    color_groups[color] = []
                color_groups[color].append(region)

        return color_groups

    def generate_svg(self, filled_regions: List[SvgRegion] = None,
                     outline_only: bool = False,
                     show_numbers: bool = False) -> str:
        """Generál egy SVG-t a megadott kitöltött mezőkkel."""
        if filled_regions is None:
            filled_regions = []

        filled_ids = {r.id for r in filled_regions}

        # SVG másolat készítése
        svg_copy = etree.Element('svg', nsmap={None: self.SVG_NS})
        svg_copy.set('viewBox', f'{self.viewbox[0]} {self.viewbox[1]} {self.viewbox[2]} {self.viewbox[3]}')
        svg_copy.set('width', str(self.width))
        svg_copy.set('height', str(self.height))

        # Háttér
        bg = etree.SubElement(svg_copy, 'rect')
        bg.set('x', str(self.viewbox[0]))
        bg.set('y', str(self.viewbox[1]))
        bg.set('width', str(self.viewbox[2]))
        bg.set('height', str(self.viewbox[3]))
        bg.set('fill', '#FFFFFF')

        # Mezők hozzáadása
        for region in self.regions:
            elem = etree.SubElement(svg_copy, region.element_type)

            # Attribútumok másolása
            for key, value in region.attributes.items():
                if key not in ('fill', 'style'):
                    elem.set(key, value)

            # Fill beállítása
            if region.id in filled_ids:
                # Kifestett mező
                matching = next((r for r in filled_regions if r.id == region.id), None)
                elem.set('fill', matching.target_fill if matching else region.original_fill)
            elif outline_only:
                # Csak kontúr
                elem.set('fill', '#FFFFFF')
            else:
                elem.set('fill', region.original_fill)

            # Kontúr hozzáadása
            elem.set('stroke', '#333333')
            elem.set('stroke-width', '1')

        return etree.tostring(svg_copy, pretty_print=True, encoding='unicode')

    def __repr__(self):
        return f"SvgParser('{self.svg_path}', regions={len(self.regions)})"


# Példa használat
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        parser = SvgParser(sys.argv[1])
        parser.parse()
        print(f"Talált mezők: {len(parser.regions)}")
        for r in parser.regions[:10]:
            print(f"  - {r.id}: {r.element_type}, fill={r.original_fill}")
