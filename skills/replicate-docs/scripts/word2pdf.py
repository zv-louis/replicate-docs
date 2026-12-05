# /// script
# requires-python = ">=3.12"
# dependencies = ["pywin32; sys_platform == 'win32'"]
# ///
"""Microsoft Word で docx・odt を PDF にする（soffice の代わり。Windows と Word が要る）。

使い方:
  uv run word2pdf.py <ファイル>.docx -o <出力>.pdf
ページ数を表示する。Word は画面に出さず、終わったら閉じる。
"""
import argparse
import sys
from pathlib import Path


def utf8_console():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")


def main():
    utf8_console()  # --help の日本語が cp932 で化けないよう、先に設定する
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("-o", "--output", required=True, help="出力する PDF（出力先がなければ作る）")
    a = ap.parse_args()

    if sys.platform != "win32":
        sys.exit("このスクリプトは Windows 専用です。Linux・macOS では soffice を使ってください。")
    import pywintypes
    import win32com.client

    src = Path(a.src).resolve()
    out = Path(a.output).resolve()
    if not src.is_file():
        sys.exit(f"ファイルがありません: {src}")
    out.parent.mkdir(parents=True, exist_ok=True)

    try:
        word = win32com.client.DispatchEx("Word.Application")
    except pywintypes.com_error:
        sys.exit("Microsoft Word を起動できません。Word が入っているか確かめてください。")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        doc = word.Documents.Open(str(src), ReadOnly=True, AddToRecentFiles=False)
        try:
            print(f"ページ数: {doc.ComputeStatistics(2)}")  # wdStatisticPages
            doc.ExportAsFixedFormat(str(out), 17)  # wdExportFormatPDF
        finally:
            doc.Close(False)
    finally:
        word.Quit()
    print(f"保存しました: {out}")


if __name__ == "__main__":
    main()
