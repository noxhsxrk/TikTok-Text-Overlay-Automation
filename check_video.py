#!/usr/bin/env python3
"""
Quick video checker for TikTok format compliance
"""
import subprocess
import sys
import pathlib

def check_video(video_path):
    """Check video properties"""
    try:
        # Get video info
        cmd = [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=codec_name,width,height,avg_frame_rate,pix_fmt",
            "-of", "csv=p=0", str(video_path)
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        
        parts = result.stdout.strip().split(',')
        if len(parts) >= 5:
            codec, width, height, fps, pix_fmt = parts[:5]
        elif len(parts) >= 4:
            codec, width, height, fps = parts[:4]
            pix_fmt = "unknown"
            
            print(f"📹 Video: {video_path.name}")
            print(f"   Codec: {codec}")
            print(f"   Resolution: {width}x{height}")
            print(f"   Frame Rate: {fps}")
            print(f"   Pixel Format: {pix_fmt}")
            
            # Check if vertical
            if int(width) < int(height):
                print("   ✅ Vertical format")
            else:
                print("   ⚠️  Not vertical format")
            
            # Check format compliance
            if codec == "h264" and pix_fmt == "yuv420p":
                print("   ✅ TikTok compatible format")
            else:
                print("   ⚠️  May need re-encoding for TikTok")
                
        print()
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error checking {video_path.name}: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 check_video.py <video_file_or_directory>")
        sys.exit(1)
    
    path = pathlib.Path(sys.argv[1])
    
    if path.is_file():
        check_video(path)
    elif path.is_dir():
        video_files = list(path.glob("*.mp4")) + list(path.glob("*.mov")) + list(path.glob("*.avi"))
        if not video_files:
            print(f"No video files found in {path}")
            return
        
        for video_file in sorted(video_files):
            check_video(video_file)
    else:
        print(f"Path not found: {path}")

if __name__ == "__main__":
    main()