"""
Animation Engine modul
Lépésenkénti kifestés animáció logika.
"""

from typing import List, Dict, Generator, Tuple, Optional
from dataclasses import dataclass
from copy import deepcopy

from .svg_parser import SvgParser, SvgRegion
from .color_loader import ColorLoader, ColorInfo


@dataclass
class AnimationFrame:
    """Egy animáció kocka."""
    frame_number: int
    svg_content: str
    current_color: Optional[ColorInfo]
    filled_regions: List[SvgRegion]
    is_first: bool = False
    is_last: bool = False
    description: str = ""


class AnimationEngine:
    """Számfestő animáció motor."""

    def __init__(self, svg_parser: SvgParser, color_loader: ColorLoader):
        self.svg_parser = svg_parser
        self.color_loader = color_loader
        self.frames: List[AnimationFrame] = []

    def generate_frames(self,
                       color_order: str = 'by_number',
                       include_blank: bool = True,
                       include_final: bool = True) -> List[AnimationFrame]:
        """
        Generálja az animáció kockáit.

        Args:
            color_order: Színezési sorrend ('by_number', 'by_area', 'random')
            include_blank: Üres (csak kontúr) kocka az elején
            include_final: Extra kocka a végén (teljes kép)

        Returns:
            Lista az animáció kockákból
        """
        self.frames = []
        frame_num = 0
        filled_regions: List[SvgRegion] = []

        # Szín megfeleltetés
        color_map = self.color_loader.get_color_map()

        # Régiók hozzárendelése a színekhez
        for region in self.svg_parser.regions:
            if region.color_id in color_map:
                region.target_fill = color_map[region.color_id]

        # Rendezett színek
        ordered_colors = self.color_loader.get_ordered_colors(color_order)

        # 1. Üres kocka (csak kontúrok)
        if include_blank:
            blank_svg = self.svg_parser.generate_svg(
                filled_regions=[],
                outline_only=True
            )
            self.frames.append(AnimationFrame(
                frame_number=frame_num,
                svg_content=blank_svg,
                current_color=None,
                filled_regions=[],
                is_first=True,
                description="Üres sablon - számozott kontúrok"
            ))
            frame_num += 1

        # 2. Színenkénti kockák
        for color_info in ordered_colors:
            # Ehhez a színhez tartozó régiók
            color_regions = [
                r for r in self.svg_parser.regions
                if r.color_id == color_info.color_id
            ]

            if not color_regions:
                continue

            # Régiók hozzáadása a kitöltöttekhez
            for region in color_regions:
                region_copy = deepcopy(region)
                region_copy.target_fill = color_info.hex_color
                filled_regions.append(region_copy)

            # Kocka generálása
            svg_content = self.svg_parser.generate_svg(
                filled_regions=filled_regions,
                outline_only=False
            )

            self.frames.append(AnimationFrame(
                frame_number=frame_num,
                svg_content=svg_content,
                current_color=color_info,
                filled_regions=deepcopy(filled_regions),
                description=f"Szín #{color_info.color_id}: {color_info.name} ({color_info.hex_color})"
            ))
            frame_num += 1

        # 3. Utolsó kocka (teljes kép, extra hosszabb megjelenítéshez)
        if include_final and self.frames:
            final_frame = deepcopy(self.frames[-1])
            final_frame.frame_number = frame_num
            final_frame.is_last = True
            final_frame.description = "Kész festmény"
            self.frames.append(final_frame)

        # Első és utolsó jelölése
        if self.frames:
            self.frames[0].is_first = True
            self.frames[-1].is_last = True

        return self.frames

    def generate_frames_iterator(self, **kwargs) -> Generator[AnimationFrame, None, None]:
        """
        Generátor verzió - memória hatékony nagy képekhez.
        """
        frames = self.generate_frames(**kwargs)
        for frame in frames:
            yield frame

    def get_frame_count(self) -> int:
        """Visszaadja a kockák számát."""
        return len(self.frames)

    def get_frame(self, index: int) -> Optional[AnimationFrame]:
        """Visszaad egy adott kockát."""
        if 0 <= index < len(self.frames):
            return self.frames[index]
        return None

    def get_color_sequence(self) -> List[Tuple[int, str, str]]:
        """
        Visszaadja a színezési sorrendet.

        Returns:
            Lista: [(color_id, hex_color, name), ...]
        """
        sequence = []
        for frame in self.frames:
            if frame.current_color:
                c = frame.current_color
                sequence.append((c.color_id, c.hex_color, c.name))
        return sequence

    def calculate_statistics(self) -> Dict:
        """Statisztikákat számol az animációról."""
        return {
            'total_frames': len(self.frames),
            'total_colors': len(self.color_loader),
            'total_regions': len(self.svg_parser.regions),
            'svg_dimensions': (self.svg_parser.width, self.svg_parser.height),
            'color_sequence': self.get_color_sequence()
        }


class AnimationBuilder:
    """Builder pattern az animáció konfigurálásához."""

    def __init__(self):
        self.svg_path: Optional[str] = None
        self.color_path: Optional[str] = None
        self.color_order: str = 'by_number'
        self.include_blank: bool = True
        self.include_final: bool = True

    def with_svg(self, path: str) -> 'AnimationBuilder':
        self.svg_path = path
        return self

    def with_colors(self, path: str) -> 'AnimationBuilder':
        self.color_path = path
        return self

    def with_order(self, order: str) -> 'AnimationBuilder':
        self.color_order = order
        return self

    def with_blank_frame(self, include: bool) -> 'AnimationBuilder':
        self.include_blank = include
        return self

    def with_final_frame(self, include: bool) -> 'AnimationBuilder':
        self.include_final = include
        return self

    def build(self) -> AnimationEngine:
        if not self.svg_path or not self.color_path:
            raise ValueError("SVG és szín fájl megadása kötelező")

        svg_parser = SvgParser(self.svg_path).parse()
        color_loader = ColorLoader().load(self.color_path)

        engine = AnimationEngine(svg_parser, color_loader)
        engine.generate_frames(
            color_order=self.color_order,
            include_blank=self.include_blank,
            include_final=self.include_final
        )

        return engine


# Példa használat
if __name__ == "__main__":
    print("Animation Engine modul")
    print("Használat: AnimationBuilder().with_svg('...').with_colors('...').build()")
