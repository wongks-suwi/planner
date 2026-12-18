#!/usr/bin/env python3
"""Start Planner — 1-month trial templates. Currently: Monthly plan (A5, undated grid)."""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent
PAGES = [('p-monthly', 'แผนรายเดือน', 'Monthly plan'), ('p-debt', 'แผนที่หนี้', 'Debt map'), ('p-weekly', 'แผนรายสัปดาห์', 'Weekly plan')]
TOTAL = 4
ART = HERE.parent.parent / 'brand' / 'logo' / 'svg' / 'art'
CUTE = '--plain' not in sys.argv          # light cute decoration (vector illustrations traced from the ChatGPT art)


def art(name, cls=''):
    """inline a traced SVG (no ids / title / fixed size, so several can sit on one page and scale with CSS)"""
    if not CUTE:
        return ''
    s = (ART / f'{name}.svg').read_text()
    s = re.sub(r'<title>.*?</title>\n?', '', s)
    s = re.sub(r' id="\w+"', '', s)
    s = re.sub(r' (width|height|role|aria-label)="[^"]*"', '', s)
    return s.replace('<svg ', f'<svg class="art {cls}" aria-hidden="true" ', 1)


def page(pid, n, body):
    _, th, en = next(p for p in PAGES if p[0] == pid)
    nav = ''.join(f'<a{" class=on" if p[0] == pid else ""} href="#{p[0]}">{p[1]}</a>' for p in PAGES)
    return (f'<section class="page" id="{pid}"><div class="hdr"><div><h1>{th}</h1><div class="en">{en}</div></div>'
            f'<div class="hr"><div class="no">{n:02d} / {TOTAL:02d}</div>{art("mitten-navy", "h-mitten")}</div></div><div class="body">{body}</div>'
            f'<div class="ftr"><span class="wm">The Mitten Paper Co. · Start Planner</span><nav>{nav}</nav></div></section>')


def strip(th, en):
    return f'<div class="strip"><b>{th}</b><i>{en}</i></div>'


def rl(n, style=''):
    st = f' style="{style}"' if style else ''
    return f'<div class="rl"{st}>' + '<i></i>' * n + '</div>'


def colgroup(ws):
    return '<colgroup>' + ''.join(f'<col style="width:{w}mm">' for w in ws) + '</colgroup>'


def monthly():
    r1 = ('<div class="mrow"><div class="fld"><span>เดือน</span><span class="ln" style="flex:0 0 26mm"></span>'
          '<span style="margin-left:2mm">พ.ศ.</span><span class="ln" style="flex:0 0 16mm"></span></div>'
          '<div class="mt"><i class="circ"></i> = วันนั้นเริ่มงานหลักทันเวลา — ระบายให้เต็ม</div></div>')
    theme = ('<div class="theme"><span class="k">เรื่องใหญ่ของเดือน:</span><span class="ln" style="flex:1;border:0"></span>'
             + art('walking-book-pine', 'h-book') + '</div>')
    days = ['จ.', 'อ.', 'พ.', 'พฤ.', 'ศ.', 'ส.', 'อา.']
    head = ''.join(f'<th>{d}</th>' for d in days)
    row = ''.join(f'<td class="{"we" if i >= 5 else ""}"></td>' for i in range(7))
    cal = f'<table class="cal" style="--rh:8.3mm">{colgroup([128 / 7] * 7)}<thead><tr>{head}</tr></thead><tbody>{("<tr>" + row + "</tr>") * 6}</tbody></table>'
    # three focus items
    fh = ''.join(f'<th>{t}</th>' for t in ['', 'เรื่องหลักของเดือน', 'ก้าวแรกที่เล็กที่สุด'])
    fr = ''.join('<tr><td class="c"><i class="cb"></i></td><td></td><td></td></tr>' for _ in range(3))
    focus = f'<table class="g" style="--rh:7.6mm">{colgroup([8, 62, 58])}<thead><tr>{fh}</tr></thead><tbody>{fr}</tbody></table>'
    # deadlines + scoreboard
    dl = '<div class="box">' + strip('เส้นตาย / วันสำคัญ', 'Deadlines') + ''.join(
        '<div class="dl"><span class="d">/</span><span class="ln"></span></div>' for _ in range(5)) + '</div>'
    sc = ('<div class="box">' + strip('สกอร์บอร์ด', 'Scoreboard') +
          '<div class="sc" style="height:7mm"><span class="k">เริ่มทันเวลา</span><span class="ln" style="flex:0 0 9mm"></span><span>/</span><span class="ln" style="flex:0 0 9mm"></span><span>วัน</span></div>'
          '<div class="sc" style="height:6mm"><span class="k">ข้ออ้างยอดฮิต</span><span class="n">1</span><span class="ln" style="flex:1"></span></div>'
          '<div class="sc" style="height:6mm"><span class="n" style="margin-left:19mm">2</span><span class="ln" style="flex:1"></span></div>'
          '<div class="sc" style="height:6mm"><span class="n" style="margin-left:19mm">3</span><span class="ln" style="flex:1"></span></div>'
          '<div class="sc" style="height:7.5mm"><span class="k">รางวัล: ถ้าครบ</span><span class="ln" style="flex:0 0 7mm"></span><span>วัน ฉันจะ</span><span class="ln" style="flex:1"></span></div></div>')
    rv = ('<div class="box">' + strip('ตรวจผลสิ้นเดือน', 'Month-end review') +
          '<div class="rv"><div><div class="q">ทำได้</div>' + rl(1) + '</div><div><div class="q">ไม่ได้ เพราะ</div>' + rl(1) +
          '</div><div><div class="q">เดือนหน้าปรับ</div>' + rl(1) + '</div></div></div>')
    return r1 + theme + cal + focus + f'<div class="row3">{dl}{sc}</div>' + rv


def debt():
    intro = ('<div class="intro">สิ่งที่น่ากลัวที่สุดคือหนี้ที่ <b>ไม่รู้ตัวเลข</b> — จดให้ครบทุกก้อนก่อน แล้วค่อยจัดลำดับ</div>')
    top = ('<div class="mrow"><div class="fld"><span>จดเมื่อ</span><span class="ln" style="flex:0 0 24mm"></span></div>'
           '<div class="fld"><span>หนี้รวมตอนเริ่ม ฿</span><span class="ln" style="flex:0 0 30mm"></span></div></div>')
    th = ''.join(f'<th>{t}</th>' for t in ['ปลดที่', 'หนี้อะไร', 'ยอดคงเหลือ ฿', 'ดอก %/ปี', 'ขั้นต่ำ/งวด ฿', 'ครบกำหนด'])
    rows = ''.join('<tr>' + '<td class="c"></td>' + '<td></td>' * 5 + '</tr>' for _ in range(6))
    tbl = f'<table class="g" style="--rh:9mm">{colgroup([11, 37, 22, 14, 24, 20])}<thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table>'
    rules = ('<div class="box">' + strip('กติกาปลดหนี้', 'Rules') +
             '<ol class="rules"><li><b>จ่ายขั้นต่ำให้ครบทุกก้อน ตรงวัน</b> — ไม่พลาดแม้งวดเดียว</li>'
             '<li><b>เงินที่เหลือ ทุ่มให้ก้อนที่ดอกแพงที่สุดก่อน</b> (มักเป็นบัตรเครดิต)</li>'
             '<li><b>ปิดก้อนไหนได้ เอาค่างวดก้อนนั้นไปทบก้อนถัดไป</b></li></ol></div>')
    cells = ''.join(f'<div><i class="circ big"></i><b>{(i + 1) * 10}%</b><span class="ln"></span></div>' for i in range(10))
    ladder = ('<div class="box">' + strip('บันไดปลดหนี้ 10 ขั้น', 'Debt ladder') +
              f'<div class="lad">{cells}</div>'
              '<div class="mt" style="padding:0 3mm 1.6mm">ระบายวงกลมทุกครั้งที่หนี้ลดอีก 10% ของยอดตอนเริ่ม · เส้นใต้วงกลม = วันที่ทำได้</div></div>')
    res = ('<div class="box">' + strip('ผลเดือนนี้', 'This month') +
           '<div class="res"><div class="fld"><span>ต้นเดือน ฿</span><span class="ln"></span></div>'
           '<div class="fld"><span>จ่ายไป ฿</span><span class="ln"></span></div>'
           '<div class="fld"><span>เหลือ ฿</span><span class="ln"></span></div></div></div>')
    ban = ('<div class="box ban"><div class="fld"><span class="r">ข้อห้ามของฉัน:</span><span>ไม่ก่อหนี้ใหม่ ยกเว้น</span><span class="ln"></span></div>'
           '<div class="fld"><span class="r">ถ้าอยากรูดบัตร:</span><span>ฉันจะรอ 24 ชม. แล้วถามตัวเองว่า</span><span class="ln"></span></div></div>')
    return intro + top + tbl + rules + ladder + res + ban


def weekly():
    r1 = ('<div class="mrow"><div class="fld"><span>สัปดาห์ที่</span><span class="ln" style="flex:0 0 12mm"></span>'
          '<span style="margin-left:2mm">วันที่</span><span class="ln" style="flex:0 0 12mm"></span><span>ถึง</span><span class="ln" style="flex:0 0 12mm"></span></div>'
          '<div class="mt"><i class="circ"></i> = เริ่มงานหลักทันเวลา</div></div>')
    theme = '<div class="theme"><span class="k">เรื่องหลักของสัปดาห์:</span><span class="ln" style="flex:1;border:0"></span></div>'
    th = ''.join(f'<th>{t}</th>' for t in ['วัน', 'งานหลัก 1 อย่าง', 'เริ่มทัน', 'ขยับ 10 นาที', 'เงินเข้า ฿', 'เงินออก ฿'])
    days = ['จ.', 'อ.', 'พ.', 'พฤ.', 'ศ.', 'ส.', 'อา.']
    rows = ''.join(f'<tr class="{"we" if i >= 5 else ""}"><td class="c"><b>{d}</b></td><td></td><td class="c"><i class="circ big"></i></td>'
                   f'<td class="c"><i class="cb"></i></td><td></td><td></td></tr>' for i, d in enumerate(days))
    foot = '<tr class="tot"><td colspan="4" class="r">รวมสัปดาห์นี้</td><td></td><td></td></tr>'
    tbl = f'<table class="g wk" style="--rh:12.4mm">{colgroup([14, 44, 12, 14, 22, 22])}<thead><tr>{th}</tr></thead><tbody>{rows}{foot}</tbody></table>'
    money = ('<div class="box">' + strip('เงินสัปดาห์นี้', 'Money') + ''.join(
        f'<div class="sc" style="height:6.6mm"><span class="k">{k}</span><span class="ln" style="flex:1"></span></div>'
        for k in ['เป้ารายได้ ฿', 'ส่งบ้าน ฿', 'จ่ายหนี้ ฿', 'เก็บออม ฿', 'เหลือ / ขาด ฿']) + '</div>')
    rev = ('<div class="box">' + strip('ทบทวนวันอาทิตย์', 'Review') +
           '<div class="sc" style="height:6.6mm"><span class="k">เริ่มทัน</span><span class="ln" style="flex:0 0 8mm"></span><span>/ 7 วัน</span></div>'
           '<div class="rvq"><div class="q">ทำได้</div>' + rl(1) + '</div>'
           '<div class="rvq"><div class="q">ข้ออ้างที่ใช้บ่อย</div>' + rl(1) + '</div>'
           '<div class="rvq"><div class="q">สัปดาห์หน้าปรับ</div>' + rl(1) + '</div></div>')
    return r1 + theme + tbl + f'<div class="row3">{money}{rev}</div>'


html = ('<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>The Mitten Paper Co. — Start Planner (1-month trial)</title>'
        '<link rel="stylesheet" href="../start-planner/style.css"><link rel="stylesheet" href="trial.css"></head><body>'
        + page('p-monthly', 1, monthly()) + page('p-debt', 2, debt()) + page('p-weekly', 3, weekly()) + '</body></html>')
(HERE / 'index.html').write_text(html, encoding='utf-8')
print('index.html', len(html), 'bytes')
