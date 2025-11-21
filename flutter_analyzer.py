import os
import json
import zipfile
from androguard.misc import AnalyzeAPK

class FlutterAPKAnalyzer:
    def __init__(self):
        pass
    
    def analyze_flutter_apk(self, apk_path, output_dir):
        """Analyze Flutter APK with specialized approach"""
        print("🔍 Analyzing Flutter APK...")
        
        os.makedirs(output_dir, exist_ok=True)
        
        # Basic APK analysis
        a, d, dx = AnalyzeAPK(apk_path)
        
        # Extract basic info
        basic_info = {
            'app_type': 'flutter',
            'package_name': a.get_package(),
            'version_name': a.get_androidversion_name(),
            'version_code': a.get_androidversion_code(),
            'main_activity': a.get_main_activity(),
            'activities': a.get_activities(),
            'permissions': a.get_permissions(),
            'flutter_assets': self.extract_flutter_assets(apk_path),
            'native_libs': self.extract_native_libs(apk_path)
        }
        
        # Save results
        output_file = os.path.join(output_dir, "flutter_analysis.json")
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(basic_info, f, indent=2)
        
        print(f"✅ Flutter analysis complete: {output_file}")
        return basic_info
    
    def extract_flutter_assets(self, apk_path):
        """Extract Flutter-specific assets"""
        assets = []
        try:
            with zipfile.ZipFile(apk_path, 'r') as z:
                for name in z.namelist():
                    if 'flutter_assets' in name or 'libflutter' in name or 'libapp' in name:
                        assets.append(name)
        except Exception as e:
            print(f"Error extracting assets: {e}")
        
        return assets
    
    def extract_native_libs(self, apk_path):
        """Extract native library information"""
        libs = {}
        try:
            with zipfile.ZipFile(apk_path, 'r') as z:
                for name in z.namelist():
                    if name.startswith('lib/'):
                        arch = name.split('/')[1] if '/' in name else 'unknown'
                        if arch not in libs:
                            libs[arch] = []
                        libs[arch].append(name)
        except Exception as e:
            print(f"Error extracting libs: {e}")
        
        return libs

def main():
    analyzer = FlutterAPKAnalyzer()
    result = analyzer.analyze_flutter_apk(
        "app-release.apk", 
        "./flutter_analysis"
    )
    
    print(f"📦 Package: {result['package_name']}")
    print(f"🎯 Main Activity: {result['main_activity']}")
    print(f"🔐 Permissions: {len(result['permissions'])}")
    print(f"📱 Activities: {len(result['activities'])}")
    print(f"🖼️  Flutter assets: {len(result['flutter_assets'])}")

if __name__ == "__main__":
    main()