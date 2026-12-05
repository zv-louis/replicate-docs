# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
"""原本の画像と再現した画像の同じ範囲を切り出して、縦に並べる（上が原本、下が再現）。

使い方:
  uv run compare.py <原本.png> <再現.png> -o <出力.png> --box 左 上 右 下
座標は原本の画像の画素。再現の画像は、原本と同じ幅に拡縮してから切り出す。
"""
import argparse
import sys

from PIL import Image


def utf8_console():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")


def main():
    utf8_console()  # --help の日本語が cp932 で化けないよう、先に設定する
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("original")
    ap.add_argument("replica")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--box", type=int, nargs=4, metavar=("L", "T", "R", "B"), help="省くと全体")
    a = ap.parse_args()

    org = Image.open(a.original).convert("RGB")
    rep = Image.open(a.replica).convert("RGB")
    rep = rep.resize((org.width, round(rep.height * org.width / rep.width)))
    box = tuple(a.box) if a.box else (0, 0, org.width, org.height)
    parts = [org.crop(box), rep.crop(box)]
    w, h = parts[0].size
    out = Image.new("RGB", (w, h * 2 + 6), "red")
    out.paste(parts[0], (0, 0))
    out.paste(parts[1], (0, h + 6))
    out.save(a.output)
    print(f"保存しました: {a.output}")


if __name__ == "__main__":
    main()
