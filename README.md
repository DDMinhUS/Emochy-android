# Emochy Android • Emu

Emu maintains this Vietnamese edition. Stable is assembled from the original 10.4.0 arm64 release with the published customization scripts; Nightly is built from the latest application source. Both retain the app's existing Compose UI.

- App ID: `com.emu.emochy`, installed alongside the original Mochy.
- Website and help: https://emochy-emu.workspace-246577.chatgpt.site
- Releases and update feed: this repository. Stable and Nightly are channels of the same app; they replace each other. Back up before trying Nightly.
- Source build: JDK 21 + Android SDK 37, then `./gradlew :app:assembleArm64FossFast`. The build uses no upstream private credentials.

Derived from Mochy Music by realidkroo and contributors, ViviMusic and Metrolist. GPL-3.0; original notices are retained in NOTICE, README.upstream.md and app/src/main/assets/licenses. AI assisted the customization. APK structure/signature checks are documented with releases; device playback tests require a connected phone.
