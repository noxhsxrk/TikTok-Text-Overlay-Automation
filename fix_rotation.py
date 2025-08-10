#!/usr/bin/env python3
"""
เครื่องมือสำหรับแก้ไขปัญหา rotation ของไฟล์ .MOV จาก iPhone/iPad
"""
import subprocess
import pathlib
import sys

def detect_rotation_method(video_path):
    """ตรวจสอบวิธีการ detect rotation ที่ดีที่สุด"""
    methods = [
        # Method 1: ตรวจสอบ stream tags
        ["ffprobe", "-v", "error", "-select_streams", "v:0", 
         "-show_entries", "stream_tags=rotate", "-of", "default=nw=1:nk=1"],
        
        # Method 2: ตรวจสอบ format tags  
        ["ffprobe", "-v", "error", "-show_entries", "format_tags=rotate", 
         "-of", "default=nw=1:nk=1"],
         
        # Method 3: ตรวจสอบ side data
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream_side_data=rotation", "-of", "default=nw=1:nk=1"]
    ]
    
    for i, cmd in enumerate(methods, 1):
        try:
            result = subprocess.run(cmd + [str(video_path)], 
                                  capture_output=True, text=True, check=True)
            if result.stdout.strip():
                rotation = result.stdout.strip()
                print(f"Method {i} found rotation: {rotation}")
                return int(rotation) if rotation.isdigit() or rotation.lstrip('-').isdigit() else 0
        except:
            continue
    
    return 0

def get_video_dimensions(video_path):
    """ได้ขนาดวิดีโอ"""
    try:
        cmd = ["ffprobe", "-v", "error", "-select_streams", "v:0",
               "-show_entries", "stream=width,height", "-of", "csv=p=0"]
        result = subprocess.run(cmd + [str(video_path)], 
                              capture_output=True, text=True, check=True)
        width, height = map(int, result.stdout.strip().split(','))
        return width, height
    except:
        return 0, 0

def analyze_video(video_path):
    """วิเคราะห์วิดีโอและแนะนำการแก้ไข"""
    video_path = pathlib.Path(video_path)
    
    print(f"🔍 Analyzing: {video_path.name}")
    
    width, height = get_video_dimensions(video_path)
    rotation = detect_rotation_method(video_path)
    
    print(f"   📐 Dimensions: {width}x{height}")
    print(f"   🔄 Rotation: {rotation}°")
    
    # ตรวจสอบว่าเป็นแนวตั้งหรือแนวนอน
    if width > height:
        orientation = "แนวนอน (Landscape)"
        if rotation in [90, 270, -90]:
            print(f"   📱 Status: {orientation} แต่มี rotation metadata → จะกลายเป็นแนวตั้งหลังประมวลผล")
            return "needs_rotation_fix"
        else:
            print(f"   📱 Status: {orientation} → ไม่เหมาะสำหรับ TikTok")
            return "landscape"
    else:
        orientation = "แนวตั้ง (Portrait)"
        print(f"   📱 Status: {orientation} → เหมาะสำหรับ TikTok ✅")
        return "portrait"

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 fix_rotation.py <video_file_or_directory>")
        print("Example: python3 fix_rotation.py in/")
        sys.exit(1)
    
    path = pathlib.Path(sys.argv[1])
    
    if path.is_file():
        analyze_video(path)
    elif path.is_dir():
        video_files = []
        for ext in ['*.mp4', '*.MP4', '*.mov', '*.MOV', '*.avi', '*.AVI', '*.mkv', '*.MKV', '*.m4v', '*.M4V']:
            video_files.extend(path.glob(ext))
        
        if not video_files:
            print(f"No video files found in {path}")
            return
        
        print(f"Found {len(video_files)} video files:\n")
        
        stats = {"portrait": 0, "landscape": 0, "needs_rotation_fix": 0}
        
        for video_file in sorted(video_files):
            result = analyze_video(video_file)
            stats[result] += 1
            print()
        
        print("="*50)
        print("📊 Summary:")
        print(f"   ✅ Portrait (ready for TikTok): {stats['portrait']}")
        print(f"   ⚠️  Landscape (not suitable): {stats['landscape']}")
        print(f"   🔄 Needs rotation fix: {stats['needs_rotation_fix']}")
        
        if stats['needs_rotation_fix'] > 0:
            print(f"\n💡 Tip: ระบบ batch_overlay.py จะจัดการ rotation อัตโนมัติ")
            print(f"   ไฟล์ที่มี rotation metadata จะถูกหมุนให้เป็นแนวตั้งโดยอัตโนมัติ")
    else:
        print(f"Path not found: {path}")

if __name__ == "__main__":
    main()