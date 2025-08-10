#!/usr/bin/env python3
"""
Test script to verify the setup and dependencies
"""
import sys
import subprocess

def check_dependency(name, import_name=None, command=None):
    """Check if a dependency is available"""
    if command:
        try:
            result = subprocess.run(command, capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ {name}: Available")
                return True
            else:
                print(f"❌ {name}: Not found")
                return False
        except FileNotFoundError:
            print(f"❌ {name}: Not found")
            return False
    
    if import_name:
        try:
            __import__(import_name)
            print(f"✅ {name}: Available")
            return True
        except ImportError:
            print(f"❌ {name}: Not available")
            return False

def main():
    print("🔍 Checking TikTok Text Overlay Automation dependencies...\n")
    
    all_good = True
    
    # Check Python version
    if sys.version_info >= (3, 8):
        print(f"✅ Python: {sys.version.split()[0]}")
        if sys.version_info < (3, 11):
            print(f"   ⚠️  Python 3.11+ recommended, but 3.8+ should work")
    else:
        print(f"❌ Python: {sys.version.split()[0]} (need 3.8+)")
        all_good = False
    
    # Check FFmpeg
    all_good &= check_dependency("FFmpeg", command=["ffmpeg", "-version"])
    
    # Check Python packages
    all_good &= check_dependency("orjson", "orjson")
    all_good &= check_dependency("tqdm", "tqdm")
    all_good &= check_dependency("PyObjC Core", "objc")
    all_good &= check_dependency("PyObjC Cocoa", "AppKit")
    all_good &= check_dependency("PyObjC Quartz", "Quartz")
    
    print("\n" + "="*50)
    if all_good:
        print("🎉 All dependencies are ready!")
        print("\nNext steps:")
        print("1. Add your video files to the 'in/' directory")
        print("2. Update map.json with your video-to-text mappings")
        print("3. Run: python3 batch_overlay.py")
    else:
        print("❌ Some dependencies are missing.")
        print("\nInstall missing dependencies:")
        print("brew install ffmpeg python")
        print("python3 -m pip install pyobjc-core pyobjc-framework-Quartz pyobjc-framework-Cocoa orjson tqdm")

if __name__ == "__main__":
    main()