# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""ODT・docx に入っているレイアウト枠・図形・画像の数を数える（0 が望ましい）。

使い方: uv run frames.py <ファイル>.odt|.docx
ODT は content.xml の draw: 要素、docx は document.xml の枠（w:framePr）・描画（w:drawing）・
旧式の図形（w:pict）・テキストボックス（w:txbxContent）を数える。
"""
import argparse
import re
import sys
import zipfile

PARTS = {
    ".odt": ("content.xml", {"draw:*（枠・図形・画像）": r"<draw:"}),
    ".docx": ("word/document.xml", {
        "w:framePr（段落の枠）": r"<w:framePr\b",
        "w:drawing（図形・画像）": r"<w:drawing\b",
        "w:pict（旧式の図形）": r"<w:pict\b",
        "w:txbxContent（テキストボックス）": r"<w:txbxContent\b",
    }),
}


def utf8_console():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")


def main():
    utf8_console()  # --help の日本語が cp932 で化けないよう、先に設定する
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    a = ap.parse_args()
    ext = a.file[a.file.rfind("."):].lower()
    if ext not in PARTS:
        sys.exit("対応しているのは .odt と .docx です。")
    part, patterns = PARTS[ext]
    with zipfile.ZipFile(a.file) as z:
        xml = z.read(part).decode("utf-8")
    total = 0
    for label, pat in patterns.items():
        n = len(re.findall(pat, xml))
        total += n
        print(f"{label}: {n}")
    print(f"合計: {total}")


if __name__ == "__main__":
    main()
