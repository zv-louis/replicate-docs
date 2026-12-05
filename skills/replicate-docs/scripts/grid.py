# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
"""画像に方眼を重ねる。画素の座標を読み取って、位置や寸法を測るときに使う。

使い方:
  uv run grid.py <画像.png> [--step 50] [-o <出力.png>]
出力を省くと、一時フォルダに <画像名>_grid.png を作る（成果物には入れない）。
mm にするには、画素 ÷ dpi × 25.4。
"""
import argparse
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw


def grid(src: Path, step: int, out: Path | None) -> Path:
    img = Image.open(src).convert("RGB")
    d = ImageDraw.Draw(img)
    w, h = img.size
    for x in range(0, w, step):
        d.line([(x, 0), (x, h)], fill=(255, 0, 0) if x % (step * 5) == 0 else (255, 160, 160), width=1)
        d.text((x + 2, 2), str(x), fill=(200, 0, 0))
    for y in range(0, h, step):
        d.line([(0, y), (w, y)], fill=(255, 0, 0) if y % (step * 5) == 0 else (255, 160, 160), width=1)
        d.text((2, y + 2), str(y), fill=(200, 0, 0))
    out = out or Path(tempfile.gettempdir()) / f"{src.stem}_grid.png"
    img.save(out)
    return out


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image", type=Path)
    ap.add_argument("--step", type=int, default=100, help="方眼の間隔（画素。既定 100）")
    ap.add_argument("-o", "--output", type=Path, help="出力先（省くと一時フォルダ）")
    a = ap.parse_args()
    print(f"方眼つき画像: {grid(a.image, a.step, a.output)}")
