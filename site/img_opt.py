"""Bildoptimierung fuer den Seitenbau, ohne neue Build-Abhaengigkeiten.

og-Bilder: Chrome-Screenshot-PNG -> JPEG q80 (spart ~70 % gegenueber PNG).
images/: JPEGs verlustarm neu kodieren (gleiche Abmessungen, q82, progressiv).

Konverter-Kette: Pillow, sonst ImageMagick (auf den GitHub-Runnern
vorinstalliert), sonst ffmpeg (ebenfalls vorinstalliert). Die og-Konvertierung
faellt bewusst laut aus, damit og:image-Referenzen nie auf fehlende Dateien
zeigen. Die images/-Optimierung faellt auf eine unveraenderte Kopie zurueck
(nur Warnung), weil dort keine Referenz vom Erfolg abhaengt.
"""
import os
import shutil
import subprocess


def _convert_with_pillow(src, dst, quality):
    from PIL import Image
    im = Image.open(src)
    im.load()
    if im.mode != 'RGB':
        im = im.convert('RGB')
    im.save(dst, 'JPEG', quality=quality, optimize=True, progressive=True)


def _convert_with_magick(src, dst, quality):
    exe = shutil.which('magick') or shutil.which('convert')
    if not exe:
        raise RuntimeError('no imagemagick')
    subprocess.run([exe, src, '-quality', str(quality), '-interlace', 'Plane',
                    '-strip', dst], check=True, capture_output=True)


def _convert_with_ffmpeg(src, dst, quality):
    exe = shutil.which('ffmpeg')
    if not exe:
        raise RuntimeError('no ffmpeg')
    # ffmpeg-qscale 2 (best) .. 31; 3 ~ JPEG q82-85
    qscale = '3' if quality >= 82 else '4'
    subprocess.run([exe, '-y', '-loglevel', 'error', '-i', src,
                    '-q:v', qscale, dst], check=True, capture_output=True)


def to_jpeg(src, dst, quality=80):
    """Schreibt src als JPEG nach dst. Lauter Fehler, wenn kein Konverter da ist."""
    for conv in (_convert_with_pillow, _convert_with_magick, _convert_with_ffmpeg):
        try:
            conv(src, dst, quality)
            if os.path.isfile(dst) and os.path.getsize(dst) > 0:
                return
        except Exception:
            continue
    raise RuntimeError('kein JPEG-Konverter verfuegbar (Pillow/ImageMagick/ffmpeg)')


def png_to_jpg(png_path, jpg_path, quality=80):
    """Konvertiert ein Screenshot-PNG nach JPEG und entfernt das PNG."""
    to_jpeg(png_path, jpg_path, quality)
    os.remove(png_path)


def copy_images_optimized(src, dst, quality=82):
    """Kopiert images/ nach out/images und kodiert JPEGs verlustarm neu.

    Nur wenn die neue Datei kleiner ist, ersetzt sie das Original. Andere
    Dateitypen werden unveraendert kopiert. Ohne Konverter: unveraenderte
    Kopie mit Warnung.
    """
    done = 0
    saved = 0
    converted_any = False
    for root, _dirs, files in os.walk(src):
        rel = os.path.relpath(root, src)
        target_dir = dst if rel == '.' else os.path.join(dst, rel)
        os.makedirs(target_dir, exist_ok=True)
        for name in files:
            s = os.path.join(root, name)
            d = os.path.join(target_dir, name)
            if name.lower().endswith(('.jpg', '.jpeg')):
                try:
                    to_jpeg(s, d, quality)
                    converted_any = True
                    if os.path.getsize(d) >= os.path.getsize(s):
                        shutil.copyfile(s, d)
                    else:
                        done += 1
                        saved += os.path.getsize(s) - os.path.getsize(d)
                    continue
                except Exception:
                    pass
            shutil.copyfile(s, d)
    if converted_any:
        print('images: %d JPEGs neu kodiert, %.1f MB eingespart' % (done, saved / 1e6))
    else:
        print('::warning::kein JPEG-Konverter verfuegbar, images/ unoptimiert kopiert')
