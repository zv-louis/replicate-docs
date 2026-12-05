# Word で PDF にする

SKILL.md の手順 6 で、PDF にする道具が Microsoft Word のとき（Windows で `soffice` がないとき）に読む。

```bash
uv run <スキルのディレクトリ>/scripts/word2pdf.py <ファイル>.docx -o <出力先>/<ファイル>.pdf
```

- 要るもの：Windows と Microsoft Word。pywin32 は `uv run` が入れる。
- ODT・docx のどちらも開ける。ページ数を表示する。
- Word は画面に出さず、PDF にしたら閉じる。
- Word を起動できないときは、そう表示して止まる。ユーザーに伝える。

## 注意

- ODT を Word で開くと、LibreOffice 向けに合わせた寸法では、ページ数や折り返しが変わる（例のスクリプトの ODT は、Word では 2 ページになった）。ユーザーが LibreOffice で開く ODT は、Word の結果に合わせて直さない。
- docx を Word で開いたときの問題（互換モード、行の高さ、字間）は、SKILL.md の「起きた問題と対処」の「docx」の行を見る。
