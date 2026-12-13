# Capability test — Weekly Study Planner (Little Maple)

หน้า A4 ที่ทำจาก HTML/SVG ล้วน เพื่อพิสูจน์ว่า Claude ทำอะไรได้และทำอะไรไม่ได้ (ผลวิเคราะห์อยู่ที่ `../docs/brand-dna.md` ข้อ 6)

- `weekly-study-planner.html` คือต้นฉบับ (สี/ฟอนต์อยู่ใน `:root`)
- `fonts/` คือฟอนต์ SIL OFL (Lora, Jost, Nunito, Caveat, Mitr, Itim) โหลดเก็บไว้ในเครื่อง ไม่ต้องใช้เน็ตตอนเรนเดอร์
- `render.js` คือสคริปต์สร้างไฟล์ → `node render.js weekly-study-planner.html out/weekly-study-planner`
- `out/weekly-study-planner.pdf` คือ PDF เวกเตอร์ (ไม่มีภาพพิกเซล) พร้อมพิมพ์
- `out/weekly-study-planner@2x.png` คือภาพตัวอย่าง (1588×2246)

ยีราฟ ใบเมเปิล และโลโก้ในหน้านี้ Claude วาดเป็น SVG ด้วยมือ ใช้เป็นหลักฐานระดับฝีมือเท่านั้น ยังไม่ใช่ artwork จริงของแบรนด์
