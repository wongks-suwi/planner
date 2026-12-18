#!/usr/bin/env python3
"""Memo pads (small tear-off notes). First pad: 'To-do · งานเดียววันนี้' (anti-procrastination to-do).
 index.html  A4 sheet, 4 notes (cut on the dashed line)  -> home / print-shop sheet
 solo.html   one A6 page per note                       -> glued pads from a print shop
 mock.html   desk mock-up (PNG only)"""
import pathlib
import re

HERE = pathlib.Path(__file__).parent
ART = HERE.parent.parent / 'brand' / 'logo' / 'svg' / 'art'


def art(name, cls=''):
    s = (ART / f'{name}.svg').read_text()
    s = re.sub(r'<title>.*?</title>\n?', '', s)
    s = re.sub(r' id="\w+"', '', s)
    s = re.sub(r' (width|height|role|aria-label)="[^"]*"', '', s)
    return s.replace('<svg ', f'<svg class="art {cls}" aria-hidden="true" ', 1)


def rl(n):
    return '<div class="rl">' + '<i></i>' * n + '</div>'


def todo():
    return (
        '<div class="hd"><div><h1>วันนี้</h1><div class="en">To-do · one thing first</div></div>' + art('mitten-navy', 'mit') + '</div>'
        '<div class="row"><div class="fld"><span>วันที่</span><span class="ln" style="flex:0 0 22mm"></span></div>'
        '<div class="fld"><span>เริ่มตอน</span><span class="ln" style="flex:0 0 9mm"></span><span>น.</span></div></div>'
        '<div class="box"><div class="strip"><b>งานเดียวที่ต้องทำวันนี้</b><i>The one thing</i></div>' + rl(3) + '</div>'
        '<div class="lnrow"><span class="k">ก้าวแรก 5 นาที:</span><span class="ln"></span></div>'
        '<div class="more"><div class="q">ถ้ายังมีแรง <span class="mt">(ไม่เกิน 3 ข้อ)</span></div>'
        + ''.join('<div class="cr"><i class="cb"></i><span class="ln"></span></div>' for _ in range(3)) + '</div>'
        '<div class="lnrow"><span class="k">ข้ออ้างที่โผล่มาวันนี้:</span><span class="ln"></span></div>'
        '<div class="done"><span class="k">วันนี้ฉัน</span><span><i class="cb"></i> เริ่มแล้ว</span><span><i class="cb"></i> ทำเสร็จ</span></div>'
        '<div class="ft">' + art('garland-pine', 'gar') + '<div class="wm">The Mitten Paper Co. · Plan a better you</div></div>')


HEAD = ('<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><title>The Mitten Paper Co. — Memo pad: To-do</title>'
        '<link rel="stylesheet" href="../start-planner/style.css"><link rel="stylesheet" href="style.css">%s</head><body class="%s">')

# A4, four A6 cells; each note is 97 x 140 mm inside its 105 x 148.5 cell, dashed line = cut here
cells = ''.join(f'<div class="cell"><div class="note">{todo()}</div></div>' for _ in range(4))
(HERE / 'index.html').write_text(HEAD % ('<style>@page{size:A4;margin:0}</style>', 'sheet') + f'<div class="sheet">{cells}</div></body></html>', encoding='utf-8')
# one A6 page per note (pad printing), no cut line
(HERE / 'solo.html').write_text(HEAD % ('<style>@page{size:105mm 148.5mm;margin:0}</style>', 'solo') + f'<div class="note">{todo()}</div></body></html>', encoding='utf-8')
# desk mock-up: needs out/note.png (rendered from solo.html by render.js)
mock = ('<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="mock.css"></head><body><div class="desk">'
        '<div class="pad"><i class="s s4"></i><i class="s s3"></i><i class="s s2"></i><i class="s s1"></i>'
        '<div class="top"><img src="out/note.png"></div><span class="glue"></span></div></div></body></html>')
(HERE / 'mock.html').write_text(mock, encoding='utf-8')
print('built')
