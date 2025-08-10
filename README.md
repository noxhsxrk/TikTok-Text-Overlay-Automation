# TikTok Text Overlay Automation

Batch processing system for adding Thai text overlays to vertical videos for TikTok posting.

## Features
- **Auto-conversion**: Converts any video format (.MOV, .AVI, .MKV, etc.) to MP4
- **Rotation handling**: Automatically fixes iPhone/iPad rotation metadata
- **Batch processing**: Handles hundreds/thousands of video clips
- **Thai text + emojis**: Full support for Thai text and colored emojis
- **Hardware acceleration**: Uses VideoToolbox on M1 for fast encoding
- **Parallel processing**: Multi-threaded with progress tracking
- **Smart caching**: Caches rendered text for faster repeated processing

## Requirements
- macOS (Apple Silicon M1)
- Homebrew
- FFmpeg
- Python 3.11+

## Installation

```bash
# Install dependencies
brew install ffmpeg python

# Install Python packages
python3 -m pip install --upgrade pip
python3 -m pip install pyobjc-core pyobjc-framework-Quartz pyobjc-framework-AppKit orjson tqdm
```

## Project Structure
```
project/
├─ in/                 # Input videos (vertical)
├─ out/                # Output videos
├─ fonts/              # (Optional) Additional .ttf fonts
├─ map.json            # Video file → text mapping
├─ style.json          # Text styling configuration
└─ batch_overlay.py    # Main script
```

## Quick Start

1. **Check dependencies:**
   ```bash
   python3 test_setup.py
   ```

2. **Add your videos to the `in/` directory**

3. **Update `map.json` with your video-to-text mappings**

4. **Run the batch processor:**
   ```bash
   python3 batch_overlay.py --in_dir in --out_dir out --map map.json --style style.json --workers 6
   ```

## Configuration Files

### map.json

#### Basic Usage (2 lines)
```json
{
  "clips": [
    {"file": "VID_0001.mp4", "line1": "เซตเครื่องสำอาง ✨", "line2": "กดวันนี้แถมกระเป๋า✅"}
  ]
}
```

#### Advanced Usage (Multiple lines + Custom presets)
```json
{
  "clips": [
    {
      "file": "product_demo.MOV",
      "line1": "🌟 สินค้าใหม่มาแล้ว! 🌟",
      "line2": "ลิปสติกสีสวย 💄",
      "line3": "ลด 50% วันนี้เท่านั้น ⚡",
      "style_preset": "presets/style_3lines.json"
    },
    {
      "file": "review_video.avi",
      "line1": "⭐ รีวิวจากลูกค้าจริง",
      "line2": "คุณภาพดีเยี่ยม 💯",
      "line3": "ราคาสุดคุ้ม 💰",
      "line4": "ส่งฟรีทั่วไทย 🚚",
      "line5": "รับประกัน 1 ปี ✅",
      "style_preset": "presets/style_5lines.json"
    }
  ]
}
```

### style.json
Controls text appearance, positioning, and background boxes:
- `font_primary_name`: Font name (default: "Thonburi-Bold")
- `font_size`: Text size in pixels
- `font_color`: Text color (hex)
- `stroke_color`: Outline color (hex)
- `stroke_width`: Outline thickness
- `box`: Enable/disable background box
- `box_color`, `box_opacity`: Background box styling
- `y`: Vertical position (0.0-1.0, relative to video height)

## Style Presets

- `presets/style_minimal.json`: Clean text without background boxes
- `presets/style_promo.json`: Bold promotional style with colored backgrounds  
- `presets/style_3lines.json`: 3-line layout with different colors and sizes
- `presets/style_5lines.json`: 5-line rainbow layout for detailed content

### Per-Video Presets
Each video can use a different style preset by adding `"style_preset"` to the clip definition:
```json
{
  "file": "special_video.MOV",
  "line1": "Special Content",
  "line2": "Custom Style",
  "style_preset": "presets/style_promo.json"
}
```

## Utilities

- **Check video format:** `python3 check_video.py in/`
- **Test single video:** `python3 check_video.py in/VID_0001.mp4`
- **Analyze rotation issues:** `python3 fix_rotation.py in/`

## Documentation

- **[example_usage.md](example_usage.md)** - Real-world usage scenarios and tips
- **[advanced_features.md](advanced_features.md)** - Multiple lines, custom presets, and advanced configuration
- **[example_advanced_map.json](example_advanced_map.json)** - Sample configuration with multiple lines and presets

## Auto-Conversion & Rotation

The system automatically handles any video format:

### Format Conversion
- **Input formats**: .MOV, .AVI, .MKV, .M4V, .MP4, etc.
- **Output format**: Always MP4 (H.264) optimized for TikTok
- **Quality**: Hardware-accelerated encoding preserves quality
- **Cleanup**: Temporary files are automatically removed

### Rotation Handling  
- **iPhone/iPad files**: Detects and fixes rotation metadata (-90°, 90°, 180°)
- **Auto-rotate**: Uses FFmpeg's `-autorotate` for proper orientation
- **Portrait conversion**: Landscape recordings become portrait format
- **Quality preservation**: No quality loss during rotation

### Workflow
1. **Detect format** → Convert non-MP4 files to MP4
2. **Check rotation** → Apply auto-rotation if needed  
3. **Add text overlays** → Render Thai text + emojis
4. **Output** → Final MP4 ready for TikTok upload