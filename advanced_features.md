# Advanced Features - TikTok Text Overlay Automation

## 🎨 Multiple Text Lines

### รองรับได้ไม่จำกัดจำนวนบรรทัด
```json
{
  "file": "product_showcase.MOV",
  "line1": "🌟 หัวข้อหลัก",
  "line2": "📝 รายละเอียด",
  "line3": "💰 ราคาพิเศษ",
  "line4": "🚚 ข้อมูลการส่ง",
  "line5": "✅ การรับประกัน"
}
```

### Auto-positioning
- ระบบจัดตำแหน่งอัตโนมัติ (เว้นระยะ 0.08 ต่อบรรทัด)
- เริ่มจาก y=0.12 (line1), y=0.20 (line2), y=0.28 (line3)...
- สามารถกำหนดตำแหน่งเองใน style preset

## 🎭 Per-Video Style Presets

### การใช้ preset ต่างกันต่อวิดีโอ
```json
{
  "clips": [
    {
      "file": "normal_content.mp4",
      "line1": "เนื้อหาปกติ",
      "line2": "ใช้ style default"
    },
    {
      "file": "promotion.MOV", 
      "line1": "🔥 โปรโมชัน 🔥",
      "line2": "ลด 70% วันนี้เท่านั้น!",
      "style_preset": "presets/style_promo.json"
    },
    {
      "file": "tutorial.avi",
      "line1": "📚 สอนใช้งาน",
      "line2": "ขั้นตอนง่าย ๆ",
      "line3": "ทำตามได้เลย",
      "style_preset": "presets/style_3lines.json"
    }
  ]
}
```

## 🛠️ Custom Style Creation

### สร้าง preset ใหม่
```json
{
  "global": {
    "fps": 30,
    "bitrate": "8M",
    "max_width_px": 1000
  },
  "line1": {
    "font_primary_name": "Thonburi-Bold",
    "font_size": 72,
    "font_color": "#FF0000",
    "stroke_color": "#FFFFFF", 
    "stroke_width": 5,
    "box": true,
    "box_color": "#000000",
    "box_opacity": 0.8,
    "y": 0.10
  },
  "line2": {
    "font_size": 64,
    "font_color": "#00FF00",
    "y": 0.18
  }
}
```

### Style Properties
- `font_primary_name`: ชื่อฟอนต์ (Thonburi-Bold, Kanit-Bold)
- `font_size`: ขนาดตัวอักษร (pixels)
- `font_color`: สีตัวอักษร (hex)
- `stroke_color`: สีเส้นขอบ (hex)
- `stroke_width`: ความหนาเส้นขอบ
- `box`: เปิด/ปิดกรอบพื้นหลัง (true/false)
- `box_color`: สีกรอบพื้นหลัง (hex)
- `box_opacity`: ความทึบกรอบ (0.0-1.0)
- `box_radius`: มุมโค้งกรอบ (pixels)
- `box_padding`: ระยะห่างข้อความกับกรอบ (pixels)
- `y`: ตำแหน่งแนวตั้ง (0.0-1.0)

## 🎯 Use Cases

### 1. ร้านค้าออนไลน์
```json
{
  "file": "product_demo.MOV",
  "line1": "🛍️ ชื่อสินค้า",
  "line2": "💰 ราคาพิเศษ 299 บาท",
  "line3": "🚚 ส่งฟรีทั่วไทย",
  "line4": "📞 สั่งซื้อ: 02-xxx-xxxx",
  "style_preset": "presets/style_shop.json"
}
```

### 2. Content Creator
```json
{
  "file": "tutorial.mp4",
  "line1": "📚 How to: แต่งหน้าสวย",
  "line2": "⏰ 5 นาทีเสร็จ",
  "line3": "✨ Tips & Tricks",
  "style_preset": "presets/style_tutorial.json"
}
```

### 3. Event Promotion
```json
{
  "file": "event_teaser.avi",
  "line1": "🎉 งานใหญ่มาแล้ว!",
  "line2": "📅 15-17 ธันวาคม 2567",
  "line3": "📍 สยามพารากอน",
  "line4": "🎫 บัตรเริ่มต้น 500 บาท",
  "line5": "🔗 ลิงก์ในไบโอ",
  "style_preset": "presets/style_event.json"
}
```

## ⚡ Performance Tips

### 1. Style Optimization
- ใช้ preset ซ้ำเพื่อใช้ประโยชน์จาก text caching
- ฟอนต์เดียวกันจะ render เร็วกว่า
- กรอบพื้นหลังใช้ CPU มากกว่าข้อความเปล่า

### 2. Multi-line Best Practices
- ไม่เกิน 5-6 บรรทัดต่อวิดีโอ (อ่านง่าย)
- ใช้ขนาดฟอนต์ลดลงเมื่อมีหลายบรรทัด
- จัดสีให้เด่นชัดแต่ไม่ฉูดฉาด

### 3. Batch Processing
```bash
# แยกประมวลผลตาม preset เพื่อความเร็ว
python3 batch_overlay.py --map promo_videos.json --workers 8
python3 batch_overlay.py --map tutorial_videos.json --workers 6
```

## 🔧 Troubleshooting

### ปัญหาที่พบบ่อย
1. **Preset ไม่โหลด**: ตรวจสอบ path และ JSON syntax
2. **ข้อความล้นจอ**: ลด font_size หรือเพิ่ม max_width_px
3. **สีไม่ออกมา**: ใช้ hex color format (#FF0000)
4. **ตำแหน่งผิด**: ปรับค่า y (0.0=บน, 1.0=ล่าง)

### Debug Commands
```bash
# ดู preset ที่ใช้
python3 batch_overlay.py --map test.json --workers 1

# เก็บไฟล์ temp เพื่อตรวจสอบ
python3 batch_overlay.py --keep-temp

# ตรวจสอบ style preset
python3 -c "import orjson; print(orjson.loads(open('presets/style_3lines.json').read()))"
```