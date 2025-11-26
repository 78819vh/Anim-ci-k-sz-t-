/**
 * Számfestő Animáció Készítő - JavaScript
 * Interaktív web nézet kezelése
 */

class PaintByNumbersApp {
    constructor() {
        this.frames = [];
        this.colors = [];
        this.currentFrame = 0;
        this.totalFrames = 0;
        this.isPlaying = false;
        this.playInterval = null;
        this.speed = 500;
        this.selectedColor = null;
        this.filledRegions = new Set();

        this.init();
    }

    init() {
        this.bindEvents();
    }

    bindEvents() {
        // Demo betöltés
        document.getElementById('loadDemo').addEventListener('click', () => this.loadDemo());

        // Animáció vezérlők
        document.getElementById('playBtn').addEventListener('click', () => this.play());
        document.getElementById('pauseBtn').addEventListener('click', () => this.pause());
        document.getElementById('resetBtn').addEventListener('click', () => this.reset());

        // Slider-ek
        document.getElementById('frameSlider').addEventListener('input', (e) => {
            this.goToFrame(parseInt(e.target.value));
        });

        document.getElementById('comparisonSlider').addEventListener('input', (e) => {
            this.updateComparison(parseInt(e.target.value));
        });

        document.getElementById('speedSlider').addEventListener('input', (e) => {
            this.speed = parseInt(e.target.value);
            document.getElementById('speedValue').textContent = this.speed + 'ms';
            if (this.isPlaying) {
                this.pause();
                this.play();
            }
        });

        // Ecset törlés
        document.getElementById('clearBrush').addEventListener('click', () => this.clearBrush());
    }

    async loadDemo() {
        const btn = document.getElementById('loadDemo');
        btn.disabled = true;
        btn.innerHTML = '<span class="loading"></span> Betöltés...';

        try {
            const response = await fetch('/api/demo');
            const data = await response.json();

            if (data.success) {
                this.totalFrames = data.total_frames;
                await this.loadColors();
                await this.loadAllFrames();
                this.updateStats(data.stats);
                this.enableControls();
                this.setupComparison();
                this.setupBrushMode();
                btn.textContent = 'Demo Újratöltése';
            } else {
                alert('Hiba: ' + data.error);
            }
        } catch (error) {
            console.error('Hiba:', error);
            alert('Hiba történt a betöltés során');
        }

        btn.disabled = false;
    }

    async loadColors() {
        const response = await fetch('/api/colors');
        const data = await response.json();
        this.colors = data.colors;
        this.renderColorPalette();
    }

    async loadAllFrames() {
        this.frames = [];

        for (let i = 0; i < this.totalFrames; i++) {
            const response = await fetch(`/api/frame/${i}`);
            const data = await response.json();

            if (data.success) {
                this.frames.push(data);
            }
        }

        // Első kocka megjelenítése
        this.goToFrame(0);
        document.getElementById('frameSlider').max = this.totalFrames - 1;
    }

    renderColorPalette() {
        const grid = document.getElementById('colorsGrid');
        grid.innerHTML = '';

        this.colors.forEach(color => {
            const item = document.createElement('div');
            item.className = 'color-item';
            item.dataset.colorId = color.id;
            item.innerHTML = `
                <div class="color-swatch" style="background-color: ${color.hex}"></div>
                <span class="color-id">#${color.id}</span>
                <span class="color-name">${color.name}</span>
            `;

            item.addEventListener('click', () => this.selectColor(color));
            grid.appendChild(item);
        });
    }

    selectColor(color) {
        this.selectedColor = color;

        // Aktív állapot frissítése
        document.querySelectorAll('.color-item').forEach(item => {
            item.classList.toggle('active', item.dataset.colorId == color.id);
        });

        // Kiválasztott szín megjelenítése
        document.getElementById('selectedColor').style.backgroundColor = color.hex;
        document.getElementById('selectedColorName').textContent = `#${color.id} - ${color.name}`;
    }

    goToFrame(index) {
        if (index < 0 || index >= this.frames.length) return;

        this.currentFrame = index;
        const frame = this.frames[index];

        // Animáció canvas frissítése
        const canvas = document.getElementById('animationCanvas');
        canvas.innerHTML = frame.svg_content;

        // Slider és info frissítése
        document.getElementById('frameSlider').value = index;
        document.getElementById('frameInfo').textContent = `${index + 1} / ${this.totalFrames}`;
    }

    play() {
        if (this.isPlaying) return;

        this.isPlaying = true;
        document.getElementById('playBtn').disabled = true;
        document.getElementById('pauseBtn').disabled = false;

        this.playInterval = setInterval(() => {
            if (this.currentFrame < this.totalFrames - 1) {
                this.goToFrame(this.currentFrame + 1);
            } else {
                // Végére értünk, újrakezdés
                this.goToFrame(0);
            }
        }, this.speed);
    }

    pause() {
        this.isPlaying = false;
        clearInterval(this.playInterval);
        document.getElementById('playBtn').disabled = false;
        document.getElementById('pauseBtn').disabled = true;
    }

    reset() {
        this.pause();
        this.goToFrame(0);
    }

    enableControls() {
        document.getElementById('playBtn').disabled = false;
        document.getElementById('resetBtn').disabled = false;
        document.getElementById('frameSlider').disabled = false;
        document.getElementById('comparisonSlider').disabled = false;
    }

    updateStats(stats) {
        document.getElementById('statsSection').style.display = 'block';
        document.getElementById('statFrames').textContent = stats.total_frames;
        document.getElementById('statColors').textContent = stats.total_colors;
        document.getElementById('statRegions').textContent = stats.total_regions;
        document.getElementById('statSize').textContent =
            `${Math.round(stats.svg_dimensions[0])} x ${Math.round(stats.svg_dimensions[1])}`;
    }

    setupComparison() {
        if (this.frames.length < 2) return;

        const container = document.getElementById('comparisonContainer');
        const firstFrame = this.frames[0];
        const lastFrame = this.frames[this.frames.length - 1];

        container.innerHTML = `
            <div class="before-layer">${firstFrame.svg_content}</div>
            <div class="after-layer">${lastFrame.svg_content}</div>
        `;

        this.updateComparison(50);
    }

    updateComparison(value) {
        const afterLayer = document.querySelector('.after-layer');
        if (afterLayer) {
            afterLayer.style.clipPath = `inset(0 ${100 - value}% 0 0)`;
        }
    }

    setupBrushMode() {
        if (this.frames.length === 0) return;

        const canvas = document.getElementById('brushCanvas');
        const firstFrame = this.frames[0];
        canvas.innerHTML = firstFrame.svg_content;

        this.filledRegions = new Set();

        // Kattintás kezelés az SVG elemeken
        const svg = canvas.querySelector('svg');
        if (svg) {
            svg.querySelectorAll('path, rect, circle, ellipse, polygon').forEach(elem => {
                elem.style.cursor = 'pointer';
                elem.addEventListener('click', (e) => this.paintRegion(e.target));
            });
        }
    }

    paintRegion(element) {
        if (!this.selectedColor) {
            alert('Előbb válassz ki egy színt a palettából!');
            return;
        }

        const regionId = element.id || element.getAttribute('id');
        if (regionId && regionId.startsWith('region_')) {
            element.setAttribute('fill', this.selectedColor.hex);
            this.filledRegions.add(regionId);

            // Kis animáció
            element.style.transition = 'all 0.2s ease';
            element.style.transform = 'scale(1.02)';
            setTimeout(() => {
                element.style.transform = 'scale(1)';
            }, 200);
        }
    }

    clearBrush() {
        this.setupBrushMode();
    }
}

// Alkalmazás indítása
document.addEventListener('DOMContentLoaded', () => {
    window.app = new PaintByNumbersApp();
});
