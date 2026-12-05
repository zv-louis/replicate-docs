# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
# 再現スクリプトの例（学校の配布書式）。内容と寸法を差し替えて使う（標準ライブラリだけで動く）。
# 使い方: uv run odt_form_example.py <出力.odt> [--font "Noto Sans CJK JP"] [--heading-font "Noto Sans CJK JP"]
# フォントは原本に合わせて選ぶ（明朝体なら Noto Serif CJK JP、ゴシック体なら Noto Sans CJK JP）。
# --font は本文と表、--heading-font はタイトル・提出期限・ページ番号（省くと --font と同じ）。
import argparse, zipfile
from xml.sax.saxutils import escape as E

_ap = argparse.ArgumentParser()
_ap.add_argument("output")
_ap.add_argument("--font", default="Noto Serif CJK JP", help="本文のフォント名（fc-list で確かめる）")
_ap.add_argument("--heading-font", help="見出し・太字の行のフォント名（省くと --font と同じ）")
_args = _ap.parse_args()
FONT = _args.font
HFONT = _args.heading_font or FONT
FACES = "".join(f'<style:font-face style:name="{f}" svg:font-family="&apos;{f}&apos;"/>' for f in dict.fromkeys([FONT, HFONT]))
out = _args.output
NS = ('xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
 'xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" '
 'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
 'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
 'xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" '
 'xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0" office:version="1.3"')

def pstyle(name, align="start", ml=0, fi=0, mt=0, mb=0, bold=False, extra="", size=10.5, mr=0, lh="5.4mm", font=None):
    t = (f'<style:style style:name="{name}" style:family="paragraph"><style:paragraph-properties '
         f'fo:text-align="{align}" fo:margin-left="{ml}mm" fo:margin-right="{mr}mm" fo:text-indent="{fi}mm" '
         f'fo:margin-top="{mt}mm" fo:margin-bottom="{mb}mm" fo:line-height="{lh}" {extra}/>'
         f'<style:text-properties fo:font-size="{size}pt" style:font-size-asian="{size}pt" '
         f'{"fo:font-weight=\"bold\"" if bold else ""} '
         f'{f"style:font-name=\"{font}\" style:font-name-asian=\"{font}\"" if font else ""}/></style:style>')
    return t

styles = []
CH = 3.70  # 11pt 全角 1 字 (mm)
styles += [
 pstyle("Date", "end"),
 pstyle("Addr"),
 pstyle("Inst", ml=129.5),
 pstyle("Inst2", "end"),
 pstyle("Title", "center", mt=1, mb=1, size=14, lh="7.2mm", font=HFONT),
 pstyle("B0", ml=3.6, fi=CH),                    # 段落頭 1 字下げ
 pstyle("B1", ml=3.6+CH),                         # 〇見出し行
 pstyle("Bul", ml=3.6+CH*2, fi=-CH),              # ・ 箇条（ぶら下げ 1 字）
 pstyle("Arr", ml=3.6+CH*3, fi=-CH),              # → 箇条
 pstyle("Arr2", ml=3.6+CH*5, fi=-CH*2),           # → 2 行目以降 2 字ぶら下げ
 pstyle("Lbl", ml=5.5, mt=1.5),
 pstyle("Lbl2", ml=3.6, mt=2.5),
 pstyle("TH", "center"),
 pstyle("THs", "center", size=9, lh="4.7mm"),
 pstyle("TC", "center"),
 pstyle("TR", "end", mr=4),
 pstyle("TR2", "end", mr=3),
 pstyle("Sig1", ml=73, mt=4,
        extra='fo:border-bottom="0.35mm solid #000000" fo:padding-bottom="0.3mm"'),
 pstyle("Sig2", ml=100, mt=2.5,
        extra='fo:border-bottom="0.35mm solid #000000" fo:padding-bottom="0.3mm"'),
 pstyle("Due", "center", mt=2, bold=True, font=HFONT),
 pstyle("Foot", "center", bold=True, font=HFONT),
]
# 表のスタイル
LN = "0.35mm solid #000000"
def cell(name, l=1, r=1, t=1, b=1, va="middle"):
    f = lambda on: LN if on else "none"
    return (f'<style:style style:name="{name}" style:family="table-cell"><style:table-cell-properties '
            f'fo:border-left="{f(l)}" fo:border-right="{f(r)}" fo:border-top="{f(t)}" fo:border-bottom="{f(b)}" '
            f'fo:padding="0.4mm" style:vertical-align="{va}"/></style:style>')
def table(name, w):
    return (f'<style:style style:name="{name}" style:family="table"><style:table-properties '
            f'style:width="{w}mm" table:border-model="collapsing" table:align="left" fo:margin-top="0mm" fo:margin-bottom="0mm" '
            f'style:may-break-between-rows="false"/></style:style>')
def col(name, w):
    return f'<style:style style:name="{name}" style:family="table-column"><style:table-column-properties style:column-width="{w}mm"/></style:style>'
def row(name, h):
    return f'<style:style style:name="{name}" style:family="table-row"><style:table-row-properties style:min-row-height="{h}mm" style:use-optimal-row-height="false"/></style:style>'

W = [13.0, 65.6, 70.2, 22.1]
styles += [table("T1", sum(W)), table("T4", 171.0)]
styles += [col(f"C{i}", w) for i, w in enumerate(W)]
styles += [col("D0", 85.2), col("D1", 85.8)]
styles += [row("RH", 8.5), row("R1", 11), row("R2", 12), row("RH4", 5.6), row("R4", 9.2), row("R3", 11.5)]
styles += [cell("Cf"), cell("Cn", l=0, r=0, t=0, b=0)]
# 表 1 の 2 行目右端：罫線なし。左は隣のセルの罫線が引く

def p(style, text): return f'<text:p text:style-name="{style}">{text}</text:p>'
def tc(style, content, cs="Cf"):
    return f'<table:table-cell table:style-name="{cs}" office:value-type="string">{content}</table:table-cell>'
def tbl(name, rows_xml, cols):
    cd = "".join(f'<table:table-column table:style-name="{c}"/>' for c in cols)
    return f'<table:table table:name="{name}" table:style-name="{"T4" if name=="就職" else "T1"}">{cd}{rows_xml}</table:table>'
def tr(h, cells): return f'<table:table-row table:style-name="{h}">{"".join(cells)}</table:table-row>'

hdr = lambda: tr("RH", [
    tc("", p("THs", "希望<text:line-break/>順位")), tc("", p("TH", "学校名")),
    tc("", p("TH", "学科名")), tc("", p("TH", "推薦希望"))])
SP = "　"
def private(n):
    return tbl("私立高校", hdr() +
      tr("R1", [tc("", p("TC", "")), tc("", p("TR", "高等学校")),
                tc("", p("TR2", f"科（{SP*7}コース）")), tc("", p("TC", "有・無"))]) +
      tr("R2", [tc("", p("TC", "")), tc("", p("TR", "高等学校")),
                tc("", p("TR2", f"科（{SP*7}コース）")), tc("", p("TC", ""), "Cn")]),
      ["C0","C1","C2","C3"])
def national():
    return tbl("国立高専", hdr() +
      tr("R3", [tc("", p("TC", "")), tc("", p("TR", "高等専門学校")),
                tc("", p("TR2", "科")), tc("", p("TC", "有・無"))]), ["C0","C1","C2","C3"])
def prefect():
    return tbl("県立高校", hdr() +
      tr("R1", [tc("", p("TC", "")), tc("", p("TR", "高等学校")),
                tc("", p("TR2", f"科（{SP*3}コース）")), tc("", p("TC", "有・無"))]) +
      tr("R2", [tc("", p("TC", "")), tc("", p("TR", "高等学校")),
                tc("", p("TR2", f"科（{SP*3}コース）")), tc("", p("TC", ""), "Cn")]),
      ["C0","C1","C2","C3"])
job = tbl("就職", tr("RH4", [tc("", p("TC", "県内・県外の希望")), tc("", p("TC", "職　種"))]) +
                  tr("R4", [tc("", p("TC", "")), tc("", p("TC", ""))]), ["D0","D1"])

body = "".join([
 p("Date", "令和８年１１月１３日"),
 p("Addr", "第３学年保護者各位"),
 p("Inst", "高岡市立南星中学校"),
 p("Inst2", "校　　　長　岩田　正弘"),
 p("Inst2", "３学年主任　山本　　剛"),
 p("Title", "第３回進路希望調査について"),
 p("B0", "初冬の候　保護者の皆様にはますますご健勝のこととお喜び申し上げます。"),
 p("B0", "さて、今後の進路指導の一助として、第３回進路希望調査をいたします。ご家庭で話し合われまして、以下の質問に記入し担任にご提出ください。"),
 p("B1", "〇進学希望の場合"),
 p("Bul", "・受検を考えている学校をすべて記入してください。"),
 p("Bul", "・学校名、学科名、コース名を正確に記入してください。"),
 p("Bul", "・「希望順位」の欄には、〈私立高校〉〈国立高専〉〈県立高校〉を通して、希望する順位を１～５の数字で記入してください。"),
 p("Bul", "・推薦による出願を希望する場合、「推薦希望」の「有」に〇をつけてください。"),
 p("Arr", "→推薦による出願は、この希望調査をもとに校内での検討を経て出願を正式に決定します。県立高校、国立高専については、別途『県立高校・国立高専　自己推薦書』を、期限を守って提出してください。"),
 p("Arr", "→県立高校と国立高専は、両方を推薦希望することはできません。"),
 p("Lbl", "〈私立高校〉"), private(1),
 p("Lbl", "〈国立高専〉"), national(),
 p("Lbl", "〈県立高校〉"), prefect(),
 p("Lbl2", "〇就職希望の場合"), job,
 p("Sig1", "３年　　　組　　　番 生徒氏名"),
 p("Sig2", "保護者氏名（自署）"),
 p("Due", "【提出期限：１１月２６日（木）】"),
])

content = f'''<?xml version="1.0" encoding="UTF-8"?>
<office:document-content {NS}><office:font-face-decls>
{FACES}</office:font-face-decls>
<office:automatic-styles>{"".join(styles)}</office:automatic-styles>
<office:body><office:text>{body}</office:text></office:body></office:document-content>'''

stylesxml = f'''<?xml version="1.0" encoding="UTF-8"?>
<office:document-styles {NS}><office:font-face-decls>
{FACES}</office:font-face-decls>
<office:styles><style:default-style style:family="paragraph"><style:paragraph-properties fo:orphans="1" fo:widows="1"/></style:default-style>
<style:style style:name="Standard" style:family="paragraph" style:class="text"><style:text-properties style:font-name="{FONT}" style:font-name-asian="{FONT}" fo:font-size="10.5pt" style:font-size-asian="10.5pt" fo:language="ja" fo:country="JP"/></style:style>
</office:styles>
<office:automatic-styles>
<style:page-layout style:name="pm1"><style:page-layout-properties fo:page-width="210mm" fo:page-height="297mm" fo:margin-top="15mm" fo:margin-bottom="5mm" fo:margin-left="16.6mm" fo:margin-right="18mm"/>
<style:footer-style><style:header-footer-properties fo:min-height="0mm" fo:margin-top="2mm"/></style:footer-style></style:page-layout>
<style:style style:name="FootP" style:family="paragraph" style:parent-style-name="Standard"><style:paragraph-properties fo:text-align="center"/><style:text-properties fo:font-weight="bold" fo:letter-spacing="0.5mm" style:font-name="{HFONT}" style:font-name-asian="{HFONT}"/></style:style>
</office:automatic-styles>
<office:master-styles><style:master-page style:name="Standard" style:page-layout-name="pm1"><style:footer><text:p text:style-name="FootP">13</text:p></style:footer></style:master-page></office:master-styles>
</office:document-styles>'''
# 段落スタイルの親を Standard にするため content 側にも親指定が要る
content = content.replace('style:family="paragraph">', 'style:family="paragraph" style:parent-style-name="Standard">')

manifest = '''<?xml version="1.0" encoding="UTF-8"?>
<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.3">
<manifest:file-entry manifest:full-path="/" manifest:media-type="application/vnd.oasis.opendocument.text"/>
<manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/>
<manifest:file-entry manifest:full-path="styles.xml" manifest:media-type="text/xml"/></manifest:manifest>'''
with zipfile.ZipFile(out, "w") as z:
    z.writestr(zipfile.ZipInfo("mimetype"), "application/vnd.oasis.opendocument.text", compress_type=zipfile.ZIP_STORED)
    for n, d in [("content.xml", content), ("styles.xml", stylesxml), ("META-INF/manifest.xml", manifest)]:
        z.writestr(n, d, compress_type=zipfile.ZIP_DEFLATED)
