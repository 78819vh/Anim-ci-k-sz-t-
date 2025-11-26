#!/usr/bin/env python3
"""
Számfestő Animáció Készítő - Fő belépési pont
Parancssori interfész a GIF generáláshoz.
"""

import sys
from pathlib import Path
import yaml
import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.table import Table
from rich.panel import Panel

# Helyi modulok
sys.path.insert(0, str(Path(__file__).parent.parent))
from src.svg_parser import SvgParser
from src.color_loader import ColorLoader
from src.animation_engine import AnimationEngine, AnimationBuilder
from src.gif_generator import GifGenerator, GifSettings, PngSequenceGenerator

console = Console()


def load_config(config_path: str = None) -> dict:
    """Konfiguráció betöltése."""
    default_path = Path(__file__).parent.parent / 'config.yaml'
    path = Path(config_path) if config_path else default_path

    if path.exists():
        with open(path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    return {}


@click.group()
@click.version_option(version='1.0.0')
def cli():
    """
    Számfestő Animáció Készítő

    SVG alapú számfestő képekből látványos animációkat készít.
    """
    pass


@cli.command()
@click.option('--svg', '-s', required=True, help='Színes SVG fájl útvonala')
@click.option('--colors', '-c', required=True, help='Szín-mező párosítás fájl (CSV/Excel/TXT)')
@click.option('--output', '-o', default='output/animation.gif', help='Kimeneti GIF útvonal')
@click.option('--width', '-w', default=500, help='Maximum szélesség (px)')
@click.option('--height', '-h', default=500, help='Maximum magasság (px)')
@click.option('--speed', default=500, help='Kocka időtartam (ms)')
@click.option('--order', type=click.Choice(['by_number', 'by_area', 'random']),
              default='by_number', help='Színezési sorrend')
@click.option('--config', help='Egyedi config.yaml fájl')
def generate(svg, colors, output, width, height, speed, order, config):
    """
    GIF animáció generálása SVG-ből.

    Példa:
        python main.py generate -s kep.svg -c szinek.csv -o animacio.gif
    """
    console.print(Panel.fit(
        "[bold blue]Számfestő Animáció Készítő[/bold blue]",
        subtitle="GIF Generálás"
    ))

    # Konfiguráció
    cfg = load_config(config)

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        console=console
    ) as progress:
        # 1. SVG feldolgozása
        task1 = progress.add_task("[cyan]SVG feldolgozása...", total=100)

        try:
            svg_parser = SvgParser(svg).parse()
            progress.update(task1, completed=100)
            console.print(f"  ✓ SVG betöltve: {len(svg_parser.regions)} mező")
        except Exception as e:
            console.print(f"[red]Hiba az SVG feldolgozásakor: {e}[/red]")
            return

        # 2. Színek betöltése
        task2 = progress.add_task("[cyan]Színek betöltése...", total=100)

        try:
            color_loader = ColorLoader().load(colors)
            progress.update(task2, completed=100)
            console.print(f"  ✓ Színek betöltve: {len(color_loader)} szín")
        except Exception as e:
            console.print(f"[red]Hiba a színek betöltésekor: {e}[/red]")
            return

        # 3. Animáció generálása
        task3 = progress.add_task("[cyan]Animáció generálása...", total=100)

        engine = AnimationEngine(svg_parser, color_loader)
        frames = engine.generate_frames(color_order=order)
        progress.update(task3, completed=100)
        console.print(f"  ✓ Kockák generálva: {len(frames)} kocka")

        # 4. GIF készítése
        task4 = progress.add_task("[cyan]GIF készítése...", total=100)

        settings = GifSettings(
            max_width=width,
            max_height=height,
            frame_duration_ms=speed,
            start_delay_ms=cfg.get('animation', {}).get('start_delay_ms', 1000),
            end_delay_ms=cfg.get('animation', {}).get('end_delay_ms', 2000),
            optimize=True
        )

        generator = GifGenerator(settings)
        output_path = generator.generate_from_engine(engine, output)
        progress.update(task4, completed=100)

        file_size = generator.get_file_size(output_path)
        console.print(f"  ✓ GIF mentve: [green]{output_path}[/green] ({file_size})")

    # Összesítés
    console.print()
    table = Table(title="Animáció részletek")
    table.add_column("Tulajdonság", style="cyan")
    table.add_column("Érték", style="green")

    stats = engine.calculate_statistics()
    table.add_row("Kockák száma", str(stats['total_frames']))
    table.add_row("Színek száma", str(stats['total_colors']))
    table.add_row("Mezők száma", str(stats['total_regions']))
    table.add_row("Méret", f"{stats['svg_dimensions'][0]:.0f} x {stats['svg_dimensions'][1]:.0f} px")
    table.add_row("Kimeneti méret", f"{width} x {height} px (max)")
    table.add_row("Sebesség", f"{speed} ms/kocka")

    console.print(table)


@cli.command()
@click.option('--svg', '-s', required=True, help='SVG fájl útvonala')
def analyze(svg):
    """
    SVG fájl elemzése - mezők és struktúra kiírása.
    """
    console.print(Panel.fit("[bold]SVG Elemzés[/bold]"))

    try:
        parser = SvgParser(svg).parse()

        console.print(f"\n[cyan]Fájl:[/cyan] {svg}")
        console.print(f"[cyan]Méretek:[/cyan] {parser.width:.0f} x {parser.height:.0f} px")
        console.print(f"[cyan]ViewBox:[/cyan] {parser.viewbox}")
        console.print(f"[cyan]Mezők száma:[/cyan] {len(parser.regions)}")

        # Mezők listája
        if parser.regions:
            table = Table(title="\nMezők (első 20)")
            table.add_column("ID", style="cyan")
            table.add_column("Típus")
            table.add_column("Szín ID")
            table.add_column("Fill")

            for region in parser.regions[:20]:
                table.add_row(
                    region.id,
                    region.element_type,
                    str(region.color_id or '-'),
                    region.original_fill
                )

            console.print(table)

            if len(parser.regions) > 20:
                console.print(f"... és még {len(parser.regions) - 20} mező")

    except Exception as e:
        console.print(f"[red]Hiba: {e}[/red]")


@cli.command()
@click.option('--colors', '-c', required=True, help='Szín fájl útvonala')
def colors(colors):
    """
    Szín fájl elemzése - színek kiírása.
    """
    console.print(Panel.fit("[bold]Szín Elemzés[/bold]"))

    try:
        loader = ColorLoader().load(colors)

        table = Table(title="Betöltött színek")
        table.add_column("ID", style="cyan")
        table.add_column("Szín", style="bold")
        table.add_column("Név")
        table.add_column("Előnézet")

        for color in loader.get_ordered_colors():
            # Színes négyzet szimulálása
            table.add_row(
                str(color.color_id),
                color.hex_color,
                color.name,
                f"[on {color.hex_color}]    [/]"
            )

        console.print(table)

    except Exception as e:
        console.print(f"[red]Hiba: {e}[/red]")


@cli.command()
@click.option('--svg', '-s', required=True, help='Színes SVG fájl')
@click.option('--colors', '-c', required=True, help='Szín fájl')
@click.option('--output', '-o', default='output/frames', help='Kimeneti mappa')
def png_sequence(svg, colors, output):
    """
    PNG képsorozat generálása (videó készítéshez).
    """
    console.print(Panel.fit("[bold]PNG Sorozat Generálás[/bold]"))

    svg_parser = SvgParser(svg).parse()
    color_loader = ColorLoader().load(colors)
    engine = AnimationEngine(svg_parser, color_loader)
    engine.generate_frames()

    generator = PngSequenceGenerator()
    files = generator.generate(engine, output)

    console.print(f"[green]✓ {len(files)} PNG fájl létrehozva: {output}/[/green]")
    console.print("\nVideó készítés ffmpeg-gel:")
    console.print(f"  ffmpeg -framerate 2 -i {output}/frame_%04d.png -c:v libx264 output.mp4")


@cli.command()
def demo():
    """
    Demo futtatása a minta adatokkal.
    """
    console.print(Panel.fit("[bold blue]DEMO Futtatás[/bold blue]"))

    sample_dir = Path(__file__).parent.parent / 'data' / 'sample'
    svg_path = sample_dir / 'demo.svg'
    colors_path = sample_dir / 'colors.csv'
    output_path = Path(__file__).parent.parent / 'output' / 'demo_animation.gif'

    if not svg_path.exists() or not colors_path.exists():
        console.print("[yellow]Demo fájlok hiányoznak. Létrehozás...[/yellow]")
        create_demo_files()

    # Generálás
    from click.testing import CliRunner
    runner = CliRunner()
    result = runner.invoke(generate, [
        '--svg', str(svg_path),
        '--colors', str(colors_path),
        '--output', str(output_path),
        '--speed', '400'
    ])
    console.print(result.output)


def create_demo_files():
    """Demo fájlok létrehozása."""
    from .demo_generator import create_demo_svg, create_demo_colors

    sample_dir = Path(__file__).parent.parent / 'data' / 'sample'
    sample_dir.mkdir(parents=True, exist_ok=True)

    create_demo_svg(sample_dir / 'demo.svg')
    create_demo_colors(sample_dir / 'colors.csv')

    console.print("[green]Demo fájlok létrehozva![/green]")


if __name__ == '__main__':
    cli()
