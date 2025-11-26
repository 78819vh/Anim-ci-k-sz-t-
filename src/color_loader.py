"""
Color Loader modul
Szín-mező párosítások betöltése különböző formátumokból (CSV, Excel, TXT).
"""

import re
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import pandas as pd


@dataclass
class ColorInfo:
    """Egy szín információi."""
    color_id: int
    hex_color: str
    name: str = ""
    area_percentage: float = 0.0  # Terület aránya (rendezéshez)


class ColorLoader:
    """Szín-mező párosítások betöltése."""

    def __init__(self):
        self.colors: Dict[int, ColorInfo] = {}
        self.color_order: List[int] = []  # Színezési sorrend

    def load(self, file_path: str) -> 'ColorLoader':
        """Automatikusan felismeri a formátumot és betölti."""
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"Fájl nem található: {file_path}")

        suffix = path.suffix.lower()

        if suffix == '.csv':
            self._load_csv(path)
        elif suffix in ('.xlsx', '.xls'):
            self._load_excel(path)
        elif suffix == '.txt':
            self._load_txt(path)
        elif suffix == '.json':
            self._load_json(path)
        else:
            raise ValueError(f"Nem támogatott formátum: {suffix}")

        return self

    def _load_csv(self, path: Path):
        """CSV fájl betöltése."""
        df = pd.read_csv(path)
        self._parse_dataframe(df)

    def _load_excel(self, path: Path):
        """Excel fájl betöltése."""
        df = pd.read_excel(path)
        self._parse_dataframe(df)

    def _load_txt(self, path: Path):
        """TXT fájl betöltése (tabulátor vagy pontosvessző elválasztó)."""
        content = path.read_text(encoding='utf-8')

        # Elválasztó detektálása
        if '\t' in content:
            sep = '\t'
        elif ';' in content:
            sep = ';'
        else:
            sep = ','

        df = pd.read_csv(path, sep=sep)
        self._parse_dataframe(df)

    def _load_json(self, path: Path):
        """JSON fájl betöltése."""
        import json
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        if isinstance(data, list):
            for item in data:
                self._add_color_from_dict(item)
        elif isinstance(data, dict):
            for key, value in data.items():
                color_id = int(key)
                if isinstance(value, str):
                    self._add_color(color_id, value, f"Szín {color_id}")
                elif isinstance(value, dict):
                    self._add_color(
                        color_id,
                        value.get('hex', value.get('color', '#000000')),
                        value.get('name', f"Szín {color_id}")
                    )

    def _parse_dataframe(self, df: pd.DataFrame):
        """DataFrame feldolgozása."""
        # Oszlopnevek normalizálása
        df.columns = [str(c).lower().strip() for c in df.columns]

        # Oszlop megfeleltetések keresése
        id_cols = ['color_id', 'id', 'szin_id', 'szám', 'number', 'num', 'sorszam']
        color_cols = ['hex_color', 'hex', 'color', 'szin', 'colour', 'rgb']
        name_cols = ['color_name', 'name', 'nev', 'szinnev', 'label']

        id_col = self._find_column(df, id_cols)
        color_col = self._find_column(df, color_cols)
        name_col = self._find_column(df, name_cols)

        if id_col is None or color_col is None:
            raise ValueError("Nem található szín ID vagy szín oszlop")

        for _, row in df.iterrows():
            color_id = int(row[id_col])
            hex_color = self._normalize_hex(str(row[color_col]))
            name = str(row[name_col]) if name_col else f"Szín {color_id}"

            self._add_color(color_id, hex_color, name)

    def _find_column(self, df: pd.DataFrame, candidates: List[str]) -> Optional[str]:
        """Megkeresi az első egyező oszlopnevet."""
        for col in df.columns:
            col_lower = col.lower().strip()
            if col_lower in candidates:
                return col
            for cand in candidates:
                if cand in col_lower:
                    return col
        return None

    def _normalize_hex(self, color: str) -> str:
        """Normalizálja a hex színkódot."""
        color = color.strip()

        # Ha már jó formátumú
        if re.match(r'^#[0-9A-Fa-f]{6}$', color):
            return color.upper()

        # Ha nincs # előtte
        if re.match(r'^[0-9A-Fa-f]{6}$', color):
            return f"#{color.upper()}"

        # 3 karakteres hex
        if re.match(r'^#?[0-9A-Fa-f]{3}$', color):
            color = color.replace('#', '')
            return f"#{color[0]*2}{color[1]*2}{color[2]*2}".upper()

        # RGB formátum: rgb(r, g, b)
        rgb_match = re.match(r'rgb\s*\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)', color, re.I)
        if rgb_match:
            r, g, b = [int(x) for x in rgb_match.groups()]
            return f"#{r:02X}{g:02X}{b:02X}"

        return "#000000"  # Alapértelmezett fekete

    def _add_color(self, color_id: int, hex_color: str, name: str):
        """Hozzáad egy színt."""
        self.colors[color_id] = ColorInfo(
            color_id=color_id,
            hex_color=hex_color,
            name=name
        )
        if color_id not in self.color_order:
            self.color_order.append(color_id)

    def _add_color_from_dict(self, item: dict):
        """Dict-ből hozzáad egy színt."""
        color_id = item.get('color_id') or item.get('id') or item.get('num')
        hex_color = item.get('hex_color') or item.get('hex') or item.get('color')
        name = item.get('name') or item.get('color_name') or f"Szín {color_id}"

        if color_id and hex_color:
            self._add_color(int(color_id), self._normalize_hex(hex_color), name)

    def get_color_map(self) -> Dict[int, str]:
        """Visszaadja a szín ID -> hex szín megfeleltetést."""
        return {c.color_id: c.hex_color for c in self.colors.values()}

    def get_ordered_colors(self, order_by: str = 'by_number') -> List[ColorInfo]:
        """Visszaadja a színeket a megadott sorrendben."""
        colors = list(self.colors.values())

        if order_by == 'by_number':
            colors.sort(key=lambda c: c.color_id)
        elif order_by == 'by_area':
            colors.sort(key=lambda c: c.area_percentage, reverse=True)
        elif order_by == 'random':
            import random
            random.shuffle(colors)

        return colors

    def __len__(self):
        return len(self.colors)

    def __repr__(self):
        return f"ColorLoader({len(self.colors)} colors)"


# Példa használat
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        loader = ColorLoader()
        loader.load(sys.argv[1])
        print(f"Betöltött színek: {len(loader)}")
        for color in loader.get_ordered_colors():
            print(f"  #{color.color_id}: {color.hex_color} ({color.name})")
