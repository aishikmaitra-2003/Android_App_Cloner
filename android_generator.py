import os
import json
import zipfile
from datetime import datetime
import re

# Try importing ollama, but don't crash if it's not available
try:
    import ollama
    _OLLAMA_AVAILABLE = True
except Exception:
    _OLLAMA_AVAILABLE = False

PROPRIETARY_MARKERS = [
    "instagram", "facebook", "whatsapp", "uber", "airbnb",
    "tiktok", "twitter", "snapchat", "x.com"
]

def likely_proprietary_spec(android_spec):
    """Check if the app appears to be proprietary"""
    # Check package name
    activities = android_spec.get('activities', [])
    for activity in activities:
        activity_name = activity.get('name', '').lower()
        if any(marker in activity_name for marker in PROPRIETARY_MARKERS):
            return True
    
    return False

def sanitize_llm_output(text):
    """
    Strip common surrounding markdown fences and extract the first
    balanced JSON object found in text.
    """
    if not isinstance(text, str):
        raise RuntimeError("LLM returned non-string content")

    # Remove fenced code blocks
    fenced_content = re.search(r"```json\s*([\s\S]*?)```|```([\s\S]*?)```", text, flags=re.IGNORECASE)
    
    if fenced_content:
        text_to_parse = (fenced_content.group(1) or fenced_content.group(2) or "").strip()
    else:
        text_to_parse = text.strip()

    if len(text_to_parse) < 5 and len(text) > 10:
        text_to_parse = text.replace('```', '').strip()

    text_to_parse = text_to_parse.replace('"""', '"')

    # Extract the first balanced JSON object
    start = text_to_parse.find("{")
    if start == -1:
        raise RuntimeError("No JSON object found in LLM output:\n" + text_to_parse[:1000])

    text_to_parse = text_to_parse[start:]
    
    depth = 0
    end_index = -1
    for i in range(len(text_to_parse)):
        ch = text_to_parse[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                end_index = i
                break
    if end_index == -1:
        raise RuntimeError("Could not find end of JSON object in LLM output:\n" + text_to_parse[:1000])

    json_text = text_to_parse[:end_index+1]
    return json_text

def build_prompt_from_spec(android_spec, app_name="GeneratedAndroidApp"):
    """Build prompt for Android app generation"""
    android_json = json.dumps(android_spec, indent=2)[:8000]

    template = (
        "You MUST output ONLY valid JSON.\n"
        "NO markdown. NO ``` blocks. NO commentary. NO triple quotes.\n\n"
        "RULES:\n"
        "- Output a single JSON object with top-level key \"files\".\n"
        "- Each file value MUST be a JSON string containing \\n newlines.\n"
        "- Generate a complete Android project with Kotlin.\n"
        "- Use Material Design 3 components.\n"
        "- Implement the activities and layouts from the spec.\n"
        "- NEVER use markdown formatting.\n"
        "- NEVER wrap code in backticks.\n"
        "- NEVER output extra explanation outside JSON.\n\n"
        "GENERATE THIS ANDROID PROJECT STRUCTURE:\n\n"
        "1. Project Files:\n"
        "   - app/build.gradle.kts (Kotlin DSL)\n"
        "   - build.gradle.kts\n"
        "   - settings.gradle.kts\n"
        "   - gradle.properties\n"
        "\n"
        "2. App Module:\n"
        "   - app/src/main/AndroidManifest.xml\n"
        "   - app/src/main/java/com/example/{app_name}/MainActivity.kt\n"
        "   - app/src/main/res/values/colors.xml\n"
        "   - app/src/main/res/values/strings.xml\n"
        "   - app/src/main/res/values/themes.xml\n"
        "   - app/src/main/res/layout/activity_main.xml\n"
        "   - app/src/main/res/drawable/ic_launcher_foreground.xml\n"
        "\n"
        "3. Additional Activities and Layouts based on the spec\n"
        "\n"
        "ANDROID SPEC FOR CONTEXT:\n"
        + android_json
        + "\n\n"
        "OUTPUT EXACTLY AS JSON:\n"
        "{\n"
        "  \"files\": {\n"
        "    \"app/build.gradle.kts\": \"...\",\n"
        "    \"build.gradle.kts\": \"...\",\n"
        "    \"settings.gradle.kts\": \"...\",\n"
        "    \"gradle.properties\": \"...\",\n"
        "    \"app/src/main/AndroidManifest.xml\": \"...\",\n"
        "    \"app/src/main/java/com/example/"+app_name.lower()+"/MainActivity.kt\": \"...\",\n"
        "    \"app/src/main/res/values/colors.xml\": \"...\",\n"
        "    \"app/src/main/res/values/strings.xml\": \"...\",\n"
        "    \"app/src/main/res/values/themes.xml\": \"...\",\n"
        "    \"app/src/main/res/layout/activity_main.xml\": \"...\",\n"
        "    \"app/src/main/res/drawable/ic_launcher_foreground.xml\": \"...\"\n"
        "  }\n"
        "}\n"
    )

    return template

def call_ollama_for_files(prompt, model="llama3.2:3b", max_tokens=6000):
    """Call ollama to generate Android project files"""
    if not _OLLAMA_AVAILABLE:
        raise RuntimeError("Ollama library not available in this environment.")

    try:
        response = ollama.chat(
            model=model,
            messages=[
                {"role": "system", "content": "Return ONLY valid JSON containing a 'files' mapping for an Android project."},
                {"role": "user", "content": prompt}
            ],
            options={"num_predict": max_tokens}
        )

        raw = response.get("message", {}).get("content", "")
        if not raw:
            raise RuntimeError("Ollama returned empty response")

        clean = sanitize_llm_output(raw)
        parsed = json.loads(clean)

        if "files" not in parsed or not isinstance(parsed["files"], dict):
            raise RuntimeError("'files' key missing or invalid in model output")

        return parsed["files"]

    except Exception as e:
        raise RuntimeError(f"Ollama call failed: {e}")

def make_zip(files_map, out_path):
    """Create ZIP file with Android project structure"""
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        for path, content in files_map.items():
            if not isinstance(content, (str, bytes)):
                content = json.dumps(content, indent=2)
            arcname = path.replace("\\", "/")
            z.writestr(arcname, content)
    print("Wrote Android project to:", out_path)

# Default Android project files
DEFAULT_FILES = {
    "app/build.gradle.kts": """plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.example.generatedapp"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.example.generatedapp"
        minSdk = 21
        targetSdk = 34
        versionCode = 1
        versionName = "1.0"

        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_1_8
        targetCompatibility = JavaVersion.VERSION_1_8
    }
    kotlinOptions {
        jvmTarget = "1.8"
    }
    buildFeatures {
        viewBinding = true
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.12.0")
    implementation("androidx.appcompat:appcompat:1.6.1")
    implementation("com.google.android.material:material:1.11.0")
    implementation("androidx.constraintlayout:constraintlayout:2.1.4")
    implementation("androidx.navigation:navigation-fragment-ktx:2.7.6")
    implementation("androidx.navigation:navigation-ui-ktx:2.7.6")
    testImplementation("junit:junit:4.13.2")
    androidTestImplementation("androidx.test.ext:junit:1.1.5")
    androidTestImplementation("androidx.test.espresso:espresso-core:3.5.1")
}
""",
    "build.gradle.kts": """// Top-level build file where you can add configuration options common to all sub-projects/modules.
plugins {
    id("com.android.application") version "8.2.2" apply false
    id("org.jetbrains.kotlin.android") version "1.9.22" apply false
}
""",
    "settings.gradle.kts": """pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "GeneratedApp"
include(":app")
""",
    "gradle.properties": """org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
android.enableJetifier=true
kotlin.code.style=official
""",
    "app/src/main/AndroidManifest.xml": """<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:tools="http://schemas.android.com/tools">

    <application
        android:allowBackup="true"
        android:dataExtractionRules="@xml/data_extraction_rules"
        android:fullBackupContent="@xml/backup_rules"
        android:icon="@mipmap/ic_launcher"
        android:label="@string/app_name"
        android:roundIcon="@mipmap/ic_launcher_round"
        android:supportsRtl="true"
        android:theme="@style/Theme.GeneratedApp"
        tools:targetApi="31">
        <activity
            android:name=".MainActivity"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>

</manifest>
""",
    "app/src/main/java/com/example/generatedapp/MainActivity.kt": """package com.example.generatedapp

import androidx.appcompat.app.AppCompatActivity
import android.os.Bundle
import com.example.generatedapp.databinding.ActivityMainBinding

class MainActivity : AppCompatActivity() {
    private lateinit var binding: ActivityMainBinding

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)

        // Basic setup - this will be enhanced by the LLM based on the spec
        binding.textView.text = "Welcome to Generated App"
    }
}
""",
    "app/src/main/res/values/colors.xml": """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="purple_200">#FFBB86FC</color>
    <color name="purple_500">#FF6200EE</color>
    <color name="purple_700">#FF3700B3</color>
    <color name="teal_200">#FF03DAC5</color>
    <color name="teal_700">#FF018786</color>
    <color name="black">#FF000000</color>
    <color name="white">#FFFFFFFF</color>
</resources>
""",
    "app/src/main/res/values/strings.xml": """<resources>
    <string name="app_name">GeneratedApp</string>
    <string name="hello_world">Hello World!</string>
</resources>
""",
    "app/src/main/res/values/themes.xml": """<resources xmlns:tools="http://schemas.android.com/tools">
    <!-- Base application theme. -->
    <style name="Theme.GeneratedApp" parent="Theme.Material3.DayNight">
        <item name="colorPrimary">@color/purple_500</item>
        <item name="colorPrimaryVariant">@color/purple_700</item>
        <item name="colorOnPrimary">@color/white</item>
        <item name="colorSecondary">@color/teal_200</item>
        <item name="colorSecondaryVariant">@color/teal_700</item>
        <item name="colorOnSecondary">@color/black</item>
        <item name="android:statusBarColor">?attr/colorPrimaryVariant</item>
    </style>
</resources>
""",
    "app/src/main/res/layout/activity_main.xml": """<?xml version="1.0" encoding="utf-8"?>
<androidx.constraintlayout.widget.ConstraintLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    xmlns:tools="http://schemas.android.com/tools"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    tools:context=".MainActivity">

    <TextView
        android:id="@+id/textView"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:text="Hello World!"
        android:textSize="24sp"
        app:layout_constraintBottom_toBottomOf="parent"
        app:layout_constraintEnd_toEndOf="parent"
        app:layout_constraintStart_toStartOf="parent"
        app:layout_constraintTop_toTopOf="parent" />

</androidx.constraintlayout.widget.ConstraintLayout>
""",
    "app/src/main/res/drawable/ic_launcher_foreground.xml": """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
  <group android:scaleX="0.09259259"
      android:scaleY="0.09259259"
      android:translateX="27.0"
      android:translateY="27.0">
    <path
        android:pathData="M31,31m-24,0a24,24 0,1 1,48 0a24,24 0,1 1,-48 0"
        android:fillColor="#3DDC84"/>
  </group>
</vector>
""",
    "app/proguard-rules.pro": "# Add project specific ProGuard rules here.\n# You can control the set of applied configuration files using the\n# proguardFiles setting in build.gradle.\n\n# For more details, see\n#   http://developer.android.com/guide/developing/tools/proguard.html\n\n# If your project uses WebView with JS, uncomment the following\n# and specify the fully qualified class name to the JavaScript interface\n# class:\n#-keepclassmembers class fqcn.of.javascript.interface.for.webview {\n#   public *;\n#}\n\n# Uncomment this to preserve the line number information for\n# debugging stack traces.\n#-keepattributes SourceFile,LineNumberTable\n\n# If you keep the line number information, uncomment this to\n# hide the original source file name.\n#-renamesourcefileattribute SourceFile"
}

def generate_android_scaffold(android_spec, app_name="AndroidApp", model="llama3.2:3b", out_zip=None):
    """Generate Android project scaffold"""
    if likely_proprietary_spec(android_spec):
        raise RuntimeError("Proprietary app detected — cannot clone or reproduce a verbatim UI.")

    prompt = build_prompt_from_spec(android_spec, app_name)

    files = {}
    # Attempt to get model-generated files
    try:
        files = call_ollama_for_files(prompt, model=model) if _OLLAMA_AVAILABLE else {}
    except Exception as e:
        print("Model generation failed:", e)
        files = {}

    # Merge with safe defaults
    final_files = DEFAULT_FILES.copy()
    for k, v in files.items():
        if isinstance(v, (dict, list)):
            final_files[k] = json.dumps(v, indent=2)
        else:
            final_files[k] = str(v)

    # Ensure critical files exist
    critical_files = [
        "app/build.gradle.kts",
        "app/src/main/AndroidManifest.xml", 
        "app/src/main/java/com/example/generatedapp/MainActivity.kt",
        "app/src/main/res/layout/activity_main.xml"
    ]
    
    for cf in critical_files:
        if cf not in final_files or len(final_files[cf].strip()) < 50:
            final_files[cf] = DEFAULT_FILES[cf]

    # Create output zip name if not supplied
    if not out_zip:
        safe_name = app_name.replace(" ", "_")
        out_zip = f"{safe_name}_android_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}.zip"

    make_zip(final_files, out_zip)
    return out_zip

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate Android scaffold from Android spec JSON")
    parser.add_argument("android_spec_json", help="Path to android_spec.json")
    parser.add_argument("--app_name", default="GeneratedAndroidApp")
    parser.add_argument("--model", default="llama3.2:3b")
    parser.add_argument("--out", default=None)
    
    args = parser.parse_args()

    if not os.path.exists(args.android_spec_json):
        raise SystemExit("Android spec file not found: " + args.android_spec_json)

    with open(args.android_spec_json, "r", encoding="utf-8") as fh:
        android_spec = json.load(fh)

    zip_path = generate_android_scaffold(android_spec, app_name=args.app_name, model=args.model, out_zip=args.out)
    print("Android scaffold generated:", zip_path)