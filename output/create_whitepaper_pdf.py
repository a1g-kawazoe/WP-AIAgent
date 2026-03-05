#!/usr/bin/env python3
"""ホワイトペーパーPDF生成スクリプト"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib.colors import HexColor, black, white, grey
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
import re

# 日本語フォント登録
pdfmetrics.registerFont(UnicodeCIDFont('HeiseiKakuGo-W5'))
pdfmetrics.registerFont(UnicodeCIDFont('HeiseiMin-W3'))

# カラー定義
PRIMARY_COLOR = HexColor('#1a365d')  # ダークブルー
ACCENT_COLOR = HexColor('#2b6cb0')   # ブルー
LIGHT_BG = HexColor('#f7fafc')       # ライトグレー

def create_styles():
    """スタイル定義"""
    styles = getSampleStyleSheet()

    # タイトル
    styles.add(ParagraphStyle(
        name='JTitle',
        fontName='HeiseiKakuGo-W5',
        fontSize=24,
        leading=32,
        alignment=TA_CENTER,
        textColor=PRIMARY_COLOR,
        spaceAfter=20,
    ))

    # サブタイトル
    styles.add(ParagraphStyle(
        name='JSubtitle',
        fontName='HeiseiMin-W3',
        fontSize=14,
        leading=20,
        alignment=TA_CENTER,
        textColor=ACCENT_COLOR,
        spaceAfter=30,
    ))

    # 章タイトル
    styles.add(ParagraphStyle(
        name='JChapter',
        fontName='HeiseiKakuGo-W5',
        fontSize=18,
        leading=26,
        alignment=TA_LEFT,
        textColor=PRIMARY_COLOR,
        spaceBefore=20,
        spaceAfter=15,
    ))

    # セクション
    styles.add(ParagraphStyle(
        name='JSection',
        fontName='HeiseiKakuGo-W5',
        fontSize=14,
        leading=20,
        alignment=TA_LEFT,
        textColor=PRIMARY_COLOR,
        spaceBefore=15,
        spaceAfter=10,
    ))

    # サブセクション
    styles.add(ParagraphStyle(
        name='JSubsection',
        fontName='HeiseiKakuGo-W5',
        fontSize=12,
        leading=18,
        alignment=TA_LEFT,
        textColor=black,
        spaceBefore=10,
        spaceAfter=8,
    ))

    # 本文
    styles.add(ParagraphStyle(
        name='JBody',
        fontName='HeiseiMin-W3',
        fontSize=10,
        leading=18,
        alignment=TA_JUSTIFY,
        spaceAfter=8,
    ))

    # 引用
    styles.add(ParagraphStyle(
        name='JQuote',
        fontName='HeiseiMin-W3',
        fontSize=10,
        leading=16,
        alignment=TA_LEFT,
        leftIndent=20,
        rightIndent=20,
        textColor=grey,
        spaceAfter=10,
        spaceBefore=10,
    ))

    # 箇条書き
    styles.add(ParagraphStyle(
        name='JBullet',
        fontName='HeiseiMin-W3',
        fontSize=10,
        leading=16,
        alignment=TA_LEFT,
        leftIndent=15,
        spaceAfter=4,
    ))

    # 強調
    styles.add(ParagraphStyle(
        name='JBold',
        fontName='HeiseiKakuGo-W5',
        fontSize=10,
        leading=18,
        alignment=TA_LEFT,
        spaceAfter=8,
    ))

    return styles

def parse_markdown_to_elements(text, styles):
    """MarkdownをreportLab要素に変換"""
    elements = []
    lines = text.split('\n')
    i = 0

    while i < len(lines):
        line = lines[i].strip()

        # 空行
        if not line:
            elements.append(Spacer(1, 5*mm))
            i += 1
            continue

        # 水平線
        if line == '---':
            elements.append(Spacer(1, 10*mm))
            i += 1
            continue

        # 章タイトル (# )
        if line.startswith('# '):
            text = line[2:]
            elements.append(Paragraph(text, styles['JChapter']))
            i += 1
            continue

        # セクション (## )
        if line.startswith('## '):
            text = line[3:]
            elements.append(Paragraph(text, styles['JSection']))
            i += 1
            continue

        # サブセクション (### )
        if line.startswith('### '):
            text = line[4:]
            elements.append(Paragraph(text, styles['JSubsection']))
            i += 1
            continue

        # 引用
        if line.startswith('> '):
            text = line[2:]
            elements.append(Paragraph(text, styles['JQuote']))
            i += 1
            continue

        # 箇条書き
        if line.startswith('- ') or line.startswith('* '):
            text = '・' + line[2:]
            elements.append(Paragraph(text, styles['JBullet']))
            i += 1
            continue

        # 番号付きリスト
        if re.match(r'^\d+\.', line):
            elements.append(Paragraph(line, styles['JBullet']))
            i += 1
            continue

        # チェックボックス
        if line.startswith('□ '):
            text = '□ ' + line[2:]
            elements.append(Paragraph(text, styles['JBullet']))
            i += 1
            continue

        # 太字行 (**で始まる行)
        if line.startswith('**') and '**' in line[2:]:
            # 太字のマークアップを除去
            text = line.replace('**', '')
            elements.append(Paragraph(text, styles['JBold']))
            i += 1
            continue

        # テーブル (簡易対応 - スキップ)
        if line.startswith('|'):
            # テーブルは複雑なので、簡易的にテキストとして出力
            while i < len(lines) and lines[i].strip().startswith('|'):
                table_line = lines[i].strip()
                if not table_line.startswith('|--'):  # セパレータ行はスキップ
                    cells = [c.strip() for c in table_line.split('|')[1:-1]]
                    text = '  |  '.join(cells)
                    elements.append(Paragraph(text, styles['JBody']))
                i += 1
            continue

        # コードブロック
        if line.startswith('```'):
            i += 1
            code_lines = []
            while i < len(lines) and not lines[i].strip().startswith('```'):
                code_lines.append(lines[i])
                i += 1
            i += 1  # 閉じる```をスキップ
            continue

        # 通常の本文
        # 太字マークアップを除去
        text = line.replace('**', '')
        elements.append(Paragraph(text, styles['JBody']))
        i += 1

    return elements

def create_cover_page(styles):
    """表紙を作成"""
    elements = []

    # スペース
    elements.append(Spacer(1, 80*mm))

    # タイトル
    elements.append(Paragraph(
        '経理人材不足時代の<br/>業務継続戦略',
        styles['JTitle']
    ))

    elements.append(Spacer(1, 10*mm))

    # サブタイトル
    elements.append(Paragraph(
        '属人化解消とDXによる持続可能な経理体制の構築',
        styles['JSubtitle']
    ))

    elements.append(Spacer(1, 5*mm))

    elements.append(Paragraph(
        '〜78%の企業が直面する技能伝承課題を解決する実践ガイド〜',
        styles['JSubtitle']
    ))

    elements.append(Spacer(1, 60*mm))

    # フッター情報
    elements.append(Paragraph(
        'BtoB企業 経理部門責任者向け',
        ParagraphStyle(
            name='Footer',
            fontName='HeiseiMin-W3',
            fontSize=10,
            alignment=TA_CENTER,
            textColor=grey,
        )
    ))

    elements.append(PageBreak())
    return elements

def create_toc(styles):
    """目次を作成"""
    elements = []

    elements.append(Paragraph('目 次', styles['JChapter']))
    elements.append(Spacer(1, 10*mm))

    toc_items = [
        ('第1章', '経理部門を取り巻く危機的状況', '3'),
        ('', '1-1. 深刻化する経理人材不足の実態', ''),
        ('', '1-2. 迫りくる「Xデー」——ベテラン退職リスク', ''),
        ('', '1-3. 本ホワイトペーパーで解決できること', ''),
        ('第2章', 'なぜ経理業務は属人化するのか', '8'),
        ('', '2-1. 属人化が発生するメカニズム', ''),
        ('', '2-2. 属人化がもたらす5つのリスク', ''),
        ('', '2-3. 自社の属人化度診断チェックリスト', ''),
        ('第3章', '業務継続のための3ステップ戦略', '(続編)'),
        ('第4章', '限られた予算で始めるDX施策', '(続編)'),
        ('第5章', '成功企業に学ぶ導入事例', '(続編)'),
        ('第6章', '経営層を説得する提案書の作り方', '(続編)'),
        ('第7章', '今すぐ始める行動計画', '(続編)'),
        ('付録', 'テンプレート・チェックリスト', '(続編)'),
    ]

    for chapter, title, page in toc_items:
        if chapter:
            text = f'<b>{chapter}</b>　{title}'
            if page:
                text += f' ............ {page}'
            elements.append(Paragraph(text, styles['JBody']))
        else:
            text = f'　　　{title}'
            elements.append(Paragraph(text, ParagraphStyle(
                name='TOCsub',
                fontName='HeiseiMin-W3',
                fontSize=9,
                leading=14,
                textColor=grey,
            )))
        elements.append(Spacer(1, 2*mm))

    elements.append(PageBreak())
    return elements

def main():
    # ファイルパス
    output_path = '/Users/kawazoeriku/WP-AIAgent-1/output/whitepaper_経理人材不足.pdf'

    # ドキュメント作成
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=20*mm,
        leftMargin=20*mm,
        topMargin=25*mm,
        bottomMargin=25*mm,
    )

    # スタイル取得
    styles = create_styles()

    # コンテンツ
    story = []

    # 表紙
    story.extend(create_cover_page(styles))

    # 目次
    story.extend(create_toc(styles))

    # 第1章
    chapter1_path = '/Users/kawazoeriku/WP-AIAgent-1/output/whitepaper_chapter1.md'
    with open(chapter1_path, 'r', encoding='utf-8') as f:
        chapter1_text = f.read()
    story.extend(parse_markdown_to_elements(chapter1_text, styles))
    story.append(PageBreak())

    # 第2章
    chapter2_path = '/Users/kawazoeriku/WP-AIAgent-1/output/whitepaper_chapter2.md'
    with open(chapter2_path, 'r', encoding='utf-8') as f:
        chapter2_text = f.read()
    story.extend(parse_markdown_to_elements(chapter2_text, styles))

    # 続編お知らせ
    story.append(PageBreak())
    story.append(Spacer(1, 50*mm))
    story.append(Paragraph(
        '第3章以降は続編として順次公開予定です',
        ParagraphStyle(
            name='Notice',
            fontName='HeiseiKakuGo-W5',
            fontSize=14,
            alignment=TA_CENTER,
            textColor=ACCENT_COLOR,
        )
    ))
    story.append(Spacer(1, 10*mm))
    story.append(Paragraph(
        '本ホワイトペーパーに関するお問い合わせは、担当営業までご連絡ください。',
        ParagraphStyle(
            name='NoticeBody',
            fontName='HeiseiMin-W3',
            fontSize=10,
            alignment=TA_CENTER,
            textColor=grey,
        )
    ))

    # PDF生成
    doc.build(story)
    print(f'PDF生成完了: {output_path}')

if __name__ == '__main__':
    main()
