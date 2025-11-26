#!/usr/bin/env python3
"""
Web Server modul
Interaktív web nézet a számfestő animációkhoz.
Flask alapú szerver slider és ecset interakcióval.
"""

import os
import sys
from pathlib import Path
from flask import Flask, render_template, jsonify, request, send_from_directory
import yaml

# Helyi modulok
sys.path.insert(0, str(Path(__file__).parent.parent))
from src.svg_parser import SvgParser
from src.color_loader import ColorLoader
from src.animation_engine import AnimationEngine

app = Flask(__name__,
           template_folder=str(Path(__file__).parent.parent / 'templates'),
           static_folder=str(Path(__file__).parent.parent / 'static'))

# Globális változók a betöltött adatokhoz
current_engine = None
current_svg_path = None
current_colors_path = None


def load_config():
    """Konfiguráció betöltése."""
    config_path = Path(__file__).parent.parent / 'config.yaml'
    if config_path.exists():
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    return {}


@app.route('/')
def index():
    """Főoldal."""
    return render_template('index.html')


@app.route('/api/load', methods=['POST'])
def load_files():
    """SVG és szín fájlok betöltése."""
    global current_engine, current_svg_path, current_colors_path

    data = request.json
    svg_path = data.get('svg_path')
    colors_path = data.get('colors_path')

    try:
        svg_parser = SvgParser(svg_path).parse()
        color_loader = ColorLoader().load(colors_path)

        current_engine = AnimationEngine(svg_parser, color_loader)
        current_engine.generate_frames()

        current_svg_path = svg_path
        current_colors_path = colors_path

        return jsonify({
            'success': True,
            'stats': current_engine.calculate_statistics(),
            'total_frames': len(current_engine.frames)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/api/demo')
def load_demo():
    """Demo betöltése."""
    global current_engine, current_svg_path, current_colors_path

    # Demo fájlok létrehozása ha szükséges
    sample_dir = Path(__file__).parent.parent / 'data' / 'sample'
    svg_path = sample_dir / 'demo.svg'
    colors_path = sample_dir / 'colors.csv'

    if not svg_path.exists():
        from src.demo_generator import create_demo_svg, create_demo_colors
        create_demo_svg(str(svg_path))
        create_demo_colors(str(colors_path))

    try:
        svg_parser = SvgParser(str(svg_path)).parse()
        color_loader = ColorLoader().load(str(colors_path))

        current_engine = AnimationEngine(svg_parser, color_loader)
        current_engine.generate_frames()

        current_svg_path = str(svg_path)
        current_colors_path = str(colors_path)

        return jsonify({
            'success': True,
            'stats': current_engine.calculate_statistics(),
            'total_frames': len(current_engine.frames)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/api/frame/<int:index>')
def get_frame(index):
    """Egy adott kocka lekérése."""
    global current_engine

    if not current_engine:
        return jsonify({'error': 'Nincs betöltött animáció'}), 400

    frame = current_engine.get_frame(index)

    if frame:
        return jsonify({
            'success': True,
            'frame_number': frame.frame_number,
            'svg_content': frame.svg_content,
            'description': frame.description,
            'is_first': frame.is_first,
            'is_last': frame.is_last,
            'current_color': {
                'id': frame.current_color.color_id,
                'hex': frame.current_color.hex_color,
                'name': frame.current_color.name
            } if frame.current_color else None
        })

    return jsonify({'error': 'Kocka nem található'}), 404


@app.route('/api/colors')
def get_colors():
    """Színlista lekérése."""
    global current_engine

    if not current_engine:
        return jsonify({'error': 'Nincs betöltött animáció'}), 400

    colors = []
    for color in current_engine.color_loader.get_ordered_colors():
        colors.append({
            'id': color.color_id,
            'hex': color.hex_color,
            'name': color.name
        })

    return jsonify({'colors': colors})


@app.route('/api/stats')
def get_stats():
    """Statisztikák lekérése."""
    global current_engine

    if not current_engine:
        return jsonify({'error': 'Nincs betöltött animáció'}), 400

    return jsonify(current_engine.calculate_statistics())


@app.route('/output/<path:filename>')
def serve_output(filename):
    """Output fájlok kiszolgálása."""
    output_dir = Path(__file__).parent.parent / 'output'
    return send_from_directory(str(output_dir), filename)


def run_server(host='127.0.0.1', port=5000, debug=True):
    """Szerver indítása."""
    config = load_config()
    host = config.get('web', {}).get('host', host)
    port = config.get('web', {}).get('port', port)
    debug = config.get('web', {}).get('debug', debug)

    print(f"\n  Számfestő Animáció Készítő - Web Nézet")
    print(f"  ======================================")
    print(f"  URL: http://{host}:{port}")
    print(f"  Debug mód: {'BE' if debug else 'KI'}")
    print()

    app.run(host=host, port=port, debug=debug)


if __name__ == '__main__':
    run_server()
