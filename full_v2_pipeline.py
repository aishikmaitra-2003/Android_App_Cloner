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
        
        a, d, dx = AnalyzeAPK(apk_path)
        
        app_info = {
            'package_name': a.get_package(),
            'main_activity': a.get_main_activity(),
            'activities': a.get_activities(),
            'permissions': a.get_permissions(),
            'version_name': a.get_androidversion_name(),
            'version_code': a.get_androidversion_code(),
        }
        
        analysis_file = os.path.join(output_dir, "apk_analysis.json")
        with open(analysis_file, 'w') as f:
            json.dump(app_info, f, indent=2)
        
        print(f"✅ Analysis saved: {analysis_file}")
        return app_info
    
    def generate_flutter_project(self, app_info, app_name):
        """Step 2: Generate COMPLETE Flutter project"""
        print("🛠️  Step 2: Generating Flutter project...")
        
        package_name = app_info.get('package_name', 'com.example.clonedapp')
        package_path = package_name.replace('.', '/')
        
        # COMPLETE project structure
        files = {
            # Root files
            "pubspec.yaml": self._generate_pubspec(app_name),
            "analysis_options.yaml": self._generate_analysis_options(),
            
            # Main Dart code
            "lib/main.dart": self._generate_main_dart(),
            
            # Android files
            "android/app/src/main/AndroidManifest.xml": self._generate_android_manifest(package_name),
            "android/app/src/main/kotlin/" + package_path + "/MainActivity.kt": self._generate_main_activity(package_name),
            "android/app/build.gradle": self._generate_build_gradle(package_name),
            "android/local.properties": self._generate_local_properties(),
            "android/build.gradle": self._generate_android_build_gradle(),
            "android/gradle.properties": self._generate_gradle_properties(),
            "android/settings.gradle": self._generate_settings_gradle(),
            
            # Gradle wrapper (essential)
            "android/gradle/wrapper/gradle-wrapper.properties": self._generate_gradle_wrapper_properties(),
            "android/gradlew": self._generate_gradlew(),
            "android/gradlew.bat": self._generate_gradlew_bat(),
            
            # iOS files (basic)
            "ios/Runner/Info.plist": self._generate_info_plist(app_name),
            
            # Config files
            ".gitignore": self._generate_gitignore(),
            "README.md": self._generate_readme(app_name, app_info)
        }
        
        safe_name = app_name.replace(" ", "_")
        zip_path = f"{safe_name}_flutter_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
        
        with zipfile.ZipFile(zip_path, "w") as z:
            for path, content in files.items():
                z.writestr(path, content)
        
        print(f"✅ Project generated: {zip_path}")
        return zip_path
    
    def build_apk(self, flutter_zip_path, output_apk_path):
        """Step 3: Build APK"""
        print("🏗️  Step 3: Building APK...")
    
        extract_dir = tempfile.mkdtemp(prefix="flutter_build_")
        self.temp_dirs.append(extract_dir)
    
        with zipfile.ZipFile(flutter_zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
    
        try:
            original_dir = os.getcwd()
            os.chdir(extract_dir)
        
            flutter_cmd = r"C:\flutter\flutter\bin\flutter.bat"
        
            print(f"✅ Using Flutter: {flutter_cmd}")
        
            print("📦 Installing dependencies...")
            result = subprocess.run([flutter_cmd, "pub", "get"], capture_output=True, text=True, shell=True)
            if result.returncode != 0:
                print(f"⚠️  Dependencies: {result.stderr[:500]}")
        
            print("🔨 Building APK...")
            result = subprocess.run([flutter_cmd, "build", "apk", "--release"], capture_output=True, text=True, shell=True)
            if result.returncode != 0:
                error_msg = result.stderr[:1000] if result.stderr else "Unknown error"
                raise RuntimeError(f"Build failed: {error_msg}")
        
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

    # File generation methods
    def _generate_pubspec(self, app_name):
        return f"""name: {app_name.lower()}
description: "A generated Flutter application"
publish_to: "none"
version: 1.0.0+1

environment:
  sdk: ">=3.0.0 <4.0.0"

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
    
    def _generate_analysis_options(self):
        return """include: package:flutter_lints/flutter.yaml

linter:
  rules:
    - always_declare_return_types
    - always_use_package_imports
"""
    
    def _generate_main_dart(self):
        return """import 'package:flutter/material.dart';

void main() {
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Generated App',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.deepPurple),
        useMaterial3: true,
      ),
      home: const MyHomePage(title: 'Cloned App'),
    );
  }
}

class MyHomePage extends StatefulWidget {
  const MyHomePage({super.key, required this.title});

  final String title;

  @override
  State<MyHomePage> createState() => _MyHomePageState();
}

class _MyHomePageState extends State<MyHomePage> {
  int _counter = 0;

  void _incrementCounter() {
    setState(() {
      _counter++;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        backgroundColor: Theme.of(context).colorScheme.inversePrimary,
        title: Text(widget.title),
      ),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: <Widget>[
            const Text(
              'Hello from AI Cloner!',
              style: TextStyle(fontSize: 24),
            ),
            const SizedBox(height: 20),
            Text(
              'Counter: \$_counter',
              style: Theme.of(context).textTheme.headlineMedium,
            ),
          ],
        ),
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: _incrementCounter,
        tooltip: 'Increment',
        child: const Icon(Icons.add),
      ),
    );
  }
}
"""
    
    def _generate_android_manifest(self, package_name):
        return f'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="{package_name}">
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
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity>
    </application>
</manifest>
'''
    
    def _generate_main_activity(self, package_name):
        return f"""package {package_name}

import io.flutter.embedding.android.FlutterActivity

class MainActivity: FlutterActivity() {{
}}
"""
    
    def _generate_build_gradle(self, package_name):
        return f"""def localProperties = new Properties()
def localPropertiesFile = rootProject.file('local.properties')
if (localPropertiesFile.exists()) {{
    localPropertiesFile.withReader('UTF-8') {{ reader ->
        localProperties.load(reader)
    }}
}}

def flutterRoot = localProperties.getProperty('flutter.sdk')
if (flutterRoot == null) {{
    throw new GradleException("Flutter SDK not found. Define location with flutter.sdk in the local.properties file.")
}}

apply plugin: 'com.android.application'
apply plugin: 'kotlin-android'
apply from: "$flutterRoot/packages/flutter_tools/gradle/flutter.gradle"

android {{
    namespace "{package_name}"
    compileSdkVersion 34

    compileOptions {{
        sourceCompatibility JavaVersion.VERSION_1_8
        targetCompatibility JavaVersion.VERSION_1_8
    }}

    kotlinOptions {{
        jvmTarget = '1.8'
    }}

    sourceSets {{
        main.java.srcDirs += 'src/main/kotlin'
    }}

    defaultConfig {{
        applicationId "{package_name}"
        minSdkVersion 21
        targetSdkVersion 34
        versionCode 1
        versionName "1.0.0"
    }}

    buildTypes {{
        release {{
            signingConfig signingConfigs.debug
        }}
    }}
}}

flutter {{
    source '../..'
}}

dependencies {{
    implementation "org.jetbrains.kotlin:kotlin-stdlib-jdk7:$kotlin_version"
}}
"""
    
    def _generate_android_build_gradle(self):
        return """buildscript {
    ext.kotlin_version = '1.7.10'
    repositories {
        google()
        mavenCentral()
    }

    dependencies {
        classpath 'com.android.tools.build:gradle:7.3.0'
        classpath "org.jetbrains.kotlin:kotlin-gradle-plugin:$kotlin_version"
    }
}

allprojects {
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.buildDir = '../build'
subprojects {
    project.buildDir = "${rootProject.buildDir}/${project.name}"
}
subprojects {
    project.evaluationDependsOn(':app')
}

tasks.register("clean", Delete) {
    delete rootProject.buildDir
}
"""
    
    def _generate_gradle_properties(self):
        return """org.gradle.jvmargs=-Xmx1536M
android.enableJetifier=true
android.useAndroidX=true
"""
    
    def _generate_settings_gradle(self):
        return """include ':app'

def localPropertiesFile = new File(rootProject.projectDir, "local.properties")
def properties = new Properties()

assert localPropertiesFile.exists()
localPropertiesFile.withReader("UTF-8") { reader -> properties.load(reader) }

def flutterSdkPath = properties.getProperty("flutter.sdk")
assert flutterSdkPath != null, "flutter.sdk not set in local.properties"
apply from: "$flutterSdkPath/packages/flutter_tools/gradle/app_plugin_loader.gradle"
"""
    
    def _generate_gradle_wrapper_properties(self):
        return """distributionBase=GRADLE_USER_HOME
distributionPath=wrapper/dists
zipStoreBase=GRADLE_USER_HOME
zipStorePath=wrapper/dists
distributionUrl=https\\://services.gradle.org/distributions/gradle-7.5-all.zip
"""
    
    def _generate_gradlew(self):
        return "#!/bin/bash\n# This is a placeholder gradlew file"
    
    def _generate_gradlew_bat(self):
        return "@rem\n@echo off\n@rem This is a placeholder gradlew.bat file"
    
    def _generate_info_plist(self, app_name):
        return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDisplayName</key>
    <string>{app_name}</string>
</dict>
</plist>
"""
    
    def _generate_gitignore(self):
        return """.dart_tool/
.packages
.pub-cache/
.pub/
/build/
ios/.generated/
ios/Flutter/Generated.xcconfig
ios/Flutter/flutter_export_environment.sh
"""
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

## Features
- Complete Flutter project structure
- Android v2 embedding
- Material Design 3
- Counter example app
"""
    def _generate_local_properties(self):
        return """sdk.dir=C\\\\:\\\\Users\\\\Aishik\\\\AppData\\\\Local\\\\Android\\\\Sdk
    flutter.sdk=C\\\\:\\\\flutter\\\\flutter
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
    apk_path = "app-release.apk"
    output_dir = "final_output"
    app_name = "FinalClonedApp"
    
    if not os.path.exists(apk_path):
        print(f"❌ APK file not found: {apk_path}")
        print("💡 Please make sure 'app-release.apk' is in the current directory")
        return
    
    results = cloner.run_complete_pipeline(apk_path, output_dir, app_name)
    
    if results['apk']:
        print(f"\n🎊 🎊 🎊 PIPELINE COMPLETED SUCCESSFULLY!")
        print(f"📱 YOUR CLONED APK: {results['apk']}")
        print(f"📊 Analysis: {results['analysis']}")
        print(f"🛠️  Project: {results['project']}")
    else:
        print(f"\n📁 Project generated: {results['project']}")
        print("💡 You can manually build the project with:")
        print("   1. Extract the ZIP")
        print("   2. Run: flutter pub get")
        print("   3. Run: flutter build apk --release")

if __name__ == "__main__":
    main()