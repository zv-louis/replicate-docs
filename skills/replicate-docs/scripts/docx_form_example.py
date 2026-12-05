# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
# 再現スクリプトの例（学校の配布書式、docx 版）。内容と寸法を差し替えて使う（標準ライブラリだけで動く）。
# 使い方: uv run docx_form_example.py <出力.docx> [--font "MS Mincho"] [--heading-font "MS Gothic"]
# （この例の原本は、本文が MS 明朝、提出期限とページ番号が太いゴシック体。）
# フォントは原本に合わせて選ぶ（`uv run fontlist.py` で確かめる）。
# --font は本文と表、--heading-font は提出期限・ページ番号（太字の行。省くと --font と同じ）。
# odt_form_example.py と同じ文書を、同じ寸法で docx にしたもの。
import argparse, zipfile
from xml.sax.saxutils import escape as E

_ap = argparse.ArgumentParser()
_ap.add_argument("output")
_ap.add_argument("--font", default="MS Mincho", help="本文のフォント名（fontlist.py で確かめる）")
_ap.add_argument("--heading-font", help="見出し・太字の行のフォント名（省くと --font と同じ）")
_args = _ap.parse_args()
FONT = _args.font
HFONT = _args.heading_font or FONT
out = _args.output

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')
XML = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'


def tw(mm):  # mm → twip（1/20 pt）
    return round(mm / 25.4 * 1440)


def fonts(f):
    return f'<w:rFonts w:ascii="{f}" w:hAnsi="{f}" w:eastAsia="{f}" w:cs="{f}"/>'


# ---- 段落スタイル（先に決め、本文は名前を呼ぶだけにする） ----
def pstyle(name, align="left", ml=0, fi=0, mt=0, mb=0, bold=False, size=11, mr=0, lh=5.1, font=None, border_bottom=False):
    ind = f'<w:ind w:left="{tw(ml)}" w:right="{tw(mr)}"' + (
        f' w:firstLine="{tw(fi)}"' if fi > 0 else f' w:hanging="{tw(-fi)}"' if fi < 0 else "") + "/>"
    bdr = ('<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="000000"/></w:pBdr>' if border_bottom else "")
    rpr = (fonts(font) if font else "") + ("<w:b/><w:bCs/>" if bold else "") + \
          f'<w:sz w:val="{round(size*2)}"/><w:szCs w:val="{round(size*2)}"/>'
    return (f'<w:style w:type="paragraph" w:customStyle="1" w:styleId="{name}"><w:name w:val="{name}"/><w:basedOn w:val="Normal"/>'
            f'<w:pPr>{bdr}<w:spacing w:before="{tw(mt)}" w:after="{tw(mb)}" w:line="{tw(lh)}" w:lineRule="exact"/>'
            f'{ind}<w:jc w:val="{align}"/></w:pPr><w:rPr>{rpr}</w:rPr></w:style>')


CH = 3.88  # 11pt 全角 1 字 (mm)
LINE = dict(border_bottom=True)
pstyles = [
    pstyle("Date", "right", mr=-0.7),
    pstyle("Addr", ml=3.1),
    pstyle("Inst", ml=128.6),
    pstyle("Inst2", "right", mr=-0.5),
    pstyle("Title", "center", ml=3.6, mb=4.4, size=14),
    pstyle("B0", ml=3.3, fi=3.3, mr=1.5),                  # 段落頭 1 字下げ
    pstyle("B1", ml=6.6),                           # 〇見出し行
    pstyle("Bul", ml=11.3, fi=-CH, mr=1.5),                # ・ 箇条（ぶら下げ 1 字）
    pstyle("Arr", ml=14.05, fi=-CH, mr=1.5),                # → 箇条
    pstyle("Lbl", ml=2.75, mt=2.95),
    pstyle("Lbl2", ml=2.0, mt=2.95),
    pstyle("TH", "center"),
    pstyle("THs", "center", lh=3.9),
    pstyle("TC", "center"),
    pstyle("TCL", "center", mr=10.6),               # 就職の表の見出し：原本は欄の中央からずれている
    pstyle("TCR", "center", ml=9.7),
    pstyle("TR", "right", mr=4.5),
    pstyle("TR2", "right", mr=1.7),
    pstyle("TR3", "right", mr=-0.4),               # 県立高校の表だけ、右端が欄の端に寄っている
    pstyle("Sig1", ml=71.9, mr=1.2, mt=5.0, **LINE),
    pstyle("Sig2", ml=98.7, mr=1.2, mt=1.6, **LINE),
    pstyle("Due", "center", mt=1.6, bold=True, font=HFONT),
    pstyle("Foot", "center", mr=12, bold=True, size=12, font=HFONT),
]

# ---- 表 ----
LN = '<w:{s} w:val="{v}" w:sz="6" w:space="0" w:color="000000"/>'


def p(style, text):
    parts = text.split("\n")  # 改行は \n で書く
    runs = '<w:br/>'.join(f'<w:t xml:space="preserve">{E(t)}</w:t>' for t in parts)
    return f'<w:p><w:pPr><w:pStyle w:val="{style}"/></w:pPr><w:r>{runs}</w:r></w:p>'


def tc(w, content, borderless=False):
    """borderless：4 辺とも nil。上と左は隣のセルの罫線が引く。"""
    b = ('<w:tcBorders>' + "".join(f'<w:{s} w:val="nil"/>' for s in ("top", "left", "bottom", "right")) + '</w:tcBorders>'
         if borderless else "")
    return f'<w:tc><w:tcPr><w:tcW w:w="{tw(w)}" w:type="dxa"/>{b}<w:vAlign w:val="center"/></w:tcPr>{content}</w:tc>'


def tr(h, cells):
    return f'<w:tr><w:trPr><w:cantSplit/><w:trHeight w:val="{tw(h)}" w:hRule="atLeast"/></w:trPr>{"".join(cells)}</w:tr>'


def tbl(widths, rows, ind=0.0):  # ind：表を左へずらす量(mm)
    grid = "".join(f'<w:gridCol w:w="{tw(w)}"/>' for w in widths)
    borders = "".join(LN.format(s=s, v="single") for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
    pad = tw(0.4)  # 左右の余白。上下は 0（Word は行の高さに上下の余白を足すため）
    pr = (f'<w:tblPr><w:tblW w:w="{tw(sum(widths))}" w:type="dxa"/><w:tblInd w:w="{tw(ind)}" w:type="dxa"/>'
          f'<w:tblBorders>{borders}</w:tblBorders><w:tblLayout w:type="fixed"/>'
          f'<w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="{pad}" w:type="dxa"/>'
          f'<w:bottom w:w="0" w:type="dxa"/><w:right w:w="{pad}" w:type="dxa"/></w:tblCellMar></w:tblPr>')
    return f'<w:tbl>{pr}<w:tblGrid>{grid}</w:tblGrid>{"".join(rows)}</w:tbl>'


W = [12.2, 65.8, 70.0, 22.0]
SP = "　"


def hdr():
    return tr(8.3, [tc(W[0], p("THs", "希望\n順位")), tc(W[1], p("TH", "学校名")),
                    tc(W[2], p("TH", "学科名")), tc(W[3], p("TH", "推薦希望"))])


def two_rows(kosu, h1, h2, sty="TR2"):
    # 2 行目の右端は罫線なし（有・無の欄は 1 行目だけ）
    return [tr(h1, [tc(W[0], p("TC", "")), tc(W[1], p("TR", "高等学校")),
                    tc(W[2], p(sty, f"科（{SP*kosu}コース）")), tc(W[3], p("TC", "有・無"))]),
            tr(h2, [tc(W[0], p("TC", "")), tc(W[1], p("TR", "高等学校")),
                    tc(W[2], p(sty, f"科（{SP*kosu}コース）")), tc(W[3], p("TC", ""), borderless=True)])]


private = tbl(W, [hdr(), *two_rows(7, 12.15, 11.85)])
national = tbl(W, [hdr(), tr(12.1, [tc(W[0], p("TC", "")), tc(W[1], p("TR", "高等専門学校")),
                                    tc(W[2], p("TR2", "科")), tc(W[3], p("TC", "有・無"))])])
prefect = tbl(W, [hdr(), *two_rows(4, 12.1, 12.1, "TR3")])
job = tbl([85.2, 84.8], [tr(5.0, [tc(85.2, p("TCL", "県内・県外の希望")), tc(84.8, p("TCR", "職　種"))]),
                         tr(9.9, [tc(85.2, p("TC", "")), tc(84.8, p("TC", ""))])], ind=-0.5)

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
    p("Arr", "→推薦による出願は、この希望調査をもとに校内での検討を経て出願を正式に決定します。\n県立高校、国立高専については、別途『県立高校・国立高専　自己推薦書』を、期限を守って提出してください。"),
    p("Arr", "→県立高校と国立高専は、両方を推薦希望することはできません。"),
    p("Lbl", "〈私立高校〉"), private,
    p("Lbl", "〈国立高専〉"), national,
    p("Lbl", "〈県立高校〉"), prefect,
    p("Lbl2", "〇就職希望の場合"), job,
    p("Sig1", "３年　　　組　　　番 生徒氏名"),
    p("Sig2", "保護者氏名(自署)"),
    p("Due", "【提出期限：１１月２６日（木）】"),
])

# 用紙 A4・余白（上 15 / 下 18 / 左 17.0 / 右 18 mm）・フッターは下端から 6mm
sect = (f'<w:sectPr><w:footerReference w:type="default" r:id="rId2"/><w:pgSz w:w="{tw(210)}" w:h="{tw(297)}"/>'
        f'<w:pgMar w:top="{tw(15)}" w:right="{tw(18)}" w:bottom="{tw(18)}" w:left="{tw(17.0)}" '
        f'w:header="0" w:footer="{tw(6)}" w:gutter="0"/></w:sectPr>')
document = f'{XML}<w:document {NS}><w:body>{body}{sect}</w:body></w:document>'
footer = f'{XML}<w:ftr {NS}>{p("Foot", "１３")}</w:ftr>'

styles = (f'{XML}<w:styles {NS}><w:docDefaults><w:rPrDefault><w:rPr>{fonts(FONT)}'
          '<w:sz w:val="21"/><w:szCs w:val="21"/><w:lang w:val="en-US" w:eastAsia="ja-JP"/></w:rPr></w:rPrDefault>'
          '<w:pPrDefault><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>'
          # 日本語と英数字の間を自動で空けない・グリッドに揃えない（原本どおりに並べるため）
          '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/>'
          '<w:pPr><w:snapToGrid w:val="0"/><w:autoSpaceDE w:val="0"/><w:autoSpaceDN w:val="0"/></w:pPr></w:style>'
          + "".join(pstyles) + '</w:styles>')

# compatibilityMode 15 を入れないと、Word が「互換モード」で開き、表の罫線の位置も変わる
settings = (f'{XML}<w:settings {NS}><w:characterSpacingControl w:val="doNotCompress"/>'
            '<w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/>'
            '</w:compat></w:settings>')

R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WML = "application/vnd.openxmlformats-officedocument.wordprocessingml"
content_types = (f'{XML}<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                 '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                 '<Default Extension="xml" ContentType="application/xml"/>'
                 f'<Override PartName="/word/document.xml" ContentType="{WML}.document.main+xml"/>'
                 f'<Override PartName="/word/styles.xml" ContentType="{WML}.styles+xml"/>'
                 f'<Override PartName="/word/settings.xml" ContentType="{WML}.settings+xml"/>'
                 f'<Override PartName="/word/footer1.xml" ContentType="{WML}.footer+xml"/></Types>')
rels = (f'{XML}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rId1" Type="{R}/officeDocument" Target="word/document.xml"/></Relationships>')
doc_rels = (f'{XML}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            f'<Relationship Id="rId1" Type="{R}/styles" Target="styles.xml"/>'
            f'<Relationship Id="rId2" Type="{R}/footer" Target="footer1.xml"/>'
            f'<Relationship Id="rId3" Type="{R}/settings" Target="settings.xml"/></Relationships>')

with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for n, d in [("[Content_Types].xml", content_types), ("_rels/.rels", rels), ("word/document.xml", document),
                 ("word/styles.xml", styles), ("word/settings.xml", settings), ("word/footer1.xml", footer),
                 ("word/_rels/document.xml.rels", doc_rels)]:
        z.writestr(n, d)
