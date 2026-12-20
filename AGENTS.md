# replicate-docs プロジェクト

## このプロジェクトについて

PDF やスキャン画像（jpg・png）の文書を、見た目そのままに ODT または docx として再現する Claude Code プラグインを開発している。
プラグインに入っているのは、スキル `replicate-docs` の 1 つだけ。

- 使い方と必要なものは [README.md](README.md)。
- Claude が従う手順は [skills/replicate-docs/SKILL.md](skills/replicate-docs/SKILL.md)。

## ディレクトリ構成

```text
README.md                       プラグインの説明（人向け）
LICENSE                         ライセンス（MIT）
AGENTS.md                       開発の決まり（このファイル）
.claude-plugin/plugin.json      プラグインの定義（Claude Code。name: replicate-docs）
.codex-plugin/plugin.json       プラグインの定義（Codex）
.antigravity-plugin/plugin.json プラグインの定義（Antigravity）
skills/replicate-docs/
├── SKILL.md                    スキルの手順（Claude 向け）
├── references/                 実行環境で違う情報（必要なものだけ読ませる）
│   ├── env-windows.md          Windows 固有（フォントの名前、文字化け）
│   ├── env-linux.md            Linux・macOS 固有（fc-list、フォントの入れ方）
│   ├── pdf-soffice.md          soffice で PDF にする
│   └── pdf-word.md             Word で PDF にする
└── scripts/
    ├── pdf2png.py              PDF をページごとの PNG にする
    ├── grid.py                 画像に方眼を重ねる（寸法を測る）
    ├── compare.py              原本と再現の同じ範囲を縦に並べた画像を作る
    ├── fonts.py                PDF が使っているフォント名を表示する
    ├── fontlist.py             この PC で使えるフォント名を表示する
    ├── frames.py               ODT・docx に残った枠・図形の数を数える
    ├── measure.py              行の位置と表の罫線の y を数値で取り、原本と再現を比べる
    ├── word2pdf.py             Word で ODT・docx を PDF にする（Windows）
    ├── odt_form_example.py     ODT を直接組み立てる再現スクリプトの例
    └── docx_form_example.py    docx を直接組み立てる再現スクリプトの例
.data/                          試しに使う文書（git の管理外）
```

- `.data/` は、スキルを試すための実データ置き場。コミットしない。一回限りの再現スクリプトもここに置く。
- `.claude/skills/replicate-docs` は、スキルを手元で読み込ませるための自分自身へのリンク（git の管理外）。

## 開発の決まり

### プラグインの定義

- プラグインの定義は、ツールごとに別のフォルダに置く。スキル本体（`skills/`）は 3 つで共通。
  - ルートに `plugin.json` は置かない。Antigravity が複数ツールのリポジトリでルートの `plugin.json` を無視するため。
  - marketplace は別のリポジトリで管理する。このリポジトリには置かない。
  - `version`・`description` などは 3 つの `plugin.json` で同じ値にする。変えるときは 3 つとも直す。

### スクリプト

- 実行は `uv run <スクリプト>` で行う。依存は各スクリプトの先頭に PEP 723 の inline metadata で書く。依存は pip で入るものに限る。
- スキルは単独で完結させる。ほかのスキルやプロジェクトのスクリプトに頼らない。
- 外部コマンドは使わない。例外は次の 3 つ。
  - LibreOffice（`soffice`。ODT・docx から確認用 PDF を作る）
  - Microsoft Word（`word2pdf.py` が pywin32 で操作する。Windows で `soffice` がないときの代わり）
  - フォントの確認に使う `fc-list`（`fontlist.py` が Windows 以外で呼ぶ）
- `odt_form_example.py` は、標準ライブラリだけで `content.xml`・`styles.xml` を書いて zip にする。`docx_form_example.py` も、標準ライブラリだけで `document.xml`・`styles.xml` などを書いて zip にする。新しい再現スクリプトも、この方式に従う。
- 日本語を表示するスクリプトは、先頭で標準出力を UTF-8 にする（`sys.stdout.reconfigure(encoding="utf-8")`）。Windows のコンソールは cp932 で、そのままだと文字化けする。
- ファイルの改行は LF にする。Windows で Python が書き戻すと CRLF になるので、`newline=""` で開くか、バイト列で書く。

### スクリプトのコマンド

#### `pdf2png.py`

PDF をページごとの PNG にする。

```bash
uv run skills/replicate-docs/scripts/pdf2png.py <原本>.pdf -o <出力先> --dpi 110
```

- `-o, --outdir DIR`：出力先。なければ作る。
- `--dpi DPI`：解像度。既定は 200。読むだけなら 110、寸法を測るなら 200、文字の欠けを見るなら 250 前後。
- `--prefix PREFIX`：ファイル名の頭。既定は `page`（`page-1.png`）。
- `--pages N [N ...]`：書き出すページ（1 始まり）。省くとすべて。
- `--sheet`：全ページを並べた `<prefix>-sheet.png` も作る。
- `--info`：ページ数を表示するだけ。

#### `grid.py`

画像に方眼を重ね、画素の座標を読み取れるようにする。

```bash
uv run skills/replicate-docs/scripts/grid.py <画像.png> --step 50 [-o <出力.png>]
```

- `--step N`：方眼の間隔（画素）。既定は 100。
- `-o`：出力先。省くと一時フォルダに `<画像名>_grid.png` を作る。

#### `compare.py`

原本の画像と再現した画像の同じ範囲を切り出し、縦に並べる（上が原本、下が再現）。

```bash
uv run skills/replicate-docs/scripts/compare.py <原本.png> <再現.png> -o <出力.png> --box 左 上 右 下
```

- `--box L T R B`：原本の画素で指定する。省くと全体。

#### `fonts.py`

PDF が使っているフォント名をページごとに表示する。スキャンした PDF は文字がないので何も出ない。

```bash
uv run skills/replicate-docs/scripts/fonts.py <原本>.pdf
```

#### `fontlist.py`

この PC で使えるフォント名を表示する。Windows は GDI、それ以外は `fc-list` を使う。

```bash
uv run skills/replicate-docs/scripts/fontlist.py [<正規表現>]
```

- 例：`fontlist.py 明朝|Mincho|Noto`。大文字小文字は区別しない。
- Windows では、名前が日本語（`ＭＳ 明朝`）で出ることがある。Word は日本語名も英語名（`MS Mincho`）も受け付ける。

#### `measure.py`

画像から、行の位置（y・左端・右端）と表の横罫線の y を数値で取る。原本と再現を並べて、ずれも出す。

```bash
uv run skills/replicate-docs/scripts/measure.py <原本.png> [<再現.png>] [--x 左 右]
uv run skills/replicate-docs/scripts/measure.py <原本.png> [<再現.png>] --rules 左 右
```

- `--x L R`：行を調べる x の範囲。スキャンの縁のノイズを除くときに使う。
- `--rules L R`：この x の範囲で、横幅の半分以上が濃い行を横罫線とみなす。表の中の、文字がない列を選ぶ。
- `--dpi DPI`：ずれを mm でも出す（既定 110）。`--thr`：「濃い」とみなす明るさ（既定 150）。`--tol`：原本と再現の行を組にする y の許容差。
- 表の罫線は、行の取り方では 1 つの帯にまとまる。表の中は `--rules` で見る。

#### `frames.py`

ODT・docx に残っているレイアウト枠・図形・画像の数を数える。0 が望ましい。

```bash
uv run skills/replicate-docs/scripts/frames.py <ファイル>.odt
```

- docx は `w:framePr`・`w:drawing`・`w:pict`・`w:txbxContent` を数える。

#### `word2pdf.py`

Microsoft Word で ODT・docx を PDF にする（`soffice` の代わり）。Windows と Word が要る。

```bash
uv run skills/replicate-docs/scripts/word2pdf.py <ファイル>.docx -o <出力>.pdf
```

- ページ数を表示する。Word は画面に出さず、終わったら閉じる。

#### `odt_form_example.py`

再現スクリプトの例（学校の配布書式）。内容と寸法を差し替えて使う。

```bash
uv run skills/replicate-docs/scripts/odt_form_example.py <出力.odt> [--font "Noto Serif CJK JP"] [--heading-font "Noto Sans CJK JP"]
```

- `--font`：本文と表のフォント。
- `--heading-font`：見出し・太字の行のフォント。省くと `--font` と同じ。

#### `docx_form_example.py`

再現スクリプトの例（`odt_form_example.py` と同じ文書を docx にしたもの）。内容と寸法を差し替えて使う。

```bash
uv run skills/replicate-docs/scripts/docx_form_example.py <出力.docx> [--font "MS Mincho"] [--heading-font "MS Gothic"]
```

- `--font`：本文と表のフォント。既定は `MS Mincho`。
- `--heading-font`：提出期限・ページ番号（太字の行）のフォント。省くと `--font` と同じ。

### 変更したら確かめること

- スクリプトや SKILL.md の手順を変えたら、`.data/` の文書で実際に再現し、PDF にして原本と見比べる（SKILL.md の手順 6）。ODT・docx の両方を確かめる。`soffice` がない環境では、`word2pdf.py` を使う。
- 見つかった問題と対処は、SKILL.md の「起きた問題と対処」に追記する。

### 文書の書き方

- SKILL.md と README は日本語で、短い文で書く。
- SKILL.md には、特定の文書名やファイル名を書かない。パスは `<スキルのディレクトリ>` のように書く。
- 手順を変えたら、SKILL.md とルートの README をそろえる。
- 実行環境（OS、PDF にする道具）で違う情報は、SKILL.md に書かず、`skills/replicate-docs/references/` の該当ファイルに書く。SKILL.md は、どのファイルをいつ読むかだけを持つ（読み込みを減らすため）。
- `references/` のファイルは、SKILL.md から 1 段で読める所に置く。ファイルの中から、さらに別のファイルを読ませない。
- 形式（ODT・docx）で違う情報は、環境に関係なく必要なので、SKILL.md に置く。
