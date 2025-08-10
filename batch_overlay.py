#!/usr/bin/env python3
import subprocess
import os
import math
import hashlib
import pathlib
from concurrent.futures import ProcessPoolExecutor, as_completed
import orjson
from tqdm import tqdm

# ---- PyObjC / CoreText/Quartz สำหรับอีโมจิสี ----
from AppKit import (
    NSColor, NSFont, NSBezierPath, NSBitmapImageRep, NSGraphicsContext,
    NSMutableParagraphStyle, NSAttributedString,
    NSStringDrawingUsesLineFragmentOrigin,
    NSFontAttributeName, NSForegroundColorAttributeName,
    NSStrokeWidthAttributeName, NSStrokeColorAttributeName,
    NSParagraphStyleAttributeName
)
from AppKit import NSBitmapImageFileTypePNG

HERE = pathlib.Path(__file__).resolve().parent
CACHE = HERE/".cache_png"
CACHE.mkdir(exist_ok=True)

# ---------- Utilities ----------

def rgba(hex_color, alpha=1.0):
    hex_color = hex_color.lstrip('#')
    r = int(hex_color[0:2], 16)/255.0
    g = int(hex_color[2:4], 16)/255.0
    b = int(hex_color[4:6], 16)/255.0
    return NSColor.colorWithCalibratedRed_green_blue_alpha_(r, g, b, alpha)

def merge_line_style(global_style: dict, line_style: dict):
    out = {**global_style}
    out.update(line_style or {})
    return out

def render_text_png(text: str, style: dict):
    # คืน path ของ PNG ในแคชตามแฮชข้อความ+สไตล์
    key = orjson.dumps({"t": text, "s": style}, option=orjson.OPT_SORT_KEYS)
    h = hashlib.sha1(key).hexdigest()
    cached = CACHE/f"{h}.png"
    if cached.exists():
        return cached

    # กรณีไม่มีข้อความ → ทำ PNG โปร่งใส 1x1
    if not text:
        rep = NSBitmapImageRep.alloc().initWithBitmapDataPlanes_pixelsWide_pixelsHigh_bitsPerSample_samplesPerPixel_hasAlpha_isPlanar_colorSpaceName_bytesPerRow_bitsPerPixel_(
            None, 1, 1, 8, 4, True, False, "NSCalibratedRGBColorSpace", 0, 0)
        ctx = NSGraphicsContext.graphicsContextWithBitmapImageRep_(rep)
        NSGraphicsContext.saveGraphicsState()
        NSGraphicsContext.setCurrentContext_(ctx)
        NSColor.clearColor().set()
        from AppKit import NSRectFill
        NSRectFill(((0,0),(1,1)))
        NSGraphicsContext.restoreGraphicsState()
        data = rep.representationUsingType_properties_(NSBitmapImageFileTypePNG, None)
        data.writeToFile_atomically_(str(cached), True)
        return cached

    # ฟอนต์หลัก (ระบบจะ fallback Apple Color Emoji อัตโนมัติ)
    font_name = style.get("font_primary_name", "Thonburi-Bold")
    font_size = float(style.get("font_size", 72))
    font = NSFont.fontWithName_size_(font_name, font_size) or NSFont.boldSystemFontOfSize_(font_size)

    # จัดกึ่งกลาง
    para = NSMutableParagraphStyle.alloc().init()
    para.setAlignment_(1)  # 0=left, 1=center, 2=right

    fg = rgba(style.get("font_color","#FFFFFF"), 1.0)
    stroke = rgba(style.get("stroke_color","#000000"), 1.0)
    stroke_w = -abs(float(style.get("stroke_width", 4)))  # ติดลบเพื่อวาดทั้ง fill+stroke

    attrs = {
        NSFontAttributeName: font,
        NSForegroundColorAttributeName: fg,
        NSStrokeWidthAttributeName: stroke_w,
        NSStrokeColorAttributeName: stroke,
        NSParagraphStyleAttributeName: para,
    }

    a = NSAttributedString.alloc().initWithString_attributes_(text, attrs)

    max_w = int(style.get("max_width_px", 1000))
    rect = a.boundingRectWithSize_options_((max_w, 10_000), NSStringDrawingUsesLineFragmentOrigin)
    text_w, text_h = math.ceil(rect.size.width), math.ceil(rect.size.height)

    pad = int(style.get("box_padding", 24))
    radius = float(style.get("box_radius", 16))
    box_on = bool(style.get("box", False))
    box_color = rgba(style.get("box_color", "#000000"), float(style.get("box_opacity", 0.45)))

    img_w = text_w + (pad*2 if box_on else 0)
    img_h = text_h + (pad*2 if box_on else 0)
    if img_w == 0: img_w = 1
    if img_h == 0: img_h = 1

    rep = NSBitmapImageRep.alloc().initWithBitmapDataPlanes_pixelsWide_pixelsHigh_bitsPerSample_samplesPerPixel_hasAlpha_isPlanar_colorSpaceName_bytesPerRow_bitsPerPixel_(
        None, img_w, img_h, 8, 4, True, False, "NSCalibratedRGBColorSpace", 0, 0)
    ctx = NSGraphicsContext.graphicsContextWithBitmapImageRep_(rep)
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.setCurrentContext_(ctx)

    NSColor.clearColor().set()
    from AppKit import NSRectFill
    NSRectFill(((0,0),(img_w,img_h)))

    if box_on:
        path = NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(((0,0),(img_w,img_h)), radius, radius)
        box_color.set()
        path.fill()
        draw_rect = ((pad, pad),(text_w, text_h))
    else:
        draw_rect = ((0, 0),(text_w, text_h))

    a.drawWithRect_options_(draw_rect, NSStringDrawingUsesLineFragmentOrigin)

    NSGraphicsContext.restoreGraphicsState()

    data = rep.representationUsingType_properties_(NSBitmapImageFileTypePNG, None)
    data.writeToFile_atomically_(str(cached), True)
    return cached

# ---------- Video utilities ----------

def get_video_rotation(video_path):
    """ตรวจสอบ rotation metadata ของวิดีโอ"""
    try:
        # ได้ขนาดวิดีโอ
        cmd_size = ["ffprobe", "-v", "error", "-select_streams", "v:0",
                   "-show_entries", "stream=width,height", "-of", "csv=p=0"]
        result_size = subprocess.run(cmd_size + [str(video_path)], 
                                   capture_output=True, text=True, check=True)
        size_parts = result_size.stdout.strip().split(',')
        if len(size_parts) >= 2 and size_parts[0] and size_parts[1]:
            width, height = int(size_parts[0]), int(size_parts[1])
        else:
            width, height = 0, 0
        
        # ตรวจสอบ rotation metadata หลายวิธี
        rotation = 0
        methods = [
            # Method 1: stream tags
            ["ffprobe", "-v", "error", "-select_streams", "v:0", 
             "-show_entries", "stream_tags=rotate", "-of", "default=nw=1:nk=1"],
            # Method 2: side data
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream_side_data=rotation", "-of", "default=nw=1:nk=1"]
        ]
        
        for cmd in methods:
            try:
                result = subprocess.run(cmd + [str(video_path)], 
                                      capture_output=True, text=True, check=True)
                if result.stdout.strip():
                    rotation_str = result.stdout.strip()
                    if rotation_str.lstrip('-').isdigit():
                        rotation = int(rotation_str)
                        break
            except:
                continue
        
        print(f"📱 {video_path.name}: {width}x{height}, rotation: {rotation}°")
        return rotation, width, height
        
    except Exception as e:
        print(f"⚠️  Could not read video info for {video_path.name}: {e}")
        return 0, 0, 0

# ---------- FFmpeg overlay ----------

def run_ffmpeg_multi_line(infile, outfile, png_files, line_styles, global_style, rotation=0):
    """รองรับการ overlay หลาย line"""
    fps = int(global_style.get("fps", 30))
    br = global_style.get("bitrate", "6M")

    # สร้าง filter chain สำหรับหลาย line
    filter_parts = []
    current_stream = "[0:v]"
    
    for i, (png_file, line_style) in enumerate(zip(png_files, line_styles)):
        y_pos = float(line_style.get("y", 0.12 + i * 0.08))
        input_idx = i + 1  # PNG inputs เริ่มจาก index 1
        
        if i == len(png_files) - 1:
            # Line สุดท้าย ไม่ต้องสร้าง intermediate stream
            filter_parts.append(f"{current_stream}[{input_idx}:v]overlay=(main_w-overlay_w)/2:main_h*{y_pos}")
        else:
            # Line ระหว่าง สร้าง intermediate stream
            output_stream = f"[o{i+1}]"
            filter_parts.append(f"{current_stream}[{input_idx}:v]overlay=(main_w-overlay_w)/2:main_h*{y_pos}{output_stream}")
            current_stream = output_stream

    fc = ";".join(filter_parts)

    # สร้าง command
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    
    # เพิ่ม -autorotate ถ้ามี rotation metadata
    if rotation != 0:
        cmd.append("-autorotate")
        print(f"🔄 Auto-rotating {rotation}° → Portrait")
    
    # เพิ่ม inputs: วิดีโอต้นฉบับ + PNG files
    cmd.extend(["-i", str(infile)])
    for png_file in png_files:
        cmd.extend(["-i", str(png_file)])
    
    cmd.extend([
        "-filter_complex", fc,
        "-map", "0:a?", "-c:a", "copy",
        "-c:v", "h264_videotoolbox", "-b:v", br, "-r", str(fps),
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(outfile)
    ])
    
    print(f"📝 Adding {len(png_files)} text lines")
    subprocess.run(cmd, check=True)

# เก็บฟังก์ชันเดิมไว้เพื่อ backward compatibility
def run_ffmpeg(infile, outfile, png1, png2, s1, s2, global_style, rotation=0):
    """Legacy function - ใช้ run_ffmpeg_multi_line แทน"""
    run_ffmpeg_multi_line(infile, outfile, [png1, png2], [s1, s2], global_style, rotation)

def convert_to_mp4(infile, temp_dir):
    """แปลงไฟล์วิดีโอเป็น MP4 พร้อมจัดการ rotation"""
    temp_file = temp_dir / f"converted_{infile.stem}.mp4"
    
    if temp_file.exists():
        return temp_file
    
    # ตรวจสอบ rotation metadata
    rotation, width, height = get_video_rotation(infile)
    
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    
    # เพิ่ม -autorotate ถ้ามี rotation metadata
    if rotation != 0:
        cmd.append("-autorotate")
        print(f"🔄 Converting & auto-rotating {infile.name} ({rotation}°)")
    else:
        print(f"🔄 Converting {infile.name} to MP4")
    
    cmd.extend([
        "-i", str(infile),
        "-c:v", "h264_videotoolbox", "-b:v", "6M", "-r", "30",
        "-c:a", "aac", "-b:a", "128k",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(temp_file)
    ])
    
    subprocess.run(cmd, check=True)
    return temp_file

def load_style_preset(preset_path):
    """โหลด style preset จากไฟล์"""
    try:
        return orjson.loads(pathlib.Path(preset_path).read_bytes())
    except:
        print(f"⚠️  Could not load preset: {preset_path}")
        return {}

def process_one(root_in, root_out, item, default_style):
    infile = pathlib.Path(root_in)/item["file"]
    outfile = pathlib.Path(root_out)/infile.with_suffix(".mp4").name
    outfile.parent.mkdir(parents=True, exist_ok=True)

    if outfile.exists():
        return (infile.name, "skip")

    # ใช้ style preset เฉพาะวิดีโอ หรือ default
    if "style_preset" in item:
        style = load_style_preset(item["style_preset"])
        print(f"🎨 Using preset: {item['style_preset']} for {infile.name}")
    else:
        style = default_style

    # สร้าง temp directory สำหรับไฟล์แปลง
    temp_dir = HERE / ".temp_convert"
    temp_dir.mkdir(exist_ok=True)
    
    # ตรวจสอบนามสกุลไฟล์
    if infile.suffix.lower() != '.mp4':
        # แปลงเป็น MP4 ก่อน (รวมจัดการ rotation)
        converted_file = convert_to_mp4(infile, temp_dir)
        working_file = converted_file
        rotation = 0  # rotation ถูกจัดการแล้วในขั้นตอนแปลง
    else:
        # ไฟล์ MP4 แล้ว ตรวจสอบ rotation
        rotation, width, height = get_video_rotation(infile)
        working_file = infile
    
    # สร้าง text lines และ styles (รองรับหลาย line)
    global_style = style.get("global", {})
    text_lines = []
    line_styles = []
    png_files = []
    
    # ตรวจหา line1, line2, line3, ... ในข้อมูล
    line_num = 1
    while f"line{line_num}" in item:
        text = item[f"line{line_num}"]
        line_style_key = f"line{line_num}"
        
        # ใช้ style เฉพาะ line หรือ fallback ไป line1
        if line_style_key in style:
            line_style = merge_line_style(global_style, style[line_style_key])
        else:
            line_style = merge_line_style(global_style, style.get("line1", {}))
            # ปรับ y position อัตโนมัติสำหรับ line เพิ่มเติม
            base_y = float(style.get("line1", {}).get("y", 0.12))
            line_style["y"] = base_y + (line_num - 1) * 0.08
        
        text_lines.append(text)
        line_styles.append(line_style)
        png_files.append(render_text_png(text, line_style))
        line_num += 1
    
    # ถ้าไม่มี line ใดเลย ใช้ default 2 lines
    if not text_lines:
        text_lines = [item.get("line1", ""), item.get("line2", "")]
        line_styles = [
            merge_line_style(global_style, style.get("line1", {})),
            merge_line_style(global_style, style.get("line2", {}))
        ]
        png_files = [
            render_text_png(text_lines[0], line_styles[0]),
            render_text_png(text_lines[1], line_styles[1])
        ]

    run_ffmpeg_multi_line(working_file, outfile, png_files, line_styles, global_style, rotation)
    
    # ลบไฟล์ temp หลังประมวลผลเสร็จ
    if working_file != infile and working_file.exists():
        working_file.unlink()
    
    return (infile.name, "ok")

def cleanup_temp_files():
    """ทำความสะอาดไฟล์ temp"""
    temp_dir = HERE / ".temp_convert"
    if temp_dir.exists():
        for temp_file in temp_dir.glob("*"):
            temp_file.unlink()
        temp_dir.rmdir()
        print("🧹 Cleaned up temporary files")

def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--in_dir", default="in")
    p.add_argument("--out_dir", default="out")
    p.add_argument("--map", default="map.json")
    p.add_argument("--style", default="style.json")
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--keep-temp", action="store_true", help="Keep temporary converted files")
    args = p.parse_args()

    clips = orjson.loads(pathlib.Path(args.map).read_bytes()).get("clips", [])
    style = orjson.loads(pathlib.Path(args.style).read_bytes())

    results = {"ok": 0, "skip": 0, "error": 0}
    
    try:
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            futs = [ex.submit(process_one, args.in_dir, args.out_dir, it, style) for it in clips]
            for fut in tqdm(as_completed(futs), total=len(futs), desc="Processing videos"):
                try:
                    filename, status = fut.result()
                    results[status] += 1
                    if status == "error":
                        print(f"ERROR processing {filename}")
                except Exception as e:
                    results["error"] += 1
                    print(f"ERROR: {e}")
    finally:
        # ทำความสะอาดไฟล์ temp เมื่อเสร็จสิ้น
        if not args.keep_temp:
            cleanup_temp_files()
    
    print(f"\nResults: {results['ok']} processed, {results['skip']} skipped, {results['error']} errors")

if __name__ == "__main__":
    main()