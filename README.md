# replicate-docs

PDF やスキャン画像の文書を、見た目そのままに odt または docx として再現する Agent Skillです。

- [replicate-docs](#replicate-docs)
  - [1. 概要](#1-概要)
  - [2. 機能](#2-機能)
  - [3. 実行環境](#3-実行環境)
  - [4. インストール](#4-インストール)
    - [4-1. npx skills（推奨）](#4-1-npx-skills推奨)
    - [4-2. npx openskills](#4-2-npx-openskills)
    - [4-3. Claude にプラグインとしてインストールする](#4-3-claude-にプラグインとしてインストールする)
    - [4-4. Codex にプラグインとしてインストールする](#4-4-codex-にプラグインとしてインストールする)
    - [4-5. Antigravity にプラグインとしてインストールする](#4-5-antigravity-にプラグインとしてインストールする)
    - [4-6. 手元のディレクトリから読み込む](#4-6-手元のディレクトリから読み込む)
  - [5. 使い方](#5-使い方)
    - [5-1. スキルを使う](#5-1-スキルを使う)
    - [5-2. 作業の流れ](#5-2-作業の流れ)
  - [6. ライセンス](#6-ライセンス)

## 1. 概要

replicate-docs は、PDF や画像（jpg・png）の文書を読み取り、位置・罫線・字下げまで原本に寄せた odt(OpenOffice Document形式) または docx(Microsoft Word形式) を作る Agent Skill です。
文字の書き起こしではなく、見た目の再現が目的です。
「Word」「docx」と頼めば docx、指定がなければ odt を作ります。

プラグインとしての定義は、Claude Code・Codex・Antigravity の各形式を、それぞれ別のフォルダに置いてあります（`.claude-plugin/`、`.codex-plugin/`、`.antigravity-plugin/`）。  
スキル本体（`skills/`）は 3 つで共通です。
マーケットプレイスは別のリポジトリで管理しています。Claude Code と Codex は、マーケットプレイスからプラグインとしてインストールすることができます。（[4-3](#4-3-claude-にプラグインとしてインストールする)、[4-4](#4-4-codex-にプラグインとしてインストールする)）。Antigravity は、リポジトリから直接インストールすることができます（[4-5](#4-5-antigravity-にプラグインとしてインストールする)）。

## 2. 機能

- ページ画像から、用紙の向き・余白・揃え・字下げ・表の列幅や罫線を読み取ります。
- 段落、表、インデントを使って ODT・docx を組み立てます。レイアウト枠は、ほかで代えられないときだけ使います。
- PDF をページ画像にし、方眼を重ねて寸法を測ります（`pdf2png.py`、`grid.py`）。
- 原本のフォントを調べ、この PC で使える近いフォントを選びます（`fonts.py`、`fontlist.py`）。
- ODT・docx を PDF にして、原本と並べて見比べます（`word2pdf.py`、`compare.py`）。
- 行の位置や表の罫線の位置を数値で取り、原本とのずれを出します（`measure.py`）。
- 枠や図形が残っていないかを数えます（`frames.py`）。

## 3. 実行環境

Skillが利用するpython環境のパッケージ管理に [uv](https://docs.astral.sh/uv/) を使っていますので、事前に [uv](https://docs.astral.sh/uv/) のインストールを行ってください。  

> [!NOTE]
> uv のインストール方法については [公式サイト](https://docs.astral.sh/uv/getting-started/installation/) を参照してください。  

あとは Agent が自動的に uv を利用して必要と判断したスクリプトを実行しますので、uv がインストールされていれば実行環境の準備はほぼ完了です。  

| もの | 用途 | 必須か |
| --- | --- | --- |
| uv | スクリプトの実行 | 必須 |
| 日本語フォント | 文書の再現（Noto Serif CJK JP、Noto Sans CJK JP、MS 明朝など） | 必須 |
| LibreOffice（`soffice`） | ODT・docx から確認用 PDF を作る | 推奨（`soffice` か Word のどちらか） |
| Microsoft Word | 同上（`word2pdf.py` が Word を操作する） | Windows で `soffice` がないときに推奨 |
| `fc-list`（fontconfig） | インストール済みフォントの確認 | Linux・macOS で必要（Windows は不要） |

OS ごとの違いは次のとおりです。

| やること | Linux | Windows | macOS |
| --- | --- | --- | --- |
| ODT・docx の作成 | 追加の準備は不要 | 追加の準備は不要 | 追加の準備は不要 |
| 確認用 PDF の作成 | LibreOffice | LibreOffice または Word | LibreOffice |
| フォントの確認 | `fc-list` | Windows の API（追加の準備は不要） | `fc-list` |

確認用 PDF があると、Agent が原本とのずれを自動で見つけて直せます。
LibreOffice も Word もない環境では、ODT・docx は作れますが、見た目の確認はユーザーが目で行います。

フォントの一覧は、次のコマンドで確認できます。

```bash
uv run skills/replicate-docs/scripts/fontlist.py [<正規表現>]
```

## 4. インストール

### 4-1. npx skills（推奨）

[skills](https://github.com/vercel-labs/skills) を使う方法です。Node.js が必要です。

```bash
# プロジェクトに入れる
npx skills add zv-louis/replicate-docs

# 全プロジェクトで使えるように入れる
npx skills add zv-louis/replicate-docs --global

# Claude Code 向けに入れる
npx skills add zv-louis/replicate-docs --agent claude-code
```

呼び出しは `/replicate-docs` です。

### 4-2. npx openskills

Claude Code 形式のスキルを、ほかのエージェントでも使えるようにするツールです。

```bash
npx openskills install zv-louis/replicate-docs
npx openskills install zv-louis/replicate-docs --global
```

- `--universal`：複数のエージェントで共通の置き場所に入れます。
- `sync`：`AGENTS.md` にスキルの一覧を書き出します。
- `list`、`update`：入れたスキルの確認と更新です。

### 4-3. Claude にプラグインとしてインストールする

[zv-plugin-marketplace](https://github.com/zv-louis/zv-plugin-marketplace) から、Claude Code にインストールします。Claude Code の中で、次の 2 行を実行します。

```text
/plugin marketplace add zv-louis/zv-plugin-marketplace
/plugin install replicate-docs@zv-plugins
```

マーケットプレイスを追加済みなら、2 行目だけで済みます。

### 4-4. Codex にプラグインとしてインストールする

同じ [zv-plugin-marketplace](https://github.com/zv-louis/zv-plugin-marketplace) から、Codex にもインストールできます。
ターミナルで、次のコマンドを実行してください。

```bash
codex plugin marketplace add zv-louis/zv-plugin-marketplace
codex plugin add replicate-docs@zv-plugins
```

- マーケットプレイスを追加済みなら、2 行目だけで済みます。
- 確認は `codex plugin list`、削除は `codex plugin remove replicate-docs` です。
- マーケットプレイスの更新は `codex plugin marketplace upgrade` です。

インストール後は、Codex CLI または IDE 拡張で新しいセッションを開き、入力欄に次のように入力します。

```text
$replicate-docs:replicate-docs この PDF を ODT で再現して
```

`$` を入力して、候補からスキルを選ぶこともできます。

### 4-5. Antigravity にプラグインとしてインストールする

Antigravity CLI（`agy`）で、GitHub リポジトリまたは手元のディレクトリからインストールできます。

```bash
# GitHub リポジトリから直接インストールする
agy plugin install https://github.com/zv-louis/replicate-docs

# 手元に clone したディレクトリからインストールする
agy plugin install <このプロジェクトのパス>
```

- 確認は `agy plugin list`、有効化・無効化は `agy plugin enable replicate-docs` / `agy plugin disable replicate-docs`、削除は `agy plugin uninstall replicate-docs` です。
- インストール後は、Antigravity App（**Customizations** / **Plugins**）と CLI の両方で同じプラグインとして管理できます。
- ローカルでプラグインの構成を検証するには、`agy plugin validate <このプロジェクトのパス>` を使います。

### 4-6. 手元のディレクトリから読み込む

開発中のプラグインを試すときは、このプロジェクトのディレクトリを指定して、Claude Code を起動します。

```bash
claude --plugin-dir <このプロジェクトのパス>
```

## 5. 使い方

### 5-1. スキルを使う

再現したい PDF や画像を置いたディレクトリで、Claude Code・Codex・Antigravity などに依頼します。

```text
この PDF を ODT で再現して
この配布物を Word（docx）で作り直して
画像の書式を再現して
```

スキルは、名前を指定して直接呼び出すこともできます。呼び出し名は、入れ方で変わります。

| ツール | インストール方法 | 呼び出し名 |
| --- | --- | --- |
| Claude Code | スキル単体（4-1、4-2） | `/replicate-docs` |
| Claude Code | プラグイン（4-3、4-6） | `/replicate-docs:replicate-docs` |
| Codex | プラグイン（4-4） | `$replicate-docs:replicate-docs` |
| Antigravity | プラグイン（4-5） | `/replicate-docs` |

### 5-2. 作業の流れ

1. **入力の確認**：PDF か画像を確認し、PDF はページ画像にします。
2. **構造の読み取り**：画像から、余白・揃え・字下げ・表・文字の大きさ・フォントと寸法を読み取ります。
3. **ODT・docx の作成**：段落・表・インデントで組み立てます。「Word」「docx」と頼めば docx、指定がなければ ODT です。
4. **見比べ**：PDF にして原本と並べ、ずれを 1 項目ずつ直します。
5. **ユーザーの確認**：位置・文字の大きさ・フォントは、見る人の感覚で判断が分かれるので、ユーザーが確認します。

## 6. ライセンス

このプロジェクトは MIT ライセンスの下で公開されています。
詳しくは [LICENSE](LICENSE) を参照してください。
