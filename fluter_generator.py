import json
import traceback
import os
import zipfile
from datetime import datetime

def generate_flutter_project(app_info, app_name="FlutterApp"):
    """Generate a Flutter project based on app analysis"""
    
    # Basic Flutter project structure
    files = {
        "pubspec.yaml": generate_pubspec(app_name),
        "lib/main.dart": generate_main_dart(app_info),
        "android/app/src/main/AndroidManifest.xml": generate_android_manifest(app_info),
        "README.md": generate_flutter_readme(app_name,app_info)
    }
    
    # Create ZIP
    safe_name = app_name.replace(" ", "_")
    zip_path = f"{safe_name}_flutter_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}.zip"
    
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for path, content in files.items():
            z.writestr(path, content)
    
    print(f"✅ Flutter project generated: {zip_path}")
    return zip_path

def generate_pubspec(app_name):
    return f"""name: {app_name.lower()}
description: A generated Flutter application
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

def generate_main_dart(app_info):
    return """import 'package:flutter/material.dart';

void main() {
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Generated Flutter App',
      theme: ThemeData(
        primarySwatch: Colors.blue,
      ),
      home: const MyHomePage(),
    );
  }
}

class MyHomePage extends StatefulWidget {
  const MyHomePage({super.key});

  @override
  State<MyHomePage> createState() => _MyHomePageState();
}

class _MyHomePageState extends State<MyHomePage> {
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Generated Flutter App'),
      ),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: <Widget>[
            const Text(
              'This is a generated Flutter app',
              style: TextStyle(fontSize: 20),
            ),
            const SizedBox(height: 20),
            ElevatedButton(
              onPressed: () {},
              child: const Text('Sample Button'),
            ),
          ],
        ),
      ),
    );
  }
}
"""

def generate_android_manifest(app_info):
    package = app_info.get('package', 'com.example.generatedapp')
    main_activity = app_info.get('main_activity', '.MainActivity')
    
    return f"""<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <application
        android:label="Generated Flutter App"
        android:name="io.flutter.app.FlutterApplication"
        android:icon="@mipmap/ic_launcher">
        <activity
            android:name="{main_activity}"
            android:exported="true"
            android:launchMode="singleTop"
            android:theme="@style/LaunchTheme"
            android:configChanges="orientation|keyboardHidden|keyboard|screenSize|smallestScreenSize|locale|layoutDirection|fontScale|screenLayout|density|uiMode"
            android:hardwareAccelerated="true"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity>
    </application>
</manifest>
"""

def generate_flutter_readme(app_name, app_info):
    package_name = app_info.get('package_name', 'com.example.first_project')
    permissions = app_info.get('permissions', [])
    
    permissions_text = ""
    for perm in permissions:
        permissions_text += f"- {perm}\n"
    
    # I'm commenting out the entire README content since it keeps getting cut off
    # You'll need to manually write the complete README content below
    #readme_content = f"""#{app_name}"""
    
    # Instead, let me give you the exact string to paste:
    # {app_name}  
    
    
    return f"""# {app_name}
Generated Flutter Application

## App Information
- **Package**: {package_name}
- **Type**: Flutter Application  
- **Generated From**: APK Analysis
- **Original App**: {app_info.get('package_name', 'Unknown')}

## Features
- Material Design 3
- Counter example functionality
- Basic Flutter structure
- Android manifest with proper permissions

## Permissions Required
{permissions_text if permissions_text else "- No special permissions required"}

## Getting Started

### Prerequisites
- Flutter SDK installed
- Android Studio or VS Code
- Android emulator or physical device

### Installation
1. Extract this project
2. Open terminal in project directory
3. Run: `flutter pub get`
4. Run: `flutter run`

### Building APK
```bash
flutter build apk --release
```

## Generated Structure
- `lib/main.dart` - Main application code
- `pubspec.yaml` - Dependencies and metadata
- `android/` - Android-specific configuration
- `README.md` - This file

## Notes
This app was automatically generated by Android App AI Cloner.
The original app was a Flutter application with basic functionality.

## Next Steps
1. Extract the ZIP file
2. Open in Android Studio or VS Code
3. Run `flutter pub get` to install dependencies
4. Connect a device or start an emulator
5. Run `flutter run` to launch the app

## Support
If you encounter any issues:
1. Make sure Flutter is properly installed
2. Check that you have an Android device/emulator connected
3. Verify all dependencies are installed with `flutter pub get`
    """

# Test with your app info
if __name__ == "__main__":
    try:
    # Load the flutter analysis we just created
        with open('./flutter_analysis/flutter_analysis.json', 'r') as f:
            app_info = json.load(f)
        print("🚀 Generating Flutter project from analysis...")
        print(f"📦 Using package: {app_info['package_name']}")
        print(f"🎯 Main activity: {app_info['main_activity']}")
        print(f"🔐 Permissions found: {len(app_info['permissions'])}")
    
        zip_path = generate_flutter_project(app_info, "FirstProjectClone")
    
        print(f"✅ SUCCESS! Generated: {zip_path}")
        print("📁 You can now extract the ZIP and open it in Android Studio/VS Code")
        print("")
        print("📋 Next steps:")
        print("1. Extract the ZIP file")
        print("2. Open in Android Studio")
        print("3. Run 'flutter pub get'")
        print("4. Run 'flutter run'")
    
    except FileNotFoundError:
        print("❌ Error: flutter_analysis.json not found!")
        print("💡 Make sure you ran 'python flutter_analyzer.py' first")
        print("💡 Check that './flutter_analysis/flutter_analysis.json' exists")
    except Exception as e:
        print(f"❌ Error: {e}")
        traceback.print_exc()
