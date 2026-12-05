# Linux・macOS 固有の情報

OS が Linux か macOS のときに読む。macOS は、動作を確かめていない。

## フォントを調べる

- `fontlist.py` は `fc-list`（fontconfig）を呼ぶ。`fc-list` がなければ、そう表示して止まる。
- 手で調べるなら、`fc-list :lang=ja family | sort -u`。`head` で切らない（Noto Serif CJK JP を見落とした）。

## 近いフォントの候補

| 原本 | 候補（上から順に試す） |
| --- | --- |
| 明朝体 | MS 明朝、IPAex 明朝、Noto Serif CJK JP |
| ゴシック体 | MS ゴシック、IPAex ゴシック、Noto Sans CJK JP |

IPAex 明朝には太字がなく、擬似的になる。太字が要る所は、Bold のあるフォントにする。

## フォントを入れる

sudo が使えないときは、フォントを `~/.local/share/fonts/` に置いて `fc-cache -f` する。
