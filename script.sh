```bash
export CAPACITOR_ANDROID_STUDIO_PATH="/opt/android-studio/bin/studio.sh"   
export ANDROID_HOME="$HOME/Android/Sdk"
export ANDROID_SDK_ROOT="$HOME/Android/Sdk"
export JAVA_HOME="/opt/android-studio/jbr"
export PATH=$PATH:$ANDROID_HOME/platform-tools:$ANDROID_HOME/tools:$JAVA_HOME/bin

```

---

## Step-by-Step Execution Workflow

### Step 1: Start the Gorse ML Engine

Spin up a clean, standalone instance of the Gorse recommendation system via Docker:

```bash
docker run -d -p 8088:8088 --name gorse-local zhenghaoz/gorse-in-one

```

* Dashboard URL: `http://localhost:8088`

### Step 2: Index Your Photos

Drop your image collection into the `./photos/` folder, activate your virtual environment, and parse the metadata directly into Gorse's memory:

```bash
source .venv/bin/activate
pip install pillow requests flask
python ingest_photos.py

```

### Step 3: Launch the Backend Router

Start the Flask application server to handle search processing, local file delivery, and analytical feedback:

```bash
python app.py

```

* Local Web URL: `http://localhost:5000`

### Step 4: Compile and Pave to Mobile (Waydroid)

Sync the HTML webview modifications down to the native Android compiler, assemble the debug artifact using the decoupled Java runtime daemon, and push the package directly into your local Android container:

```bash
# Update web views
npx cap sync

# Clean compile the Android bundle
cd android && ./gradlew --stop
./gradlew assembleDebug --no-daemon && cd ..

# Push to Waydroid
waydroid app install android/app/build/outputs/apk/debug/app-debug.apk

```

---

## Architectural Network Strategy (Waydroid Bridge)

Because Waydroid evaluates network transactions inside an isolated container overlay, components connect utilizing the host's runtime bridge endpoints:

* **Gorse Container Engine:** `http://localhost:8088`
* **Mobile Client Gateway (`www/index.html`):** `http://192.168.240.1:5000` (Waydroid Virtual Bridge Interface)

```

---

### `setup.sh`

Save the script below as `setup.sh` in your projects directory. This script automates creating the directory structure, cloning the Gorse repository, configuring the python virtual environment, and initializing the mobile platform wrappers.

```bash
#!/bin/bash

# Exit immediately if a command exits with a non-zero status
set -e

echo "🚀 Initiating full FotOS Project Environment Deployment..."

# 1. Core Directory Setup
PROJECT_DIR="FotOS"
mkdir -p "$PROJECT_DIR/photos"
mkdir -p "$PROJECT_DIR/www"
cd "$PROJECT_DIR"

echo "📂 Created base workspace directory structures."

# 2. Clone Gorse Engine Repository alongside
echo "📥 Cloning Gorse Recommender Repository..."
git clone https://github.com/gorse-io/gorse.git

# 3. Initialize Python Virtual Environment & Install Dependencies
echo "🐍 Initializing Python Virtual Environment..."
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install flask pillow requests

echo "✅ Python workspace dependencies satisfied."

# 4. Initialize Node and Mobile Client Shell Environments
echo "📦 Initializing Capacitor Mobile Client Wrappers..."
npm init -y
npm install @capacitor/core @capacitor/cli

# Temporary placeholder index file to satisfy initialization hooks
echo "<h1>FotOS Initializing...</h1>" > www/index.html

# Initialize Capacitor configuration settings
npx cap init "FotOS Gallery" "com.fotos.gallery" --web-dir=www

# 5. Native Platform Binding Injectors
echo "🤖 Attaching Android Native Native Toolchain Layer..."
npm install @capacitor/android
npx cap add android

echo "🎉 Workspace architecture successfully compiled!"
echo "👉 Instructions: Move your Python files here, drop photos inside 'photos/', and execute 'python ingest_photos.py'."

```
