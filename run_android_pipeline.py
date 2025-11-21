import argparse
import json
import os
import sys
from apk_analyzer import APKAnalyzer
from android_extractor import extract_android_spec
from android_generator import generate_android_scaffold
from apk_builder import build_apk_pipeline

def run_android_pipeline(apk_path, outdir="android_output", app_name="GeneratedAndroidApp"):
    """Complete Android APK cloning pipeline"""
    print(f"Starting Android APK cloning pipeline for: {apk_path}")
    
    # Create output directory
    os.makedirs(outdir, exist_ok=True)
    
    # Step 1: Analyze APK
    print("Step 1: Analyzing APK...")
    analyzer = APKAnalyzer()
    apk_analysis = analyzer.analyze_apk(apk_path, outdir)
    
    analysis_file = os.path.join(outdir, "apk_analysis.json")
    print(f"APK analysis saved to: {analysis_file}")
    
    # Step 2: Extract Android components
    print("Step 2: Extracting Android components...")
    android_spec = extract_android_spec(analysis_file)
    
    spec_file = os.path.join(outdir, "android_spec.json")
    with open(spec_file, 'w', encoding='utf-8') as f:
        json.dump(android_spec, f, indent=2)
    print(f"Android spec saved to: {spec_file}")
    
    # Step 3: Generate Android project
    print("Step 3: Generating Android project...")
    try:
        project_zip = generate_android_scaffold(android_spec, app_name=app_name)
        print(f"Android project generated: {project_zip}")
    except Exception as e:
        print(f"Project generation failed: {e}")
        sys.exit(1)
    
    # Step 4: Build APK
    print("Step 4: Building APK...")
    try:
        apk_output_dir = os.path.join(outdir, "built_apk")
        final_apk = build_apk_pipeline(project_zip, apk_output_dir, app_name)
        print(f"APK built successfully: {final_apk}")
    except Exception as e:
        print(f"APK build failed: {e}")
        print("Note: APK building requires Android SDK and Gradle to be installed.")
        print("The generated project ZIP can still be used with Android Studio.")
        final_apk = None
    
    # Summary
    print("\n" + "="*50)
    print("PIPELINE SUMMARY")
    print("="*50)
    print(f"Input APK: {apk_path}")
    print(f"Output Directory: {outdir}")
    print(f"Analysis: {analysis_file}")
    print(f"Spec: {spec_file}")
    print(f"Project: {project_zip}")
    if final_apk:
        print(f"Final APK: {final_apk}")
    else:
        print("Final APK: Build failed - see above for details")
    print("="*50)
    
    return {
        'analysis_file': analysis_file,
        'spec_file': spec_file,
        'project_zip': project_zip,
        'final_apk': final_apk
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Android APK Cloning Pipeline")
    parser.add_argument("apk_path", help="Path to input APK file")
    parser.add_argument("--out", default="android_output", help="Output directory")
    parser.add_argument("--name", default="GeneratedAndroidApp", help="App name for generated project")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.apk_path):
        print(f"Error: APK file not found: {args.apk_path}")
        sys.exit(1)
    
    results = run_android_pipeline(args.apk_path, outdir=args.out, app_name=args.name)
    
    if results['final_apk']:
        print(f"\n🎉 Success! New APK created: {results['final_apk']}")
    else:
        print(f"\n⚠️  Project generated but APK build failed. Project ZIP: {results['project_zip']}")