# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow", "numpy"]
# ///
"""画像から行の位置（y・左端・右端）と、表の横罫線の y を数値で取る。原本と再現を並べて、ずれも出す。

使い方:
  uv run measure.py <原本.png> [<再現.png>]                 行ごとの y と左端・右端（本文の位置を比べる）
  uv run measure.py <原本.png> [<再現.png>] --rules 135 300  横罫線の y と行の高さ（表の高さを比べる）
座標は画素。--dpi を合わせると、ずれを mm でも出す（既定 110）。
  --x 左 右      調べる x の範囲（スキャンの縁のノイズを除くときに使う）
  --rules 左 右  この x の範囲で、横幅の半分以上が濃い行を、横罫線とみなす。表の中の、文字の入らない列を選ぶ。
                 範囲は狭いほうがよい（スキャンが傾いていると、広い範囲では罫線がにじむ）。
"""
import argparse
import statistics
import sys

import numpy as np
from PIL import Image


def utf8_console():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")


def dark(path, thr, x_range):
    a = np.array(Image.open(path).convert("L")) < thr
    if x_range:
        a[:, : x_range[0]] = False
        a[:, x_range[1] :] = False
    return a


def line_bands(a, dpi):
    """濃い画素のある行の連なり（= 1 行の文字）を、(y0, y1, x0, x1) で返す。"""
    minrow = max(2, round(3 * dpi / 110))
    minh = round(6 * dpi / 110)
    rows = a.sum(1)
    out, start = [], None
    for y, v in enumerate(np.append(rows, 0)):
        if v >= minrow and start is None:
            start = y
        elif v < minrow and start is not None:
            if y - start >= minh:
                xs = np.where(a[start:y].any(0))[0]
                out.append((start, y, int(xs[0]), int(xs[-1])))
            start = None
    return out


def rule_ys(a, x_range, frac=0.55):
    """横罫線の y（中心）を返す。"""
    seg = a[:, x_range[0] : x_range[1]]
    ys = [y for y, f in enumerate(seg.mean(1)) if f > frac]
    groups = []
    for y in ys:
        if groups and y - groups[-1][-1] <= 2:
            groups[-1].append(y)
        else:
            groups.append([y])
    return [sum(g) / len(g) for g in groups]


def pair(orig, rep, key, tol):
    """y の近いものどうしを組にする。組にならないものは、片方だけ出す。"""
    out, i, j = [], 0, 0
    while i < len(orig) or j < len(rep):
        if i < len(orig) and j < len(rep):
            d = key(rep[j]) - key(orig[i])
            if abs(d) <= tol:
                out.append((orig[i], rep[j])); i += 1; j += 1
            elif d < 0:
                out.append((None, rep[j])); j += 1
            else:
                out.append((orig[i], None)); i += 1
        elif i < len(orig):
            out.append((orig[i], None)); i += 1
        else:
            out.append((None, rep[j])); j += 1
    return out


def fmt_band(b):
    return f"y{b[0]:4d}-{b[1]:4d} x{b[2]:4d}-{b[3]:4d}" if b else " " * 22


def report_lines(o, r, dpi, tol):
    mm = 25.4 / dpi
    if r is None:
        for n, b in enumerate(o):
            print(f"{n:3d} {fmt_band(b)}")
        return
    print(f"{'':3s} {'原本':22s} | {'再現':22s} | Δy(px)  Δ左  Δ右")
    dys, dls, drs = [], [], []
    for n, (b, c) in enumerate(pair(o, r, lambda t: (t[0] + t[1]) / 2, tol)):
        tail = ""
        if b and c:
            dy = (c[0] + c[1]) / 2 - (b[0] + b[1]) / 2
            dl, dr = c[2] - b[2], c[3] - b[3]
            dys.append(dy); dls.append(dl); drs.append(dr)
            tail = f"{dy:+6.1f} {dl:+5d} {dr:+5d}"
        else:
            tail = "  （片方にしかない行）"
        print(f"{n:3d} {fmt_band(b)} | {fmt_band(c)} | {tail}")
    if dys:
        print(f"\nずれの中央値  y: {statistics.median(dys):+.1f}px（{statistics.median(dys) * mm:+.2f}mm）"
              f"  左端: {statistics.median(dls):+.1f}px  右端: {statistics.median(drs):+.1f}px")
        print(f"（Δy は行の中心の差。下の行ほど差が広がるなら、行送りが違う。{round(1 / mm)}px ≒ 1mm）")


def report_rules(o, r, dpi, tol):
    mm = 25.4 / dpi

    def heights(v):
        return [b - a for a, b in zip(v, v[1:])]

    if r is None:
        print("罫線の y :", [round(v, 1) for v in o])
        print("間隔(px) :", [round(v, 1) for v in heights(o)])
        print("間隔(mm) :", [round(v * mm, 1) for v in heights(o)])
        return
    print(f"{'':3s} {'原本 y':>8s} | {'再現 y':>8s} | Δy(px)  Δy(mm)")
    ds = []
    for n, (b, c) in enumerate(pair(o, r, lambda t: t, tol)):
        if b is not None and c is not None:
            ds.append(c - b)
            print(f"{n:3d} {b:8.1f} | {c:8.1f} | {c - b:+6.1f} {(c - b) * mm:+7.2f}")
        else:
            print(f"{n:3d} {b if b is not None else '':>8} | {c if c is not None else '':>8} |  （片方にしかない罫線）")
    print("\n間隔(px) 原本:", [round(v, 1) for v in heights(o)])
    print("間隔(px) 再現:", [round(v, 1) for v in heights(r)])
    if ds:
        print(f"ずれの中央値: {statistics.median(ds):+.1f}px（{statistics.median(ds) * mm:+.2f}mm）")


def main():
    utf8_console()  # --help の日本語が cp932 で化けないよう、先に設定する
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("original")
    ap.add_argument("replica", nargs="?")
    ap.add_argument("--rules", type=int, nargs=2, metavar=("L", "R"), help="横罫線を調べる x の範囲")
    ap.add_argument("--x", type=int, nargs=2, metavar=("L", "R"), help="行を調べる x の範囲")
    ap.add_argument("--thr", type=int, default=150, help="これより暗い画素を「濃い」とみなす（0〜255。既定 150）")
    ap.add_argument("--dpi", type=int, default=110)
    ap.add_argument("--tol", type=int, help="原本と再現の行を組にする y の許容差（画素）。既定は 12×dpi/110（行の間隔の半分より小さくする）")
    a = ap.parse_args()

    tol = a.tol or round(12 * a.dpi / 110)
    images = [p for p in (a.original, a.replica) if p]
    if a.rules:
        res = [rule_ys(dark(p, a.thr, None), a.rules) for p in images]
        report_rules(res[0], res[1] if a.replica else None, a.dpi, tol)
    else:
        res = [line_bands(dark(p, a.thr, a.x), a.dpi) for p in images]
        report_lines(res[0], res[1] if a.replica else None, a.dpi, tol)


if __name__ == "__main__":
    main()
