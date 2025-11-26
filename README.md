# Számfestő Animáció Készítő

Professzionális eszköz számfestő (paint-by-numbers) termékek bemutatásához.

## Funkciók

- **Lépésenkénti animáció**: Színről színre épül fel a festmény
- **GIF export**: Reklámkész, optimalizált GIF-ek (max 500x500px)
- **Interaktív web nézet**: Slider és "ecset" interakció
- **Többféle formátum**: SVG, PNG, GIF kimenet

## Gyors indítás

```bash
# Függőségek telepítése
pip install -r requirements.txt

# GIF generálás
python src/main.py --input data/sample --output output/animation.gif

# Web nézet indítása
python src/web_server.py
```

## Fájl struktúra

```
data/
  └── sample/
      ├── outline.svg      # Vonalas/számozott kép
      ├── colored.svg      # Színes végeredmény
      └── colors.csv       # Szín-mező párosítás

output/
  └── (generált fájlok)
```

## Konfiguráció

A `config.yaml` fájlban állítható:
- Animáció sebesség (ms/frame)
- Kimeneti méret (max 500x500)
- Színek sorrendje
- GIF optimalizálás

## Szín-mező CSV formátum

```csv
color_id,hex_color,color_name
1,#FF5733,Narancssárga
2,#3498DB,Égkék
3,#2ECC71,Smaragdzöld
```
