import os
import json
import zipfile
import subprocess
import tempfile
import shutil
from datetime import datetime
from androguard.misc import AnalyzeAPK

class FlutterAPKCloner:
    def __init__(self):
        self.temp_dirs = []
    
    def analyze_apk(self, apk_path, output_dir):
        """Step 1: Analyze the APK"""
        print("🔍 Step 1: Analyzing APK...")
        os.makedirs(output_dir, exist_ok=True)
        
        if not os.path.exists(apk_path):
            raise FileNotFoundError(f"APK not found: {apk_path}")
        
        # Analyze with androguard
        a, d, dx = AnalyzeAPK(apk_path)
        
        app_info = {
            'package_name': a.get_package(),
            'main_activity': a.get_main_activity(),
            'activities': a.get_activities(),
            'permissions': a.get_permissions(),
            'version_name': a.get_androidversion_name(),
            'version_code': a.get_androidversion_code(),
            'app_type': 'flutter'  # We'll assume it's Flutter for now
        }
        
        # Save analysis
        analysis_file = os.path.join(output_dir, "apk_analysis.json")
        with open(analysis_file, 'w') as f:
            json.dump(app_info, f, indent=2)
        
        print(f"✅ Analysis saved: {analysis_file}")
        return app_info
    
    def generate_flutter_project(self, app_info, app_name):
        """Step 2: Generate Flutter project"""
        print("🛠️  Step 2: Generating Flutter project...")
        
        files = {
            "pubspec.yaml": self._generate_pubspec(app_name),
            "lib/main.dart": self._generate_main_dart(app_info),
            "android/app/src/main/AndroidManifest.xml": self._generate_android_manifest(app_info),
            "README.md": self._generate_readme(app_name, app_info)
        }
        
        # Create ZIP
        safe_name = app_name.replace(" ", "_")
        zip_path = f"{safe_name}_flutter_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
        
        with zipfile.ZipFile(zip_path, "w") as z:
            for path, content in files.items():
                z.writestr(path, content)
        
        print(f"✅ Project generated: {zip_path}")
        return zip_path
    
    def build_apk(self, flutter_zip_path, output_apk_path):
        """Step 3: Build APK from Flutter project"""
        print("🏗️  Step 3: Building APK...")
    
        # Extract project
        extract_dir = tempfile.mkdtemp(prefix="flutter_build_")
        self.temp_dirs.append(extract_dir)
    
        with zipfile.ZipFile(flutter_zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
    
        try:
            # Build with Flutter using correct full path
            original_dir = os.getcwd()
            os.chdir(extract_dir)
        
            # Use your exact Flutter path
            flutter_cmd = r"C:\flutter\flutter\bin\flutter.bat"
        
            if not os.path.exists(flutter_cmd):
                raise RuntimeError(f"Flutter not found at: {flutter_cmd}")
        
            print(f"✅ Using Flutter: {flutter_cmd}")
        
            print("📦 Installing dependencies...")
            result = subprocess.run([flutter_cmd, "pub", "get"], capture_output=True, text=True, shell=True)
            if result.returncode != 0:
                print(f"⚠️  Dependencies warning: {result.stderr}")
        
            print("🔨 Building APK...")
            result = subprocess.run([flutter_cmd, "build", "apk", "--release"], capture_output=True, text=True, shell=True)
            if result.returncode != 0:
                raise RuntimeError(f"Build failed: {result.stderr}")
        
            # Find APK
            built_apk = os.path.join(extract_dir, "build", "app", "outputs", "flutter-apk", "app-release.apk")
            if os.path.exists(built_apk):
                shutil.copy(built_apk, output_apk_path)
                os.chdir(original_dir)
                print(f"✅ APK built successfully: {output_apk_path}")
                return output_apk_path
            else:
                raise FileNotFoundError("APK not found after build")
            
        except Exception as e:
            os.chdir(original_dir)
            raise e
    
    def _generate_pubspec(self, app_name):
        return f"""name: {app_name.lower()}
    description: Generated Flutter App
    publish_to: 'none'
    version: 1.0.0+1

    environment:
        sdk: '>=3.0.0 <4.0.0'

    dependencies:
        flutter:
            sdk: flutter
    cupertino_icons: ^1.0.2

    dev_dependencies:
        flutter_test:
            sdk: flutter
        flutter_lints: ^3.0.0

    flutter:
        uses-material-design: true
"""
    
    def _generate_main_dart(self, app_info):
        return """import 'package:flutter/material.dart';

void main() => runApp(MyApp());

class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Generated App',
      home: Scaffold(
        appBar: AppBar(title: Text('Cloned App')),
        body: Center(
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Text('Hello from AI Cloner!', style: TextStyle(fontSize: 24)),
              SizedBox(height: 20),
              ElevatedButton(
                onPressed: () {},
                child: Text('Click Me'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
"""
    
    def _generate_android_manifest(self, app_info):
        package = app_info.get('package_name', 'com.example.clonedapp')
        return f'''<?xml version="1.0" encoding="utf-8"?>
    <manifest xmlns:android="http://schemas.android.com/apk/res/android"
        package="{package}">
        <application
            android:label="Cloned App"
            android:icon="@mipmap/ic_launcher">
            <activity
                android:name=".MainActivity"
                android:exported="true"
                android:theme="@style/LaunchTheme"
                android:configChanges="orientation|keyboardHidden|keyboard|screenSize|smallestScreenSize|locale|layoutDirection|fontScale|screenLayout|density|uiMode"
                android:hardwareAccelerated="true"
                android:windowSoftInputMode="adjustResize">
                <intent-filter>
                    <action android:name="android.intent.action.MAIN" />
                    <category android:name="android.intent.category.LAUNCHER" />
                </intent-filter>
            </activity>
        </application>
    </manifest>
    '''
    
    def _generate_readme(self, app_name, app_info):
        return f"""# {app_name}
Generated by Android App AI Cloner

## Original App
- Package: {app_info.get('package_name', 'Unknown')}
- Main Activity: {app_info.get('main_activity', 'Unknown')}

## Build Instructions
1. Extract this ZIP
2. Run: flutter pub get
3. Run: flutter build apk --release
"""

    def run_complete_pipeline(self, apk_path, output_dir, app_name):
        """Run the complete cloning pipeline"""
        print("🚀 Starting Complete APK Cloning Pipeline...")
        print("=" * 50)
        
        # Step 1: Analyze
        app_info = self.analyze_apk(apk_path, output_dir)
        
        # Step 2: Generate project
        project_zip = self.generate_flutter_project(app_info, app_name)
        
        # Step 3: Build APK
        final_apk = os.path.join(output_dir, f"{app_name}.apk")
        try:
            built_apk = self.build_apk(project_zip, final_apk)
            print(f"🎉 SUCCESS! APK created: {built_apk}")
        except Exception as e:
            print(f"⚠️  APK build failed: {e}")
            print("💡 You can still use the project ZIP with Android Studio")
            built_apk = None
        
        print("=" * 50)
        return {
            'analysis': os.path.join(output_dir, "apk_analysis.json"),
            'project': project_zip,
            'apk': built_apk
        }

def main():
    cloner = FlutterAPKCloner()
    
    # Use your APK file
    apk_path = "app-release.apk"  # Change if needed
    output_dir = "cloned_output"
    app_name = "MyClonedApp"
    
    if not os.path.exists(apk_path):
        print(f"❌ APK file not found: {apk_path}")
        print("💡 Please make sure 'app-release.apk' is in the current directory")
        return
    
    results = cloner.run_complete_pipeline(apk_path, output_dir, app_name)
    
    if results['apk']:
        print(f"\n🎊 Pipeline completed successfully!")
        print(f"📱 Your cloned APK: {results['apk']}")
    else:
        print(f"\n📁 Project generated: {results['project']}")

if __name__ == "__main__":
    main()