#!/bin/bash

# PySpark Environment Setup Script for Windows
# This script helps set up PySpark on Windows with proper Hadoop configuration

echo "🔥 Setting up PySpark Environment for Windows"
echo "=============================================="

# Check if Java is installed
echo "☕ Checking Java installation..."
java -version 2>&1 | grep -q "version"
if [ $? -eq 0 ]; then
    echo "✅ Java found"
    java -version
else
    echo "❌ Java not found. Please install Java 8 or 11:"
    echo "   Download from: https://adoptium.net/temurin/releases/"
    echo "   Set JAVA_HOME environment variable"
    exit 1
fi

# Create Hadoop directory for Windows
echo "📁 Setting up Hadoop for Windows..."
HADOOP_DIR="C:/hadoop"
mkdir -p "$HADOOP_DIR/bin"

# Download winutils.exe if not exists
WINUTILS_PATH="$HADOOP_DIR/bin/winutils.exe"
if [ ! -f "$WINUTILS_PATH" ]; then
    echo "⬇️ Downloading winutils.exe..."
    echo "Please manually download winutils.exe from:"
    echo "https://github.com/steveloughran/winutils/tree/master/hadoop-3.0.0/bin"
    echo "And place it in: $HADOOP_DIR/bin/"
    echo ""
    echo "Alternative: Use the simplified setup script below"
fi

# Create environment setup batch file
cat > setup_pyspark.bat << 'EOF'
@echo off
REM PySpark Environment Setup for Windows
echo Setting up PySpark environment variables...

REM Set Java Home (adjust path as needed)
set JAVA_HOME=C:\Program Files\Eclipse Adoptium\jdk-11.0.19.7-hotspot
set PATH=%JAVA_HOME%\bin;%PATH%

REM Set Hadoop Home for Windows
set HADOOP_HOME=C:\hadoop
set HADOOP_CONF_DIR=%HADOOP_HOME%\etc\hadoop
set PATH=%HADOOP_HOME%\bin;%PATH%

REM Set Spark Home (will be auto-detected from Python environment)
set PYTHONPATH=%PYTHONPATH%;%CD%

echo ✅ Environment variables set!
echo JAVA_HOME=%JAVA_HOME%
echo HADOOP_HOME=%HADOOP_HOME%

REM Launch Python with PySpark
python -c "import pyspark; print('✅ PySpark import successful!')"
EOF

echo "📜 Created setup_pyspark.bat"
echo ""
echo "🚀 Next Steps:"
echo "1. Install Java 8 or 11 if not already installed"
echo "2. Download winutils.exe and place in C:/hadoop/bin/"
echo "3. Run: setup_pyspark.bat"
echo "4. Test with: python -c 'import pyspark; print(\"PySpark Ready!\")'"
