# /// script
# requires-python = ">=3.12"
# dependencies = ["pypdfium2"]
# ///
"""PDF が使っているフォント名を、ページごとに表示する。

スキャンした PDF（画像だけのもの）には文字がないので、何も出ない。その場合は画像を見て判断する。
使い方: uv run fonts.py <ファイル>.pdf
"""
import argparse
import ctypes
import sys
from collections import Counter

import pypdfium2 as pdfium
import pypdfium2.raw as raw


def utf8_console():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")


def font_name(font) -> str:
    n = raw.FPDFFont_GetBaseFontName(font, None, 0)
    if n <= 0:
        return "(不明)"
    buf = ctypes.create_string_buffer(n)
    raw.FPDFFont_GetBaseFontName(font, buf, n)
    return buf.value.decode("utf-8", "replace")


def main():
    utf8_console()  # --help の日本語が cp932 で化けないよう、先に設定する
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    a = ap.parse_args()
    doc = pdfium.PdfDocument(a.pdf)
    for i in range(len(doc)):
        page = doc[i]
        cnt = Counter()
        for obj in page.get_objects(filter=[raw.FPDF_PAGEOBJ_TEXT]):
            cnt[font_name(raw.FPDFTextObj_GetFont(obj.raw))] += 1
        print(f"ページ {i + 1}:", ", ".join(f"{k}（{v}）" for k, v in cnt.most_common()) or "文字なし（画像だけのページ）")


if __name__ == "__main__":
    main()
