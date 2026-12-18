#!/usr/bin/env python3
"""Start Planner v0.1 — 5 A5 pages (cover, daily, excuse playbook, excuse log, 90-day contract).
Tone: blunt, premium, no cartoon art. Style lives in style.css."""
import pathlib
import re

HERE = pathlib.Path(__file__).parent
PAGES = [  # id, nav label, Thai title, English title
    ('p-daily',    'วันนี้',       'วันนี้',            'Today'),
    ('p-playbook', 'คู่มือข้ออ้าง', 'คู่มือรับมือข้ออ้าง', 'Excuse playbook'),
    ('p-log',      'บันทึก',       'บันทึกข้ออ้าง',      'Excuse log'),
    ('p-goal',     'เป้า 90 วัน',  'สัญญา 90 วัน',       '90-day contract'),
]
TOTAL = 5


def page(pid, n, body):
    _, _, th, en = next(p for p in PAGES if p[0] == pid)
    nav = '<a href="#p-cover">ปก</a>' + ''.join(
        f'<a{" class=on" if p[0] == pid else ""} href="#{p[0]}">{p[1]}</a>' for p in PAGES)
    return (f'<section class="page" id="{pid}"><div class="hdr"><div><h1>{th}</h1><div class="en">{en}</div></div>'
            f'<div class="no">{n:02d} / {TOTAL:02d}</div></div><div class="body">{body}</div>'
            f'<div class="ftr"><a class="wm" href="#p-cover">The Mitten Paper Co.</a><nav>{nav}</nav></div></section>')


def strip(th, en, extra=''):
    return f'<div class="strip"><b>{th}</b>{extra or f"<i>{en}</i>"}</div>'


def rl(n, style=''):
    st = f' style="{style}"' if style else ''
    return f'<div class="rl"{st}>' + '<i></i>' * n + '</div>'


def cr():
    return '<div class="cr"><i class="cb"></i><span class="ln"></span></div>'


def colgroup(ws):
    return '<colgroup>' + ''.join(f'<col style="width:{w}mm">' for w in ws) + '</colgroup>'


# ---------------------------------------------------------------- cover
LOGO = HERE.parent.parent / 'brand' / 'logo' / 'svg' / 'logo' / 'logo-primary-reversed-notag-clear.svg'


def logo():
    """master logo, reversed (cream line-art) for the navy cover, inlined so the PDF keeps it as vector"""
    return re.sub(r'^<svg xmlns="[^"]*"', '<svg', LOGO.read_text(), count=1)


def cover():
    return ('<section class="page cover" id="p-cover"><div class="fr"></div>'
            f'<div class="logo">{logo()}</div>'
            '<div class="t"><h1>Start<i>.</i></h1><div class="sub">PLANNER</div>'
            '<div class="th">เริ่มก่อน ค่อยพร้อมทีหลัง</div>'
            '<div class="th2">สำหรับคนที่รู้ว่าต้องทำ แต่ยังไม่ได้ทำ</div></div>'
            '<div class="own"><div class="fld"><span>ของ</span><span class="ln"></span></div>'
            '<div class="fld"><span>เริ่มใช้เมื่อ</span><span class="ln" style="flex:0 0 40mm"></span>'
            '<span style="margin-left:3mm">ฉันสัญญาว่าจะใช้จนครบ</span><span class="ln" style="flex:0 0 12mm"></span><span>วัน</span></div></div>'
            '<div class="go"><a class="p" href="#p-daily">เริ่มวันนี้เลย</a><a href="#p-playbook">ดูข้ออ้างของฉัน</a>'
            '<a href="#p-goal">เป้า 90 วัน</a></div>'
            '<div class="foot">Plan a better you</div></section>')


# ---------------------------------------------------------------- daily
def daily():
    energy = ''.join(f'<span class="dot">{i}</span>' for i in range(1, 6))
    r1 = ('<div class="r1"><div class="fld"><span>วันที่</span><span class="ln" style="flex:0 0 22mm"></span></div>'
          '<div class="fld"><span>สัญญาว่าจะเริ่มตอน</span><span class="ln" style="flex:0 0 13mm"></span><span>น.</span></div>'
          f'<div class="fld"><span>พลังงาน</span><span class="dots">{energy}</span></div></div>')
    one = ('<div class="box one">' + strip('งานเดียวที่ต้องทำวันนี้', 'The one thing') + rl(2) +
           '<div class="lnrow"><span class="k">ก้าวแรก 5 นาที:</span><span class="ln"></span></div>'
           '<div class="lnrow"><span class="k">ถ้าอยากเลื่อน: ฉันจะ</span><span class="ln"></span></div></div>')
    slots = ''.join(f'<div class="slot"><b>{h:02d}:00</b></div>' for h in range(8, 22, 2))
    left = f'<div class="box" style="display:flex;flex-direction:column">{strip("ช่วงเวลา", "Time")}<div class="slots">{slots}</div></div>'
    two = '<div class="box two">' + strip('อีก 2 อย่าง', 'Then') + cr() + cr() + '</div>'
    items = ['เดี๋ยวค่อยทำ', 'ยังไม่พร้อม', 'ไม่มีอารมณ์', 'เหนื่อย', 'ขอเช็กมือถือแป๊บ']
    tally = ''.join(f'<div><i class="cb"></i>{t}</div>' for t in items) + '<div><i class="cb"></i>อื่นๆ <span class="ln" style="flex:1;height:3.4mm"></span></div>'
    ex = f'<div class="box" style="display:flex;flex-direction:column;flex:1">{strip("ข้ออ้างวันนี้", "Excuses")}<div class="tally">{tally}</div></div>'
    right = f'<div class="col">{two}{ex}</div>'
    mid = f'<div class="dc grow">{left}{right}</div>'
    chk = '<span class="chk"><span><i class="cb"></i>เริ่มทันเวลา</span><span><i class="cb"></i>ทำงานหลักเสร็จ</span></span>'
    sd = ('<div class="box">' + strip('ปิดวัน 2 นาที', 'Shutdown', chk) +
          '<div class="sd"><div><div class="q">ทำจริง</div>' + rl(2) + '</div>'
          '<div><div class="q">เลื่อนอะไร เพราะอะไร</div>' + rl(2) + '</div>'
          '<div><div class="q">พรุ่งนี้เริ่มด้วย</div>' + rl(2) + '</div></div></div>')
    return r1 + one + mid + sd


# ---------------------------------------------------------------- playbook
def playbook():
    rows = [
        ('เดี๋ยวค่อยทำ',        '“เดี๋ยว” คือเวลาที่ไม่มีวันมาถึง ล็อกเวลาเริ่มให้ชัด', 'เขียนเวลาเริ่มลงหน้า “วันนี้”'),
        ('ยังไม่พร้อม',          'ความพร้อมมักมาหลังเริ่ม ไม่ใช่ก่อนเริ่ม', 'เปิดไฟล์หรืออุปกรณ์ที่ต้องใช้ แค่นั้นก่อน'),
        ('ไม่มีอารมณ์',          'แรงจูงใจมักตามมาทีหลังการลงมือ', 'ทำ 5 นาที ถ้ายังไม่ไหวค่อยหยุด'),
        ('มันยังไม่เพอร์เฟกต์',   'ทำให้เสร็จก่อน แล้วค่อยทำให้ดี', 'เขียนร่างห่วยๆ ให้จบแค่ 1 ย่อหน้า'),
        ('เหนื่อยแล้ว',          'เวอร์ชันครึ่งเดียวก็ยังนับ ดีกว่าศูนย์', 'ลดเหลือ 10 นาที'),
        ('ไม่มีเวลา',            'ลองดูว่าเมื่อวานเวลาหายไปไหน', 'จด 3 อย่างที่กินเวลาเมื่อวาน'),
        ('พรุ่งนี้ค่อยเริ่ม',     'พรุ่งนี้ฉันจะพูดประโยคเดิมนี้อีก', 'เริ่มวันนี้แค่ 2 นาที'),
        ('ขอเช็กมือถือแป๊บ',     '“แป๊บเดียว” มักไม่แป๊บ', 'วางมือถือไว้อีกห้อง ตั้งไทเมอร์ 25 นาที'),
    ]
    head = ''.join(f'<th>{t}</th>' for t in ['ข้ออ้างที่ฉันชอบใช้', 'ความจริงที่ต้องบอกตัวเอง', 'ก้าวเล็กสุด'])
    body = ''.join(f'<tr><td class="q1">“{a}”</td><td class="q2">{b}</td><td class="q3">{c}</td></tr>' for a, b, c in rows)
    own = ''.join('<tr><td></td><td></td><td></td></tr>' for _ in range(2))
    tbl = (f'<table class="g" style="--rh:15.6mm">{colgroup([38, 54, 36])}<thead><tr>{head}</tr></thead><tbody>{body}{own}</tbody></table>')
    intro = ('<div class="intro">ข้ออ้างส่วนใหญ่ไม่ได้มาจากความขี้เกียจล้วนๆ แต่มักมาจาก<b>กลัวทำไม่ดี · ไม่รู้จะเริ่มตรงไหน · งานใหญ่เกินไป · เหนื่อย</b> '
             'รู้ทันแล้วตอบกลับ ภายใน 10 วินาทีก่อนที่มันจะชนะ สองแถวล่างไว้เขียนข้ออ้างของตัวเอง</div>')
    return intro + tbl


# ---------------------------------------------------------------- log
def log():
    ws = [12, 34, 33, 8.2, 8.2, 8.2, 8.2, 8.2, 8]
    heads = ['วัน', 'งานที่เลื่อน', 'ข้ออ้างที่ใช้', 'กลัว', 'ไม่ชัด', 'เบื่อ', 'เหนื่อย', 'ใหญ่', 'เริ่มแล้ว']
    head = ''.join(f'<th>{h}</th>' for h in heads)
    row = '<tr><td></td><td></td><td></td>' + '<td class="c"><i class="cb"></i></td>' * 6 + '</tr>'
    tbl = f'<table class="g" style="--rh:11mm">{colgroup(ws)}<thead><tr>{head}</tr></thead><tbody>{row * 11}</tbody></table>'
    key = ('<div class="intro">ติ๊กสาเหตุจริงให้เสร็จใน 10 วินาที — <b>กลัว</b> = กลัวทำไม่ดี · <b>ไม่ชัด</b> = ไม่รู้ว่าเริ่มตรงไหน · '
           '<b>เบื่อ</b> · <b>เหนื่อย</b> · <b>ใหญ่</b> = งานใหญ่เกินไป · <b>เริ่มแล้ว</b> = สุดท้ายก็ลงมือ (แม้แค่ 5 นาที)</div>')
    pat = ('<div class="box grow" style="display:flex;flex-direction:column">' + strip('รูปแบบที่เห็นจากหน้านี้', 'Pattern') +
           rl(3, 'flex:1;margin-top:1mm') + '</div>')
    return key + tbl + pat


# ---------------------------------------------------------------- 90-day
def goal():
    def card(n):
        return ('<div class="box goal"><div class="gh"><span class="n">%d</span><div class="fld"><span>เป้าหมาย</span><span class="ln"></span></div></div>' % n +
                '<div class="lnrow"><span class="k">ถ้าไม่ทำ ฉันจะเสียอะไร:</span><span class="ln"></span></div>'
                '<div class="ms"><div class="fld"><span>วัน 30</span><span class="ln"></span></div>'
                '<div class="fld"><span>วัน 60</span><span class="ln"></span></div>'
                '<div class="fld"><span>วัน 90</span><span class="ln"></span></div></div>'
                '<div class="lnrow"><span class="k">ข้ออ้างที่จะใช้แน่ๆ: ถ้าเกิด ฉันจะ</span><span class="ln"></span></div></div>')
    dates = ('<div class="r1"><div class="fld"><span>ตั้งแต่</span><span class="ln" style="flex:0 0 26mm"></span>'
             '<span>ถึง</span><span class="ln" style="flex:0 0 26mm"></span></div>'
             '<div class="mt">เลือกแค่ 3 เป้า — มากกว่านี้คือข้ออ้างใหม่</div></div>')
    contract = ('<div class="box grow" style="display:flex;flex-direction:column">' + strip('สัญญากับตัวเอง', 'Contract') +
                '<div class="lnrow" style="margin-top:1.4mm"><span class="k">ถ้าฉันพลาด 2 วันติด ฉันจะ:</span><span class="ln"></span></div>'
                '<div class="lnrow"><span class="k">ถ้าไม่ทำ ฉันยอม:</span><span class="ln"></span></div>'
                '<div class="lnrow"><span class="k">ทุกวันฉันจะลงมือตอน</span><span class="ln" style="flex:0 0 16mm"></span><span class="k">น. ที่</span><span class="ln"></span></div>'
                '<div class="lnrow"><span class="k">ฉันจะตรวจตัวเองทุก</span><span class="chk2"><span><i class="cb"></i> วัน</span><span><i class="cb"></i> สัปดาห์</span><span><i class="cb"></i> เดือน</span></span></div>'
                '<div class="sign" style="margin-top:auto"><div class="fld"><span>ลงชื่อ</span><span class="ln"></span></div>'
                '<div class="fld"><span>วันที่</span><span class="ln"></span></div></div></div>')
    return dates + card(1) + card(2) + card(3) + contract


html = ('<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>The Mitten Paper Co. — Start Planner</title><link rel="stylesheet" href="style.css"></head><body>'
        + cover() + page('p-daily', 2, daily()) + page('p-playbook', 3, playbook())
        + page('p-log', 4, log()) + page('p-goal', 5, goal()) + '</body></html>')
(HERE / 'index.html').write_text(html, encoding='utf-8')
print('index.html', len(html), 'bytes')
