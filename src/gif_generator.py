"""
GIF Generator modul
SVG kockákból optimalizált GIF animáció készítése.
"""

import io
import tempfile
from pathlib import Path
from typing import List, Optional, Tuple
from dataclasses import dataclass

from PIL import Image
import cairosvg

from .animation_engine import AnimationEngine, AnimationFrame


@dataclass
class GifSettings:
    """GIF beállítások."""
    max_width: int = 500
    max_height: int = 500
    frame_duration_ms: int = 500
    start_delay_ms: int = 1000
    end_delay_ms: int = 2000
    loop: int = 0  # 0 = végtelen
    optimize: bool = True
    colors: int = 256


class GifGenerator:
    """GIF animáció generátor."""

    def __init__(self, settings: Optional[GifSettings] = None):
        self.settings = settings or GifSettings()
        self.images: List[Image.Image] = []
        self.durations: List[int] = []

    def svg_to_image(self, svg_content: str,
                     width: Optional[int] = None,
                     height: Optional[int] = None) -> Image.Image:
        """SVG konvertálása PIL Image-ré."""
        # Méret meghatározása
        target_width = width or self.settings.max_width
        target_height = height or self.settings.max_height

        # SVG -> PNG konverzió cairosvg-vel
        png_data = cairosvg.svg2png(
            bytestring=svg_content.encode('utf-8'),
            output_width=target_width,
            output_height=target_height
        )

        # PNG -> PIL Image
        image = Image.open(io.BytesIO(png_data))

        # RGBA -> RGB konverzió (GIF nem támogat alpha csatornát)
        if image.mode == 'RGBA':
            background = Image.new('RGB', image.size, (255, 255, 255))
            background.paste(image, mask=image.split()[3])
            image = background
        elif image.mode != 'RGB':
            image = image.convert('RGB')

        return image

    def generate_from_engine(self, engine: AnimationEngine,
                            output_path: str) -> str:
        """
        Generálja a GIF-et az AnimationEngine-ből.

        Args:
            engine: Konfigurált AnimationEngine
            output_path: Kimeneti fájl útvonal

        Returns:
            A létrehozott fájl útvonala
        """
        self.images = []
        self.durations = []

        # Optimális méret számítása (arány megtartása)
        original_width = engine.svg_parser.width
        original_height = engine.svg_parser.height

        target_width, target_height = self._calculate_size(
            original_width, original_height
        )

        # Kockák konvertálása
        for frame in engine.frames:
            image = self.svg_to_image(
                frame.svg_content,
                target_width,
                target_height
            )

            # Színek csökkentése optimalizáláshoz
            if self.settings.optimize:
                image = image.quantize(colors=self.settings.colors)
                image = image.convert('RGB')

            self.images.append(image)

            # Időzítés beállítása
            if frame.is_first:
                duration = self.settings.start_delay_ms
            elif frame.is_last:
                duration = self.settings.end_delay_ms
            else:
                duration = self.settings.frame_duration_ms

            self.durations.append(duration)

        # GIF mentése
        return self._save_gif(output_path)

    def generate_from_frames(self, frames: List[AnimationFrame],
                            output_path: str,
                            original_size: Tuple[int, int] = (500, 500)) -> str:
        """
        Generálja a GIF-et kocka listából.
        """
        self.images = []
        self.durations = []

        target_width, target_height = self._calculate_size(*original_size)

        for frame in frames:
            image = self.svg_to_image(
                frame.svg_content,
                target_width,
                target_height
            )

            if self.settings.optimize:
                image = image.quantize(colors=self.settings.colors)
                image = image.convert('RGB')

            self.images.append(image)

            if frame.is_first:
                duration = self.settings.start_delay_ms
            elif frame.is_last:
                duration = self.settings.end_delay_ms
            else:
                duration = self.settings.frame_duration_ms

            self.durations.append(duration)

        return self._save_gif(output_path)

    def generate_from_svgs(self, svg_contents: List[str],
                          output_path: str,
                          durations: Optional[List[int]] = None) -> str:
        """
        Generálja a GIF-et nyers SVG tartalmakból.
        """
        self.images = []

        if durations:
            self.durations = durations
        else:
            self.durations = [self.settings.frame_duration_ms] * len(svg_contents)
            if len(svg_contents) > 0:
                self.durations[0] = self.settings.start_delay_ms
            if len(svg_contents) > 1:
                self.durations[-1] = self.settings.end_delay_ms

        for svg_content in svg_contents:
            image = self.svg_to_image(svg_content)

            if self.settings.optimize:
                image = image.quantize(colors=self.settings.colors)
                image = image.convert('RGB')

            self.images.append(image)

        return self._save_gif(output_path)

    def _calculate_size(self, original_width: float,
                       original_height: float) -> Tuple[int, int]:
        """Kiszámítja az optimális méretet arány megtartásával."""
        max_w = self.settings.max_width
        max_h = self.settings.max_height

        # Arány számítása
        ratio = min(max_w / original_width, max_h / original_height)

        # Ha az eredeti kisebb mint a maximum, ne nagyítsunk
        if ratio > 1:
            ratio = 1

        new_width = int(original_width * ratio)
        new_height = int(original_height * ratio)

        return new_width, new_height

    def _save_gif(self, output_path: str) -> str:
        """Menti a GIF fájlt."""
        if not self.images:
            raise ValueError("Nincsenek képek a GIF-hez")

        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)

        # Első kép mentése, többi hozzáfűzése
        self.images[0].save(
            output,
            save_all=True,
            append_images=self.images[1:],
            duration=self.durations,
            loop=self.settings.loop,
            optimize=self.settings.optimize
        )

        return str(output)

    def get_file_size(self, path: str) -> str:
        """Visszaadja a fájl méretét olvasható formátumban."""
        size = Path(path).stat().st_size

        for unit in ['B', 'KB', 'MB']:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024

        return f"{size:.1f} GB"


class PngSequenceGenerator:
    """PNG képsorozat generátor (videó készítéshez)."""

    def __init__(self, settings: Optional[GifSettings] = None):
        self.settings = settings or GifSettings()

    def generate(self, engine: AnimationEngine, output_dir: str) -> List[str]:
        """PNG sorozat generálása."""
        output = Path(output_dir)
        output.mkdir(parents=True, exist_ok=True)

        files = []
        gif_gen = GifGenerator(self.settings)

        for i, frame in enumerate(engine.frames):
            image = gif_gen.svg_to_image(frame.svg_content)

            filename = output / f"frame_{i:04d}.png"
            image.save(filename, 'PNG')
            files.append(str(filename))

        return files


# Példa használat
if __name__ == "__main__":
    print("GIF Generator modul")
    print("Használat:")
    print("  generator = GifGenerator()")
    print("  generator.generate_from_engine(engine, 'output.gif')")
