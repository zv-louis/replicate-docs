# Windows 固有の情報

OS が Windows のときに読む。

## フォントを調べる

- `fontlist.py` は Windows の GDI で一覧を取る。`fc-list` は要らない。
- 名前が日本語で出ることがある。Word は、日本語名も英語名も受け付ける（どちらで指定しても、PDF には `MS-Mincho` のように出る）。

  | 日本語名 | 英語名 |
  | --- | --- |
  | ＭＳ 明朝 | MS Mincho |
  | ＭＳ ゴシック | MS Gothic |
  | 游明朝 | Yu Mincho |
  | 游ゴシック | Yu Gothic |

- Noto は `Noto Serif JP`・`Noto Sans JP` という名前（Linux 版の `Noto Serif CJK JP` とは違う）。

## 近いフォントの候補

| 原本 | 候補（上から順に試す） |
| --- | --- |
| 明朝体 | MS 明朝、游明朝、BIZ UD 明朝、Noto Serif JP |
| ゴシック体 | MS ゴシック、游ゴシック、BIZ UD ゴシック、Noto Sans JP |

MS 明朝・MS ゴシックには太字がなく、擬似的になる。太字が要る所は、Bold のあるフォントにする。

## 実行するとき

- 日本語が文字化けする：コンソールの文字コードが cp932 で、標準出力がそのままだと化ける。スクリプトの先頭で `sys.stdout.reconfigure(encoding="utf-8")` する。このスキルのスクリプトは、すべて入れてある。新しく足すスクリプトにも入れる。
- `python` でスクリプトを実行しても動かないことがある（開発機では、何も実行されなかった）。実行は、必ず `uv run` で行う。
