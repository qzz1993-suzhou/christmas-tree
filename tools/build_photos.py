# -*- coding: utf-8 -*-
"""把 images/ 里的原始照片压成网页版：images/final/NN.jpg + images/manifest.json
- 最长边 1280px，JPEG q82
- 自动摆正 EXIF orientation、清掉 EXIF/GPS 等隐私信息
- HEIC/HEIF（哪怕扩展名写成 .JPG）自动转 JPEG
用法： python tools/build_photos.py
"""
import os, glob, json, sys
from PIL import Image, ImageOps

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except Exception as e:  # 没装 pillow_heif 也能处理普通 JPEG
    print("pillow_heif not available:", e)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "images")
OUT = os.path.join(SRC, "final")
MAX_SIDE = 1280
QUALITY = 82

def natural_key(p):
    n = os.path.splitext(os.path.basename(p))[0]
    return (int(n) if n.isdigit() else 10**9, n)

def main():
    os.makedirs(OUT, exist_ok=True)
    files = [f for f in glob.glob(os.path.join(SRC, "*"))
             if os.path.splitext(f)[1].lower() in (".jpg", ".jpeg", ".png", ".heic", ".heif")]
    files.sort(key=natural_key)
    manifest, idx, total_in, total_out = [], 0, 0, 0
    for f in files:
        try:
            im = Image.open(f)
            im = ImageOps.exif_transpose(im)     # 摆正方向
            im = im.convert("RGB")
            before = im.size
            im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
            idx += 1
            name = "%02d.jpg" % idx
            dst = os.path.join(OUT, name)
            im.save(dst, "JPEG", quality=QUALITY, optimize=True, progressive=True)  # 不传 exif => 元数据清空
            total_in += os.path.getsize(f)
            total_out += os.path.getsize(dst)
            manifest.append("final/" + name)
            print("%-10s %sx%s -> %s %sx%s  %.2fMB -> %.0fKB" % (
                os.path.basename(f), before[0], before[1], name, im.size[0], im.size[1],
                os.path.getsize(f) / 1048576, os.path.getsize(dst) / 1024))
        except Exception as e:
            print("SKIP %s : %s" % (os.path.basename(f), e))
    with open(os.path.join(SRC, "manifest.json"), "w", encoding="utf-8") as fp:
        json.dump(manifest, fp, ensure_ascii=False, indent=1)
    print("\n%d photos -> %d files, %.1f MB -> %.1f MB, manifest: images/manifest.json" % (
        len(files), idx, total_in / 1048576, total_out / 1048576))

if __name__ == "__main__":
    main()
