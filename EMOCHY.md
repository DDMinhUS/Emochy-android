# Emochy by Emu

Based on Mochy Music: https://github.com/realidkroo/Mochy-Music . See NOTICE, LICENSE and upstream README credits.

Application ID: `com.emu.emochy`. Version: `10.4.0-emochy.1` (86).
Installs beside the original Mochy with independent private app data.
Upstream APK updates, donation prompts and community/store links are disabled.
Module installation from local files remains available; module security prompts are preserved.

Build with JDK 21, Android SDK 37, NDK 27.0.12077973, CMake 3.22.1:
```powershell
$env:JAVA_HOME = 'path/to/jdk-21'
.\gradlew.bat :app:assembleUniversalFossRelease --max-workers=1 '-Pkotlin.compiler.execution.strategy=in-process'
```

For future updates, copy `Emochy-signing-private/Emochy-release.keystore` to `app/keystore/release.keystore`. Create an untracked `local.properties` with your SDK path and the credentials from the private `signing.json`:

```properties
sdk.dir=C:/Android
STORE_PASSWORD=<storePassword from private signing.json>
KEY_ALIAS=emochy
KEY_PASSWORD=<keyPassword from private signing.json>
```

Increase `versionCode` before each distributed update. Keep the key and credentials private.
Optional integrations (Last.fm, Discord, Dropbox, OneDrive) require your own app credentials; none are borrowed from upstream.

When sharing this APK, also provide the matching source under GPL-3.0 and retain its notices.

Upstream source revision: `bb90ad3f0577347d4fffff4115501c94669076bc`.
