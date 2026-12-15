#!/usr/bin/env python3
"""Start Planner — 1-month trial templates. Currently: Monthly plan (A5, undated grid)."""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent
PAGES = [('p-monthly', 'แผนรายเดือน', 'Monthly plan')]
TOTAL = 3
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


html = ('<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>The Mitten Paper Co. — Start Planner (1-month trial)</title>'
        '<link rel="stylesheet" href="../start-planner/style.css"><link rel="stylesheet" href="trial.css"></head><body>'
        + page('p-monthly', 1, monthly()) + '</body></html>')
(HERE / 'index.html').write_text(html, encoding='utf-8')
print('index.html', len(html), 'bytes')
