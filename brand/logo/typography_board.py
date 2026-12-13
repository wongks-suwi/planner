#!/usr/bin/env python3
import wordmarks as W, subprocess, os
FD = "file:///home/user/planner/capability-test/fonts/"
S = "/tmp/claude-0/s/234751852286/scratchpad"

cells = []
for k, sp in W.SPECS.items():
    cells.append('<div class="opt"><div class="card">%s</div><div class="lab"><b>%s</b><span>%s</span></div></div>' % (W.wordmark(sp), sp["name"], sp["note"]))

heart_l = W.wordmark(W.SPECS["A"], heart=True)
heart_d = W.wordmark(W.SPECS["A"], heart=True, dark=True)
def sized(svg, w): return svg.replace('<svg ', '<svg width="%d" ' % w, 1)

html = """<!doctype html><meta charset=utf-8><link rel=stylesheet href="%(fd)sfonts.css"><style>
@font-face{font-family:FrauncesVar;src:url(%(fd)sFrauncesVAR-100-900-latin.woff2);font-weight:100 900}
@font-face{font-family:SarabunT;src:url(%(fd)sSarabun-400-thai.woff2);font-weight:400;unicode-range:U+0E00-0E7F}
@font-face{font-family:SarabunT;src:url(%(fd)sSarabun-600-thai.woff2);font-weight:600;unicode-range:U+0E00-0E7F}
@font-face{font-family:SarabunT;src:url(%(fd)sSarabun-400-latin.woff2);font-weight:400;unicode-range:U+0000-00FF}
body{margin:0;background:#FDF8EE;color:#15233E;font-family:Mitr,sans-serif;width:1500px}
h1{font:600 34px Mitr;margin:0}.top{padding:34px 48px 6px}.top p{margin:6px 0 0;color:#6b6258;font:400 18px Mitr}
h2{font:500 22px Mitr;margin:0 0 14px;color:#A13A2C;letter-spacing:.02em}
.sec{padding:22px 48px}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.opt .card{background:#fff9ee;border:1.5px solid #E7D9C2;border-radius:14px;padding:6px 10px}.opt svg{width:100%%;display:block}
.lab{display:flex;flex-direction:column;margin-top:6px}.lab b{font:600 17px Mitr}.lab span{font:400 15px Mitr;color:#6b6258}
.rec{display:grid;grid-template-columns:1fr 1fr;gap:20px}.rec .p{border-radius:16px;padding:14px 20px;text-align:center}
.light{background:#fff9ee;border:1.5px solid #E7D9C2}.dark{background:#15233E}
.sizes{display:flex;gap:34px;align-items:flex-end;justify-content:center;margin-top:8px}
table{border-collapse:collapse;width:100%%}td{padding:9px 12px;border-bottom:1px solid #E7D9C2;vertical-align:middle}
td.r{font:500 15px Mitr;color:#A13A2C;width:210px}td.f{font:400 14px monospace;color:#6b6258;width:300px}
.note{font:400 16px Mitr;color:#6b6258;margin-top:10px;line-height:1.5}
</style><body>
<div class=top><h1>Typography · The Mitten Paper Co.</h1>
<p>เลือก "หน้าตาตัวอักษร" ของแบรนด์ก่อนทำโลโก้ · ตัวหนังสือทุกชุดในบอร์ดนี้เป็นไฟล์เวกเตอร์ (แปลงเป็นเส้นขอบแล้ว) ไม่ต้องพึ่งฟอนต์</p></div>
<div class=sec><h2>1 · เทียบ 6 บุคลิก (ชื่อ PAPER CO. และสโลแกนใช้ Jost เหมือนกันหมดเพื่อเทียบแฟร์ ๆ)</h2><div class=grid>%(cells)s</div></div>
<div class=sec><h2>2 · ที่ฉันเลือก: A · Fraunces Soft + จุดบนตัว i เป็นหัวใจ (ลูกเล่นของตัวอักษร)</h2>
<div class=rec><div class="p light">%(hl)s<div class=sizes>%(hl2)s%(hl3)s%(hl4)s</div></div>
<div class="p dark">%(hd)s<div class=sizes>%(hd2)s%(hd3)s%(hd4)s</div></div></div></div>
<div class=sec><h2>3 · ระบบตัวอักษรของแพลนเนอร์ (ภาษาอังกฤษ + ไทย)</h2><table>
<tr><td class=r>หัวข้อใหญ่ EN</td><td class=f>Fraunces Soft 700</td><td style="font:700 40px FrauncesVar;font-variation-settings:'SOFT' 100,'WONK' 1,'opsz' 72">Weekly Plan</td></tr>
<tr><td class=r>ป้ายกำกับตัวพิมพ์ใหญ่</td><td class=f>Jost 500 · เว้นตัว 0.3em</td><td style="font:500 20px Jost;letter-spacing:.3em">MON · TUE · WED · THU · FRI</td></tr>
<tr><td class=r>เนื้อความ EN</td><td class=f>Jost 400</td><td style="font:400 20px Jost">Small steps today, a better you by finals week.</td></tr>
<tr><td class=r>ลายมือเขียนโน้ต</td><td class=f>Caveat 700</td><td style="font:700 30px Caveat;color:#A13A2C">today's small win: finished chapter 3!</td></tr>
<tr><td class=r>หัวข้อไทย</td><td class=f>Mitr 500</td><td style="font:500 34px Mitr">แผนประจำสัปดาห์</td></tr>
<tr><td class=r>เนื้อความไทย</td><td class=f>Sarabun 400 / 600</td><td style="font:400 20px SarabunT">ตารางเรียน · เกรดเฉลี่ย · กำหนดส่งงานกลุ่ม · <b style="font-weight:600">สอบกลางภาค</b></td></tr>
<tr><td class=r>ลายมือไทยเขียนโน้ต</td><td class=f>Itim 400</td><td style="font:400 28px Itim;color:#A13A2C">วันนี้ทำได้แล้ว อ่านจบสองบท</td></tr></table>
<p class=note>ข้อจำกัดที่ต้องบอกตรง ๆ: ฉัน<b>ออกแบบฟอนต์ใหม่ทั้งชุดตั้งแต่ศูนย์ไม่ได้</b> (ต้องวาดทุกตัวอักษร ปรับระยะ และรองรับภาษาไทยครบ ซึ่งเป็นงานของนักออกแบบฟอนต์) สิ่งที่ฉันทำได้และทำให้แล้วคือ <b>เลือกตระกูลฟอนต์เสรี (SIL OFL ใช้เชิงพาณิชย์ได้)</b> ปรับค่าความนุ่ม/ความหนา แล้วทำ <b>ตัวอักษรโลโก้แบบเฉพาะ</b> (ตัว i เป็นหัวใจ) ส่วนฟอนต์ภาษาไทยของแบรนด์ใช้ฟอนต์สำเร็จรูปคู่กัน</p></div>
</body>""" % dict(fd=FD, cells="".join(cells), hl=sized(heart_l, 560), hd=sized(heart_d, 560),
                  hl2=sized(heart_l, 230), hl3=sized(heart_l, 130), hl4=sized(heart_l, 76),
                  hd2=sized(heart_d, 230), hd3=sized(heart_d, 130), hd4=sized(heart_d, 76))
open(S + "/typo.html", "w").write(html)
js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1500,height:900},deviceScaleFactor:1.5});
await p.goto('file://%s/typo.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
await p.screenshot({path:process.argv[2],fullPage:true});await b.close();})();""" % S
open(S + "/typo.js", "w").write(js)
os.makedirs("preview", exist_ok=True)
subprocess.run(["node", S + "/typo.js", "preview/typography-board.png"], check=True, env=dict(os.environ, NODE_PATH=subprocess.check_output(["npm", "root", "-g"]).decode().strip()))
print("done")
