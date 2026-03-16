#!/usr/bin/env python3
"""
Certificate Manager Launcher Script
Run this script to start the Certificate Manager application
"""

import sys
import os
import subprocess

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 7):
        print("❌ Python 3.7 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python {sys.version.split()[0]} detected")
    return True

def check_requirements():
    """Check if required packages are installed"""
    try:
        import PySide6
        print("✅ PySide6 is available")
        return True
    except ImportError:
        print("❌ PySide6 not found")
        return False

def install_requirements():
    """Install required packages"""
    print("Installing required packages...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True, text=True)
        print("✅ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install requirements: {e}")
        return False

def main():
    """Main function"""
    print("🔐 Certificate Manager Launcher")
    print("=" * 40)
    
    # Check Python version
    if not check_python_version():
        input("Press Enter to exit...")
        return
    
    # Check requirements
    if not check_requirements():
        print("\nAttempting to install requirements...")
        if not install_requirements():
            print("Please install requirements manually: pip install -r requirements.txt")
            input("Press Enter to exit...")
            return
    
    # Check if main file exists
    main_file = "certificate_manager.py"
    if not os.path.exists(main_file):
        print(f"❌ {main_file} not found")
        input("Press Enter to exit...")
        return
    
    # Run the application
    print(f"\n🚀 Starting Certificate Manager...")
    try:
        subprocess.run([sys.executable, main_file])
    except KeyboardInterrupt:
        print("\n👋 Application closed by user")
    except Exception as e:
        print(f"❌ Error running application: {e}")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
