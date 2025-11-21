import shutil
import os
import sys

def check_flutter_better():
    print("🔍 Checking Flutter with different methods...")
    
    # Method 1: Check if flutter command exists in PATH
    flutter_path = shutil.which('flutter')
    print(f"Flutter path from shutil.which: {flutter_path}")
    
    # Method 2: Direct subprocess without shell
    try:
        import subprocess
        result = subprocess.run(['flutter', '--version'], 
                              capture_output=True, text=True, timeout=10)
        print(f"Direct subprocess - Return code: {result.returncode}")
        if result.returncode == 0:
            print("✅ Flutter found via direct subprocess")
            return True
    except Exception as e:
        print(f"Direct subprocess failed: {e}")
    
    # Method 3: Try with full path (common Flutter locations)
    common_paths = [
        os.path.join(os.environ.get('USERPROFILE', ''), 'flutter', 'bin', 'flutter'),
        'C:\\flutter\\bin\\flutter',
        'C:\\src\\flutter\\bin\\flutter'
    ]
    
    for path in common_paths:
        if os.path.exists(path + '.bat') or os.path.exists(path + '.exe'):
            print(f"✅ Flutter found at: {path}")
            return True
    
    return False

check_flutter_better()