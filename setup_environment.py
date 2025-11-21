#!/usr/bin/env python3
import subprocess
import sys
import os

def setup_environment():
    """Setup the environment for Android APK cloning"""
    print("Setting up Android APK Cloning Environment...")
    
    # Install Python dependencies
    print("Installing Python dependencies...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
    
    # Install Playwright browsers (for web view analysis if needed)
    print("Installing Playwright browsers...")
    subprocess.run([sys.executable, "-m", "playwright", "install"])
    
    print("\nEnvironment setup complete!")
    print("\nAdditional requirements for full functionality:")
    print("1. Android SDK (for APK building)")
    print("2. Java JDK 8 or later")
    print("3. Gradle (for project building)")
    print("4. apktool (for APK analysis - optional but recommended)")
    print("\nFor APK analysis only (without building), the current setup is sufficient.")

if __name__ == "__main__":
    setup_environment()