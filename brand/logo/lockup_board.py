import os, subprocess, lockup as L
S = "/tmp/claude-0/s/234751852286/scratchpad"
def sz(svg, w): return svg.replace("<svg ", '<svg width="%d" ' % w, 1)
st, str_ = L.stacked(False), L.stacked(True)
hz, hzr = L.horizontal(False), L.horizontal(True)
bn, bc = L.badge(True), L.badge(False)
html = """<!doctype html><meta charset=utf-8><link rel=stylesheet href="file:///home/user/planner/capability-test/fonts/fonts.css"><style>
body{margin:0;background:#FDF8EE;width:1500px;font-family:Mitr}.top{padding:30px 48px 4px}h1{font:600 32px Mitr;margin:0;color:#15233E}
.top p{margin:4px 0 0;color:#6b6258;font:400 17px Mitr}.row{display:flex;gap:20px;padding:14px 48px;align-items:stretch}
.c{border-radius:16px;padding:18px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.l{background:#fff9ee;border:1.5px solid #E7D9C2}.d{background:#15233E}.lab{font:500 15px Mitr;color:#8a7f72;margin-top:8px}.d .lab{color:#9fb0cc}
.sz{display:flex;gap:30px;align-items:flex-end;justify-content:center}</style><body>
<div class=top><h1>The Mitten Paper Co. · โลโก้รวม (ตัวอักษร A + ไอคอนหนังสือกับถุงมือ)</h1><p>ทุกชิ้นเป็นเวกเตอร์ · สีเข้มชุดที่เลือก · โปร่งใสได้ (ในภาพใส่พื้นเพื่อให้เห็น)</p></div>
<div class=row><div class="c l" style="flex:1">%(st)s<div class=lab>แบบซ้อน (หลัก) · พื้นครีม</div></div>
<div class="c d" style="flex:1">%(str)s<div class=lab>แบบซ้อน · พื้นกรม (สลับสี)</div></div></div>
<div class=row><div class="c l" style="flex:1.25">%(hz)s<div class=lab>แบบแนวนอน (หัวจดหมาย, แบนเนอร์ร้าน)</div></div>
<div class="c d" style="flex:1.25">%(hzr)s<div class=lab>แนวนอน · พื้นกรม</div></div>
<div class="c l" style="flex:.7"><div class=sz>%(bn)s%(bc)s</div><div class=lab>รูปโปรไฟล์ IG / Shopee / TikTok</div></div></div>
<div class=row><div class="c l" style="flex:1.6"><div class=sz>%(s1)s%(s2)s%(s3)s%(s4)s</div><div class=lab>ทดสอบย่อ: 230 · 150 · 100 · 64 px</div></div>
<div class="c d" style="flex:1"><div class=sz>%(b1)s%(b2)s%(b3)s</div><div class=lab>โปรไฟล์ 96 · 56 · 32 px</div></div></div></body>""" % dict(
    st=sz(st, 500), str=sz(str_, 500), hz=sz(hz, 470), hzr=sz(hzr, 470), bn=sz(bn, 130), bc=sz(bc, 130),
    s1=sz(st, 230), s2=sz(st, 150), s3=sz(st, 100), s4=sz(st, 64), b1=sz(bn, 96), b2=sz(bn, 56), b3=sz(bn, 32))
open(S + "/lockup.html", "w").write(html)
js = "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1500,height:900},deviceScaleFactor:1.5});await p.goto('file://%s/lockup.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);await p.screenshot({path:process.argv[2],fullPage:true});await b.close();})();" % S
open(S + "/lockup.js", "w").write(js)
subprocess.run(["node", S + "/lockup.js", "preview/logo-lockups.png"], check=True, env=dict(os.environ, NODE_PATH=subprocess.check_output(["npm", "root", "-g"]).decode().strip()))
print("ok")
