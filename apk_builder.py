import os
import subprocess
import shutil
import tempfile
import zipfile
from pathlib import Path

class APKBuilder:
    def __init__(self):
        self.temp_dirs = []
    
    def __del__(self):
        """Clean up temporary directories"""
        for temp_dir in self.temp_dirs:
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir, ignore_errors=True)
    
    def build_apk_from_zip(self, project_zip_path, output_apk_path, keystore_path=None):
        """Build APK from project ZIP file"""
        print(f"Building APK from: {project_zip_path}")
        
        # Extract project
        extract_dir = tempfile.mkdtemp(prefix="android_build_")
        self.temp_dirs.append(extract_dir)
        
        with zipfile.ZipFile(project_zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        
        print(f"Project extracted to: {extract_dir}")
        
        # Build APK
        try:
            apk_path = self.build_with_gradle(extract_dir, output_apk_path, keystore_path)
            print(f"APK built successfully: {apk_path}")
            return apk_path
        except Exception as e:
            print(f"APK build failed: {e}")
            raise
    
    def build_with_gradle(self, project_dir, output_apk_path, keystore_path=None):
        """Build APK using Gradle"""
        print("Building with Gradle...")
        
        # Check if gradlew exists, if not create it
        gradlew_path = os.path.join(project_dir, "gradlew")
        if not os.path.exists(gradlew_path):
            self.create_gradlew_wrapper(project_dir)
        
        # Make gradlew executable
        if os.name != 'nt':  # Not Windows
            os.chmod(gradlew_path, 0o755)
        
        try:
            # Build debug APK
            build_cmd = [gradlew_path, "assembleDebug"]
            if os.name == 'nt':  # Windows
                build_cmd[0] = gradlew_path + ".bat"
            
            print(f"Running: {' '.join(build_cmd)}")
            result = subprocess.run(
                build_cmd,
                cwd=project_dir,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            if result.returncode != 0:
                print(f"Gradle build failed. STDOUT: {result.stdout}")
                print(f"STDERR: {result.stderr}")
                raise RuntimeError(f"Gradle build failed with return code {result.returncode}")
            
            print("Gradle build completed successfully")
            
            # Find the built APK
            apk_search_path = os.path.join(project_dir, "app", "build", "outputs", "apk", "debug", "app-debug.apk")
            if os.path.exists(apk_search_path):
                shutil.copy(apk_search_path, output_apk_path)
                return output_apk_path
            else:
                # Try to find any APK file
                for root, dirs, files in os.walk(os.path.join(project_dir, "app", "build", "outputs", "apk")):
                    for file in files:
                        if file.endswith('.apk'):
                            found_apk = os.path.join(root, file)
                            shutil.copy(found_apk, output_apk_path)
                            return output_apk_path
                
                raise FileNotFoundError("No APK file found after build")
                
        except subprocess.TimeoutExpired:
            raise RuntimeError("Gradle build timed out after 5 minutes")
        except Exception as e:
            raise RuntimeError(f"Gradle build failed: {str(e)}")
    
    def create_gradlew_wrapper(self, project_dir):
        """Create basic gradlew wrapper files if missing"""
        print("Creating Gradle wrapper...")
        
        # Create gradle/wrapper directory
        wrapper_dir = os.path.join(project_dir, "gradle", "wrapper")
        os.makedirs(wrapper_dir, exist_ok=True)
        
        # Create basic gradlew script (Unix)
        gradlew_content = """#!/usr/bin/env bash

##############################################################################
##
##  Gradle start up script for UN*X
##
##############################################################################

# Attempt to set APP_HOME
# Resolve links: $0 may be a link
PRG="$0"
# Need this for relative symlinks.
while [ -h "$PRG" ] ; do
    ls=`ls -ld "$PRG"`
    link=`expr "$ls" : '.*-> \\(.*\\)$'`
    if expr "$link" : '/.*' > /dev/null; then
        PRG="$link"
    else
        PRG=`dirname "$PRG"`"/$link"
    fi
done
SAVED="`pwd`"
cd "`dirname \"$PRG\"`/" >/dev/null
APP_HOME="`pwd -P`"
cd "$SAVED" >/dev/null

APP_NAME="Gradle"
APP_BASE_NAME=`basename "$0"`

# Add default JVM options here. You can also use JAVA_OPTS and GRADLE_OPTS to pass JVM options to this script.
DEFAULT_JVM_OPTS='"-Xmx64m" "-Xms64m"'

# Use the maximum available, or set MAX_FD != -1 to use that value.
MAX_FD="maximum"

warn () {
    echo "$*"
}

die () {
    echo
    echo "$*"
    echo
    exit 1
}

# OS specific support (must be 'true' or 'false').
cygwin=false
msys=false
darwin=false
nonstop=false
case "`uname`" in
  CYGWIN* )
    cygwin=true
    ;;
  Darwin* )
    darwin=true
    ;;
  MINGW* )
    msys=true
    ;;
  NONSTOP* )
    nonstop=true
    ;;
esac

CLASSPATH=$APP_HOME/gradle/wrapper/gradle-wrapper.jar

# Determine the Java command to use to start the JVM.
if [ -n "$JAVA_HOME" ] ; then
    if [ -x "$JAVA_HOME/jre/bin/java" ] ; then
        # IBM's JDK on AIX uses strange locations for the executables
        JAVACMD="$JAVA_HOME/jre/bin/java"
    else
        JAVACMD="$JAVA_HOME/bin/java"
    fi
    if [ ! -x "$JAVACMD" ] ; then
        die "ERROR: JAVA_HOME is set to an invalid directory: $JAVA_HOME

Please set the JAVA_HOME variable in your environment to match the
location of your Java installation."
    fi
else
    JAVACMD="java"
    which java >/dev/null 2>&1 || die "ERROR: JAVA_HOME is not set and no 'java' command could be found in your PATH.

Please set the JAVA_HOME variable in your environment to match the
location of your Java installation."
fi

# Increase the maximum file descriptors if we can.
if [ "$cygwin" = "false" ] && [ "$darwin" = "false" ] && [ "$nonstop" = "false" ] ; then
    MAX_FD_LIMIT=`ulimit -H -n`
    if [ $? -eq 0 ] ; then
        if [ "$MAX_FD" = "maximum" -o "$MAX_FD" = "max" ] ; then
            MAX_FD="$MAX_FD_LIMIT"
        fi
        ulimit -n $MAX_FD
        if [ $? -ne 0 ] ; then
            warn "Could not set maximum file descriptor limit: $MAX_FD"
        fi
    else
        warn "Could not query maximum file descriptor limit: $MAX_FD_LIMIT"
    fi
fi

# For Darwin, add options to specify how the application appears in the dock
if $darwin; then
    GRADLE_OPTS="$GRADLE_OPTS \"-Xdock:name=$APP_NAME\" \"-Xdock:icon=$APP_HOME/media/gradle.icns\""
fi

# For Cygwin or MSYS, switch paths to Windows format before running java
if [ "$cygwin" = "true" ] || [ "$msys" = "true" ] ; then
    APP_HOME=`cygpath --path --mixed "$APP_HOME"`
    CLASSPATH=`cygpath --path --mixed "$CLASSPATH"`
    JAVACMD=`cygpath --unix "$JAVACMD"`

    # We build the pattern for arguments to be converted via cygpath
    ROOTDIRSRAW=`find -L / -maxdepth 1 -mindepth 1 -type d 2>/dev/null`
    SEP=""
    for dir in $ROOTDIRSRAW ; do
        ROOTDIRS="$ROOTDIRS$SEP$dir"
        SEP="|"
    done
    OURCYGPATTERN="(^($ROOTDIRS))"
    # Add a user-defined pattern to the cygpath arguments
    if [ "$GRADLE_CYGPATTERN" != "" ] ; then
        OURCYGPATTERN="$OURCYGPATTERN|($GRADLE_CYGPATTERN)"
    fi
    # Now convert the arguments - kludge to limit ourselves to /bin/sh
    i=0
    for arg in "$@" ; do
        CHECK=`echo "$arg"|egrep -c "$OURCYGPATTERN" -`
        CHECK2=`echo "$arg"|egrep -c "^-"`                                 ### Determine if an option

        if [ $CHECK -ne 0 ] && [ $CHECK2 -eq 0 ] ; then                    ### Added a condition
            eval `echo args$i`=`cygpath --path --ignore --mixed "$arg"`
        else
            eval `echo args$i`="\"$arg\""
        fi
        i=$((i+1))
    done
    case $i in
        (0) set -- ;;
        (1) set -- "$args0" ;;
        (2) set -- "$args0" "$args1" ;;
        (3) set -- "$args0" "$args1" "$args2" ;;
        (4) set -- "$args0" "$args1" "$args2" "$args3" ;;
        (5) set -- "$args0" "$args1" "$args2" "$args3" "$args4" ;;
        (6) set -- "$args0" "$args1" "$args2" "$args3" "$args4" "$args5" ;;
        (7) set -- "$args0" "$args1" "$args2" "$args3" "$args4" "$args5" "$args6" ;;
        (8) set -- "$args0" "$args1" "$args2" "$args3" "$args4" "$args5" "$args6" "$args7" ;;
        (9) set -- "$args0" "$args1" "$args2" "$args3" "$args4" "$args5" "$args6" "$args7" "$args8" ;;
    esac
fi

# Escape application args
save () {
    for i do printf %s\\\\n "$i" | sed "s/'/'\\\\\\\\''/g;1s/^/'/;\\$s/\\$/' \\\\\\\\/" ; done
    echo " "
}
APP_ARGS=$(save "$@")

# Collect all arguments for the java command, following the shell quoting and substitution rules
eval set -- $DEFAULT_JVM_OPTS $JAVA_OPTS $GRADLE_OPTS "\"-Dorg.gradle.appname=$APP_BASE_NAME\"" -classpath "\"$CLASSPATH\"" org.gradle.wrapper.GradleWrapperMain "$APP_ARGS"

exec "$JAVACMD" "$@"
"""
        
        with open(gradlew_path, 'w') as f:
            f.write(gradlew_content)
        
        # Create gradlew.bat for Windows
        gradlew_bat_path = os.path.join(project_dir, "gradlew.bat")
        gradlew_bat_content = """@if "%DEBUG%" == "" @echo off
@rem ##########################################################################
@rem
@rem  Gradle startup script for Windows
@rem
@rem ##########################################################################

@rem Set local scope for the variables with windows NT shell
if "%OS%"=="Windows_NT" setlocal

set DIRNAME=%~dp0
if "%DIRNAME%" == "" set DIRNAME=.
set APP_BASE_NAME=%~n0
set APP_HOME=%DIRNAME%

@rem Add default JVM options here. You can also use JAVA_OPTS and GRADLE_OPTS to pass JVM options to this script.
set DEFAULT_JVM_OPTS="-Xmx64m" "-Xms64m"

@rem Find java.exe
if defined JAVA_HOME goto findJavaFromJavaHome

set JAVA_EXE=java.exe
%JAVA_EXE% -version >NUL 2>&1
if "%ERRORLEVEL%" == "0" goto init

echo.
echo ERROR: JAVA_HOME is not set and no 'java' command could be found in your PATH.
echo.
echo Please set the JAVA_HOME variable in your environment to match the
echo location of your Java installation.

goto fail

:findJavaFromJavaHome
set JAVA_HOME=%JAVA_HOME:"=%
set JAVA_EXE=%JAVA_HOME%/bin/java.exe

if exist "%JAVA_EXE%" goto init

echo.
echo ERROR: JAVA_HOME is set to an invalid directory: %JAVA_HOME%
echo.
echo Please set the JAVA_HOME variable in your environment to match the
echo location of your Java installation.

goto fail

:init
@rem Get command-line arguments, handling Windows variants

if not "%OS%" == "Windows_NT" goto win9xME_args

:win9xME_args
@rem Slurp the command line arguments.
set CMD_LINE_ARGS=
set _SKIP=2

:win9xME_args_slurp
if "x%~1" == "x" goto execute

set CMD_LINE_ARGS=%*

:execute
@rem Setup the command line

set CLASSPATH=%APP_HOME%\\gradle\\wrapper\\gradle-wrapper.jar

@rem Execute Gradle
"%JAVA_EXE%" %DEFAULT_JVM_OPTS% %JAVA_OPTS% %GRADLE_OPTS% "-Dorg.gradle.appname=%APP_BASE_NAME%" -classpath "%CLASSPATH%" org.gradle.wrapper.GradleWrapperMain %CMD_LINE_ARGS%

:end
@rem End local scope for the variables with windows NT shell
if "%ERRORLEVEL%"=="0" goto mainEnd

:fail
rem Set variable GRADLE_EXIT_CONSOLE if you need the _script_ return code instead of
rem the _cmd_ return code when terminating.
set EXIT_CODE=%ERRORLEVEL%
if %EXIT_CODE% equ 0 set /a EXIT_CODE=1
if not ""=="%GRADLE_EXIT_CONSOLE%" exit %EXIT_CODE%
exit /b %EXIT_CODE%

:mainEnd
if "%OS%"=="Windows_NT" endlocal

:omega
"""
        
        with open(gradlew_bat_path, 'w') as f:
            f.write(gradlew_bat_content)
        
        # Create basic gradle wrapper properties
        wrapper_properties_path = os.path.join(wrapper_dir, "gradle-wrapper.properties")
        wrapper_properties_content = """distributionBase=GRADLE_USER_HOME
distributionPath=wrapper/dists
distributionUrl=https\\://services.gradle.org/distributions/gradle-8.2.2-bin.zip
networkTimeout=10000
zipStoreBase=GRADLE_USER_HOME
zipStorePath=wrapper/dists
"""
        
        with open(wrapper_properties_path, 'w') as f:
            f.write(wrapper_properties_content)

def build_apk_pipeline(project_zip_path, output_dir, app_name="GeneratedApp"):
    """Complete APK building pipeline"""
    os.makedirs(output_dir, exist_ok=True)
    output_apk = os.path.join(output_dir, f"{app_name}.apk")
    
    builder = APKBuilder()
    apk_path = builder.build_apk_from_zip(project_zip_path, output_apk)
    
    return apk_path

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Build APK from Android project ZIP")
    parser.add_argument("project_zip", help="Path to Android project ZIP file")
    parser.add_argument("--output", "-o", default="output.apk", help="Output APK path")
    parser.add_argument("--app_name", default="GeneratedApp", help="App name for output file")
    
    args = parser.parse_args()
    
    output_dir = os.path.dirname(args.output) or "."
    apk_path = build_apk_pipeline(args.project_zip, output_dir, args.app_name)
    
    print(f"APK successfully built: {apk_path}")