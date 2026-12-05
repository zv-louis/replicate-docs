# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""この PC で使えるフォント名を表示する（Windows では GDI、それ以外では fc-list）。

使い方:
  uv run fontlist.py                 (すべて)
  uv run fontlist.py 明朝|Mincho|Noto  (正規表現で絞る。大文字小文字は区別しない)
Windows では日本語の名前（例：ＭＳ 明朝）で出ることがある。Word は日本語名も英語名（MS Mincho）も受け付ける。
"""
import argparse
import re
import subprocess
import sys


def utf8_console():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")


def windows_families() -> set[str]:
    import ctypes
    from ctypes import wintypes

    class LOGFONTW(ctypes.Structure):
        _fields_ = [
            ("lfHeight", wintypes.LONG), ("lfWidth", wintypes.LONG), ("lfEscapement", wintypes.LONG),
            ("lfOrientation", wintypes.LONG), ("lfWeight", wintypes.LONG), ("lfItalic", wintypes.BYTE),
            ("lfUnderline", wintypes.BYTE), ("lfStrikeOut", wintypes.BYTE), ("lfCharSet", wintypes.BYTE),
            ("lfOutPrecision", wintypes.BYTE), ("lfClipPrecision", wintypes.BYTE), ("lfQuality", wintypes.BYTE),
            ("lfPitchAndFamily", wintypes.BYTE), ("lfFaceName", wintypes.WCHAR * 32),
        ]

    proc = ctypes.WINFUNCTYPE(ctypes.c_int, ctypes.POINTER(LOGFONTW), ctypes.c_void_p, wintypes.DWORD, wintypes.LPARAM)
    names: set[str] = set()

    def collect(lf, _tm, _ft, _lp):
        names.add(lf.contents.lfFaceName)
        return 1

    user32, gdi32 = ctypes.windll.user32, ctypes.windll.gdi32
    user32.GetDC.restype = wintypes.HDC
    hdc = user32.GetDC(None)
    lf = LOGFONTW()
    lf.lfCharSet = 1  # DEFAULT_CHARSET（すべての文字セット）
    gdi32.EnumFontFamiliesExW(hdc, ctypes.byref(lf), proc(collect), 0, 0)
    user32.ReleaseDC(None, hdc)
    return {n for n in names if not n.startswith("@")}  # @ 付きは縦書き用の別名


def fclist_families() -> set[str]:
    try:
        r = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True, check=True)
    except FileNotFoundError:
        sys.exit("fc-list がありません（fontconfig を入れてください）。")
    return {f.strip() for line in r.stdout.splitlines() for f in line.split(",") if f.strip()}


def main():
    utf8_console()  # --help の日本語が cp932 で化けないよう、先に設定する
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pattern", nargs="?", help="絞り込みの正規表現")
    a = ap.parse_args()
    names = windows_families() if sys.platform == "win32" else fclist_families()
    for n in sorted(names, key=str.casefold):
        if not a.pattern or re.search(a.pattern, n, re.I):
            print(n)


if __name__ == "__main__":
    main()
