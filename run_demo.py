#!/usr/bin/env python3
"""
Gyors Demo Futtatás
Generálja a demo GIF-et és megnyitja a web nézetet.
"""

import sys
import os
from pathlib import Path

# Projekt gyökér hozzáadása
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def main():
    print("\n" + "="*50)
    print("   SZÁMFESTŐ ANIMÁCIÓ KÉSZÍTŐ - DEMO")
    print("="*50 + "\n")

    # Demo fájlok létrehozása
    print("[1/3] Demo fájlok létrehozása...")
    from src.demo_generator import create_complex_demo
    sample_dir = project_root / 'data' / 'sample'
    svg_path, colors_path = create_complex_demo(str(sample_dir))
    print(f"      ✓ SVG: {svg_path}")
    print(f"      ✓ Színek: {colors_path}")

    # GIF generálása
    print("\n[2/3] GIF animáció generálása...")
    from src.svg_parser import SvgParser
    from src.color_loader import ColorLoader
    from src.animation_engine import AnimationEngine
    from src.gif_generator import GifGenerator, GifSettings

    try:
        svg_parser = SvgParser(str(svg_path)).parse()
        color_loader = ColorLoader().load(str(colors_path))

        print(f"      ✓ SVG betöltve: {len(svg_parser.regions)} mező")
        print(f"      ✓ Színek betöltve: {len(color_loader)} szín")

        engine = AnimationEngine(svg_parser, color_loader)
        frames = engine.generate_frames()
        print(f"      ✓ Kockák generálva: {len(frames)} kocka")

        # Output mappa
        output_dir = project_root / 'output'
        output_dir.mkdir(exist_ok=True)
        output_path = output_dir / 'demo_animation.gif'

        settings = GifSettings(
            max_width=400,
            max_height=400,
            frame_duration_ms=400,
            start_delay_ms=1000,
            end_delay_ms=2500
        )

        generator = GifGenerator(settings)
        result_path = generator.generate_from_engine(engine, str(output_path))
        file_size = generator.get_file_size(result_path)

        print(f"      ✓ GIF mentve: {result_path} ({file_size})")

    except ImportError as e:
        print(f"\n      ⚠ Hiányzó függőség: {e}")
        print("      Telepítsd: pip install -r requirements.txt")
        print("\n      Alternatíva: Nyisd meg a standalone_demo.html fájlt!")
        return

    # Web szerver
    print("\n[3/3] Interaktív nézet...")
    print("\n" + "-"*50)
    print("      KÉSZ! Válassz az alábbiak közül:")
    print("-"*50)
    print(f"\n  1. GIF megtekintése: {result_path}")
    print(f"\n  2. Önálló HTML demo: {project_root / 'standalone_demo.html'}")
    print("\n  3. Web szerver indítása (interaktív):")
    print("     python src/web_server.py")
    print("\n" + "="*50 + "\n")

    # Kérdés: szeretné-e elindítani a web szervert
    try:
        choice = input("Elindítsam a web szervert? (i/n): ").strip().lower()
        if choice in ('i', 'y', 'igen', 'yes'):
            print("\nWeb szerver indítása...")
            from src.web_server import run_server
            run_server()
    except KeyboardInterrupt:
        print("\n\nKilépés.")
    except Exception as e:
        print(f"\nHiba: {e}")
        print("Próbáld meg manuálisan: python src/web_server.py")


if __name__ == '__main__':
    main()
