# `soffice` で PDF にする

SKILL.md の手順 6 で、PDF にする道具が `soffice`（LibreOffice）のときに読む。

```bash
soffice -env:UserInstallation=file://<一時フォルダ> --headless --convert-to pdf --outdir <出力先> <ファイル>.odt
```

- ODT・docx のどちらも変換できる。
- `-env:UserInstallation` は、起動中の LibreOffice と設定が重ならないようにするために付ける。
- docx の変換は、開発では確かめていない（Word でしか試していない）。結果がおかしいときは、ユーザーに伝える。

## 起きた問題と対処

| 問題 | 原因 | 対処 |
| --- | --- | --- |
| 「source file could not be loaded」と言う | `content.xml` に同じ属性が 2 回ある（`fo:margin-right` など） | Python の `xml.dom.minidom.parse` で構文を確かめる。スタイルの属性は、引数で上書きできる形にして重複させない |
