#!/usr/bin/env python3
"""Semester Planner v0.1 — builds index.html (6 A4 pages, undated, TH primary / EN secondary).
Style lives in style.css; this file only emits markup."""
import pathlib

HERE = pathlib.Path(__file__).parent
def heart(color='#A13A2C'):
    return (f'<svg class="heart" viewBox="0 0 24 22"><path fill="{color}" d="M12 21.5C5 16 1 12.5 1 7.8 1 4.3 3.6 2 6.6 2c2.2 0 4.3 1.2 5.4 3.2C13.1 3.2 15.2 2 17.4 2 20.4 2 23 4.3 23 7.8c0 4.7-4 8.2-11 13.7z"/></svg>')


HEART = heart()

# id, Thai title, English title, tab label
PAGES = [
    ('p-overview',  'ภาพรวมเทอม',           'Semester overview', 'ภาพรวม'),
    ('p-timetable', 'ตารางเรียน',            'Class timetable',   'ตารางเรียน'),
    ('p-weekly',    'แพลนเนอร์รายสัปดาห์',   'Weekly planner',    'รายสัปดาห์'),
    ('p-deadlines', 'สอบ & กำหนดส่งงาน',     'Exams & deadlines', 'สอบ/งาน'),
    ('p-gpa',       'ติดตามเกรด',            'Grade tracker',     'เกรด'),
]
TOTAL = 6


def page(pid, n, body):
    th, en = next((p[1], p[2]) for p in PAGES if p[0] == pid)
    tabs = '<a class="tab" href="#p-cover">ปก</a>' + ''.join(
        f'<a class="tab{" on" if p[0] == pid else ""}" href="#{p[0]}">{p[3]}</a>' for p in PAGES)
    return (f'<section class="page" id="{pid}">'
            f'<div class="hdr"><div class="ttl"><h1 class="th">{th}</h1><div class="en">{en}</div></div>'
            f'<nav class="tabs">{tabs}</nav></div>'
            f'<div class="body">{body}</div>'
            f'<div class="ftr"><a href="#p-cover"><b>The Mitten Paper Co.</b>{HEART}</a>'
            f'<span>Plan a better you</span><span class="pn">{n:02d} / {TOTAL:02d}</span></div></section>')


def rl(n, style=''):
    st = f' style="{style}"' if style else ''
    return f'<div class="rl"{st}>' + '<i></i>' * n + '</div>'


def lab(th, en):
    return f'<div class="lab"><span class="th">{th}</span><span class="en">{en}</span></div>'


def boxh(th, en):
    return f'<div class="boxh">{th}<i>{en}</i></div>'


def cr(n=None):
    mark = f'<span class="nn">{n}</span>' if n else '<i class="cb"></i>'
    return f'<div class="cr">{mark}<span class="ln"></span></div>'


def th_cell(a, b=''):
    return f'<th><span class="a">{a}</span><span class="b">{b}</span></th>'


def colgroup(ws):
    return '<colgroup>' + ''.join(f'<col style="width:{w}mm">' for w in ws) + '</colgroup>'


def blank_rows(n, ncols, first_num=True, cls_by_col=None):
    cls_by_col = cls_by_col or {}
    out = ''
    for i in range(1, n + 1):
        cells = ''
        for c in range(ncols):
            if c == 0 and first_num:
                cells += f'<td class="n">{i}</td>'
            else:
                k = cls_by_col.get(c, '')
                inner = '<i class="cb"></i>' if k == 'c' else ''
                cells += f'<td class="{k}">{inner}</td>'
        out += f'<tr>{cells}</tr>'
    return out


# ------------------------------------------------------------------ cover
def cover():
    toc = [('p-overview', '01', 'ภาพรวมเทอม', 'Overview'),
           ('p-timetable', '02', 'ตารางเรียน', 'Timetable'),
           ('p-weekly', '03', 'รายสัปดาห์', 'Weekly'),
           ('p-deadlines', '04', 'สอบ & งาน', 'Exams & deadlines'),
           ('p-gpa', '05', 'ติดตามเกรด', 'Grade tracker')]
    toc_html = ''.join(
        f'<a href="#{i}"><b>{n}</b><div><span>{t}</span><em>{e}</em></div></a>' for i, n, t, e in toc)
    toc_html += f'<a href="#p-overview" style="background:var(--navy)"><b style="color:var(--peach)">{heart('#EBD5BF')}</b><div><span style="color:var(--paper)">เริ่มที่นี่</span><em style="color:var(--peach)">Start here</em></div></a>'
    fields = ('<div class="fld"><span>ชื่อ-สกุล</span><span class="en">Name</span><span class="ln"></span></div>'
              '<div class="fld"><span>คณะ · สาขา</span><span class="en">Faculty · Major</span><span class="ln"></span></div>'
              '<div class="fld"><span>ภาคเรียนที่</span><span class="ln" style="flex:0 0 22mm"></span>'
              '<span style="margin-left:4mm">ปีการศึกษา พ.ศ.</span><span class="ln" style="flex:0 0 30mm"></span>'
              '</div>')
    return ('<section class="page cover" id="p-cover"><div class="fr"></div><div class="fr2"></div>'
            '<img class="logo" src="../../brand/logo/svg/logo/logo-stacked.svg" alt="The Mitten Paper Co. — Plan a better you">'
            '<div class="ct"><h1 class="en">Semester Planner</h1><div class="th">สมุดวางแผนเทอม</div>'
            '<div class="sub"><span>Undated · A4</span><span class="mt">เริ่มได้ทุกเทอม</span></div></div>'
            f'<div class="cf">{fields}</div><nav class="toc">{toc_html}</nav>'
            '<div class="hint"><span class="mt">แตะแท็บด้านบนเพื่อข้ามหน้า</span><span>Tap the tabs to jump around</span></div></section>')


# ------------------------------------------------------------------ overview
def overview():
    kd = ''.join(
        f'<div class="box">{boxh(a, b)}<div class="kv"><span class="ln"></span>/<span class="ln"></span>/<span class="ln"></span></div></div>'
        for a, b in [('เปิดเทอม', 'First day'), ('สอบกลางภาค', 'Midterms'), ('สอบปลายภาค', 'Finals'), ('ปิดเทอม', 'Term ends')])
    ws = [6, 22, 70, 10, 10, 32, 22, 14]
    head = ''.join(th_cell(a, b) for a, b in [('#', ''), ('รหัสวิชา', 'Code'), ('ชื่อวิชา', 'Course'), ('นก.', 'Cr.'),
                                              ('กลุ่ม', 'Sec.'), ('อาจารย์', 'Teacher'), ('ห้อง', 'Room'), ('เกรดเป้า', 'Goal')])
    rows = blank_rows(8, 8)
    total = ('<tr class="sum"><td colspan="3" style="text-align:right;padding-right:3mm">รวมหน่วยกิตเทอมนี้ '
             '<span class="small" style="margin-left:2mm">Total credits</span></td><td></td><td colspan="4"></td></tr>')
    courses = (f'<table class="g" style="--rh:11mm">{colgroup(ws)}<thead><tr>{head}</tr></thead><tbody>{rows}{total}</tbody></table>')
    goals = (f'<div class="box">{boxh("เป้าหมายเทอมนี้", "Goals")}' + ''.join(cr() for _ in range(5)) + '</div>')
    reward = (f'<div class="box">{boxh("รางวัลให้ตัวเอง", "Reward")}'
              '<div style="padding:2.4mm 3mm 0"><span class="hand">ถ้าทำได้ ฉันจะ…</span></div>'
              + rl(4, 'height:30mm;margin-top:1mm') + '</div>')
    why = (f'<div class="box why grow">{boxh("ทำไมฉันถึงสู้ต่อ", "My why")}{rl(6)}</div>')
    return (f'<div class="kd">{kd}</div>' + f'<div>{lab("รายวิชา", "Courses")}{courses}</div>'
            + f'<div class="two">{goals}{reward}</div>' + why)


# ------------------------------------------------------------------ timetable
def timetable():
    days = [('จ.', 'MON'), ('อ.', 'TUE'), ('พ.', 'WED'), ('พฤ.', 'THU'), ('ศ.', 'FRI'), ('ส.', 'SAT')]
    head = '<th></th>' + ''.join(f'<th>{a}<small>{b}</small></th>' for a, b in days)
    rows = ''
    for h in range(8, 19):
        rows += f'<tr><td class="tm"><b>{h:02d}</b><small>:00</small></td>' + '<td></td>' * 6 + '</tr>'
    ws = [14] + [28.667] * 6
    table = f'<table class="tt">{colgroup(ws)}<thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>'
    legend_items = [('var(--navy)', 'เรียน', 'Lecture'), ('var(--red)', 'แล็บ', 'Lab'), ('var(--sage)', 'งานกลุ่ม', 'Group'),
                    ('var(--mustard)', 'ชมรม/กิจกรรม', 'Club'), ('var(--tan)', 'งานพิเศษ', 'Part-time'), ('var(--peach)', 'พัก/ว่าง', 'Rest')]
    lg = ''.join(f'<span><i class="sw" style="background:{c}"></i>{t} <span class="small" style="margin-left:.6mm">{e}</span></span>'
                 for c, t, e in legend_items)
    fields = ('<div class="fld"><span>ภาคเรียนที่</span><span class="ln" style="flex:0 0 18mm"></span>'
              '<span style="margin-left:3mm">พ.ศ.</span><span class="ln" style="flex:0 0 24mm"></span>'
              '<span style="margin-left:8mm">จุดอ่านหนังสือที่ชอบ</span><span class="ln"></span></div>')
    return fields + table + f'<div class="lg">{lg}</div>'


# ------------------------------------------------------------------ weekly
def weekly():
    wk = ('<div class="box">' + boxh('สัปดาห์นี้', 'This week') +
          '<div class="in"><div class="fld"><span>สัปดาห์ที่</span><span class="ln"></span><span>ของเทอม</span></div>'
          '<div class="fld"><span>วันที่</span><span class="ln"></span>–<span class="ln"></span></div>'
          '<div class="fld"><span>ธีม</span><span class="en">Theme</span><span class="ln"></span></div></div></div>')
    top3 = ('<div class="box">' + boxh('3 สิ่งสำคัญ', 'Top 3 priorities') + cr(1) + cr(2) + cr(3) + '</div>')
    energy = ''.join(f'<span class="dot">{i}</span>' for i in range(1, 6))
    sleep = ''.join('<span class="dot" style="width:3.4mm;height:3.4mm"></span>' for _ in range(7))
    trk = ('<div class="box">' + boxh('ติดตาม', 'Track') +
           '<div class="in"><div class="fld"><span>อ่านหนังสือ เป้า</span><span class="ln" style="flex:0 0 8mm"></span>'
           '<span style="margin-left:1mm">ทำได้</span><span class="ln" style="flex:0 0 8mm"></span><span>ชม.</span></div>'
           f'<div class="fld"><span>พลังงาน</span><span class="dots" style="margin-left:2.4mm">{energy}</span></div>'
           f'<div class="fld"><span>นอนพอ</span><span class="dots" style="margin-left:2.4mm;gap:1.4mm">{sleep}</span></div></div></div>')
    names = [('จันทร์', 'Monday'), ('อังคาร', 'Tuesday'), ('พุธ', 'Wednesday'), ('พฤหัสบดี', 'Thursday'),
             ('ศุกร์', 'Friday'), ('เสาร์', 'Saturday'), ('อาทิตย์', 'Sunday')]
    cards = ''
    for a, b in names:
        cards += (f'<div class="box card"><div class="dh"><b>{a}</b><i>{b}</i><span>__ / __</span></div>'
                  + ''.join(cr() for _ in range(5))
                  + '<div class="foot">อ่านหนังสือวันนี้ <span class="ln"></span> ชม.</div></div>')
    wrap = ('<div class="box card"><div class="dh"><b>สรุปสัปดาห์</b><i>Wrap-up</i></div><div class="wrap">'
            '<div><span class="q">ภูมิใจที่ทำได้</span>' + rl(2) + '</div>'
            '<div><span class="q">อยากปรับสัปดาห์หน้า</span>' + rl(2) + '</div></div></div>')
    return f'<div class="wk-top">{wk}{top3}{trk}</div><div class="days grow">{cards}{wrap}</div>'


# ------------------------------------------------------------------ deadlines
def deadlines():
    ws1 = [50, 24, 20, 28, 48, 16]
    h1 = ''.join(th_cell(a, b) for a, b in [('วิชา', 'Course'), ('วันที่', 'Date'), ('เวลา', 'Time'), ('ห้อง / เลขที่นั่ง', 'Room / Seat'),
                                            ('หัวข้อที่ออกสอบ', 'Topics'), ('พร้อม', 'Ready')])
    exam = (f'<table class="g" style="--rh:9.8mm">{colgroup(ws1)}<thead><tr>{h1}</tr></thead><tbody>'
            + ''.join('<tr>' + '<td></td>' * 5 + '<td class="c"><i class="cb"></i></td></tr>' for _ in range(6)) + '</tbody></table>')
    ws2 = [7, 24, 36, 71, 16, 16, 16]
    h2 = ''.join(th_cell(a, b) for a, b in [('#', ''), ('กำหนดส่ง', 'Due'), ('วิชา', 'Course'), ('งาน', 'Task'),
                                            ('น้ำหนัก %', 'Weight'), ('ส่งแล้ว', 'Done'), ('คะแนน', 'Score')])
    dl = (f'<table class="g" style="--rh:11.3mm">{colgroup(ws2)}<thead><tr>{h2}</tr></thead><tbody>'
          + ''.join(f'<tr><td class="n">{i}</td><td></td><td></td><td></td><td></td><td class="c"><i class="cb"></i></td><td></td></tr>'
                    for i in range(1, 13)) + '</tbody></table>')
    tip = ('<div class="tip"><b>TIP</b><span>จดวันส่งงานทันทีที่อาจารย์สั่ง แล้วนับถอยหลัง — '
           'แตกงานใหญ่เป็นงานย่อย ไม่ต้องรอใกล้ค่อยเริ่ม</span></div>')
    return f'<div>{lab("ตารางสอบ", "Exam schedule")}{exam}</div><div>{lab("กำหนดส่งงาน", "Deadlines")}{dl}</div>{tip}'


# ------------------------------------------------------------------ gpa
def gpa():
    ws = [7, 64, 18, 24, 24, 24, 25]
    h = ''.join(th_cell(a, b) for a, b in [('#', ''), ('วิชา', 'Course'), ('นก.', 'Cr.'), ('เกรดเป้า', 'Goal'),
                                           ('คะแนนรวม %', 'Score'), ('เกรดจริง', 'Grade'), ('นก. × เกรด', 'Points')])
    rows = blank_rows(8, 7)
    sum_row = ('<tr class="sum"><td colspan="2" style="text-align:right;padding-right:3mm">รวม <span class="small" style="margin-left:1.5mm">Total</span></td>'
               '<td></td><td colspan="2"></td><td></td><td></td></tr>')
    tbl = f'<table class="g" style="--rh:8.8mm">{colgroup(ws)}<thead><tr>{h}</tr></thead><tbody>{rows}{sum_row}</tbody></table>'
    scale = [('A', '4.0'), ('B+', '3.5'), ('B', '3.0'), ('C+', '2.5'), ('C', '2.0'), ('D+', '1.5'), ('D', '1.0'), ('F', '0')]
    gs = ('<table class="g gs" style="width:62mm"><thead><tr>' + th_cell('เกรด', 'Grade') + th_cell('แต้ม', 'Point') + '</tr></thead><tbody>'
          + ''.join(f'<tr style="height:7mm"><td>{a}</td><td>{b}</td></tr>' for a, b in scale) + '</tbody></table>')
    ws3 = [28, 36, 24, 24, 22]
    h3 = ''.join(th_cell(a, b) for a, b in [('ภาคเรียน', 'Term'), ('หน่วยกิตสะสม', 'Credits'), ('GPA', ''), ('GPAX', ''), ('', '')])
    terms = ['ปี 1 / 1', 'ปี 1 / 2', 'ปี 2 / 1', 'ปี 2 / 2', 'ปี 3 / 1', 'ปี 3 / 2', 'ปี 4 / 1', 'ปี 4 / 2']
    tr = (f'<table class="g" style="--rh:7mm">{colgroup(ws3[:4])}<thead><tr>' + ''.join(th_cell(a, b) for a, b in
          [('ภาคเรียน', 'Term'), ('หน่วยกิตสะสม', 'Credits'), ('GPA', ''), ('GPAX', '')]) + '</tr></thead><tbody>'
          + ''.join(f'<tr><td class="l" style="text-align:center">{t}</td><td></td><td></td><td></td></tr>' for t in terms) + '</tbody></table>')
    # hand-plot grid: x = 8 terms, y = 0–4.0 step 0.5
    W, H, L, R, T, B = 744, 210, 34, 740, 10, 172
    cw = (R - L) / 8
    rh = (B - T) / 8
    svg = f'<svg class="plot" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">'
    for i in range(9):
        y = T + i * rh
        val = 4.0 - i * 0.5
        major = (i % 2 == 0)
        svg += f'<line x1="{L}" x2="{R}" y1="{y}" y2="{y}" stroke="{"#15233E" if major else "#D8C9B4"}" stroke-width="{1.1 if major else 0.8}" opacity="{.35 if major else 1}"/>'
        svg += f'<text x="{L-6}" y="{y+3.5}" text-anchor="end" font-family="Jost, Mitr" font-size="9.5" fill="#8d8374">{val:.1f}</text>'
    for j in range(9):
        x = L + j * cw
        svg += f'<line x1="{x}" x2="{x}" y1="{T}" y2="{B}" stroke="#D8C9B4" stroke-width=".8"/>'
    for j, t in enumerate(terms):
        cx = L + (j + .5) * cw
        yr, tm = t.replace('ปี ', '').split(' / ')
        svg += f'<line x1="{cx}" x2="{cx}" y1="{T}" y2="{B}" stroke="#D8C9B4" stroke-width=".7" stroke-dasharray="2 3"/>'
        svg += f'<text x="{cx}" y="{B+14}" text-anchor="middle" font-family="Mitr" font-size="9.5" fill="#15233E">ปี {yr} · เทอม {tm}</text>'
    svg += f'<text x="{L}" y="{H-6}" font-family="Mitr" font-size="8.5" fill="#A13A2C">จุดแทนค่า GPAX สะสมของแต่ละเทอม แล้วลากเส้นต่อกัน</text></svg>'
    plot = f'<div class="box">{boxh("กราฟ GPAX", "GPAX trend")}<div style="padding:2mm 3mm 0">{svg}</div></div>'
    note = ('<div class="note">เกณฑ์เกียรตินิยมและการพ้นสภาพ <b>ต่างกันในแต่ละมหาวิทยาลัย</b> — ตรวจสอบจากคู่มือนักศึกษาของคณะตัวเอง · '
            'S/U และ W ไม่นับรวมใน GPA</div>')
    gpa_fld = ('<div class="fld" style="margin-left:auto"><span>GPA เทอมนี้ =</span><span class="ln" style="flex:0 0 18mm"></span>'
               '<span class="mt">แต้มรวม ÷ หน่วยกิตรวม</span></div>')
    return (f'<div><div style="display:flex;align-items:flex-end;margin-bottom:2mm">{lab("เกรดเทอมนี้", "This term").replace("margin:0 0 2mm","")}{gpa_fld}</div>{tbl}</div>'
            f'<div class="gp"><div>{lab("เกณฑ์เกรด", "Scale")}{gs}</div><div>{lab("GPAX สะสม", "Cumulative")}{tr}</div></div>'
            f'{plot}{note}')


html = ('<!DOCTYPE html><html lang="th"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>The Mitten Paper Co. — Semester Planner</title><link rel="stylesheet" href="style.css"></head><body>'
        + cover()
        + page('p-overview', 2, overview())
        + page('p-timetable', 3, timetable())
        + page('p-weekly', 4, weekly())
        + page('p-deadlines', 5, deadlines())
        + page('p-gpa', 6, gpa())
        + '</body></html>')
(HERE / 'index.html').write_text(html, encoding='utf-8')
print('index.html', len(html), 'bytes')
