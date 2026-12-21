# Emochy Android • Emu

Emu maintains this Vietnamese edition. Stable and Nightly are now both built from this source by GitHub Actions, retaining the app's existing Compose UI. The historical Stable 10.4.1 was repackaged from 10.4.0; install the new source-built Stable once to migrate its old download allowlist to the Emochy update feed.

- App ID: `com.emu.emochy`, installed alongside the original Mochy.
- Website and help: https://emochy.vercel.app
- Releases and update feed: this repository. Stable and Nightly are channels of the same app; they replace each other. Back up before trying Nightly.
- Source build: JDK 21 + Android SDK 37, then `./gradlew :app:assembleArm64FossFast`. The build uses no upstream private credentials.

Derived from Mochy Music by realidkroo and contributors, ViviMusic and Metrolist. GPL-3.0; original notices are retained in NOTICE, README.upstream.md and app/src/main/assets/licenses. AI assisted the customization. APK structure/signature checks are documented with releases; device playback tests require a connected phone.

The original animated Compose About/support/developer cards are restored for Emu, with the DDMinhUS repositories, Vercel website and Emochy community. The license viewer retains the original notices of reused code. Developer issues and changelog requests use only the Emochy repository. Update prompts reject the installed version, clear obsolete reminders and display the runtime package name. CI runs focused update-policy tests for both Stable and Nightly, including owned APK URLs, blocked foreign/insecure URLs, identity and numeric version comparison.

## Phát hành tự động

- Push mã lên `main`: build **Stable và Nightly**. Push `nightly` hoặc `dev`: chỉ Nightly. Thay đổi tài liệu Markdown thuần túy không phát hành app.
- Mở [Actions → Emochy Android release](https://github.com/DDMinhUS/Emochy-android/actions/workflows/emochy-release.yml) → **Run workflow** để phát hành mà không cần sửa mã; chọn `both`, `stable` hoặc `nightly`.
- CI tự cấp phiên bản lớn hơn cả hai kênh đã phát hành, truyền version vào Gradle, biên dịch arm64 FOSS, ký lại bằng **khóa Emu hiện có**, kiểm tra gói/chữ ký/version/ZIP/cờ không debuggable rồi mới công khai Release. Kiểm thử cài đặt và dữ liệu thực tế cần điện thoại kết nối.
- Khóa riêng nằm trong Actions Secrets `EMOCHY_KEYSTORE_BASE64`, `EMOCHY_KEY_ALIAS`, `EMOCHY_STORE_PASSWORD`, `EMOCHY_KEY_PASSWORD`. Không commit keystore, mật khẩu hoặc `local.properties`. Giữ bản sao lưu khóa riêng ngoại tuyến; đổi khóa sẽ làm mất khả năng cập nhật bản đã cài.
- Bước Gradle chỉ có khóa build dùng tạm. Khóa Emu chỉ xuất hiện trong bước ký riêng và được xóa sau đó.
- Cần bật Actions và cho workflow quyền ghi Contents (workflow đã khai báo). Các job được xếp hàng để tránh trùng phiên bản. Nếu lỗi: xem bước đỏ, sửa rồi **Re-run failed jobs**; không xóa Release đã công bố để tái sử dụng phiên bản.
- Website tự đọc GitHub Releases; không cần push lại web khi chỉ cập nhật APK. Cache website khoảng 5 phút. App kiểm tra khi mở nếu bật tự kiểm tra; có nút kiểm tra thủ công. Android vẫn yêu cầu người dùng đồng ý cài đặt, không cài ngầm.
- Stable và Nightly dùng chung `com.emu.emochy`, cùng chứng thư Emu SHA-256 `27fd29d70542974663d8efc081c0947213fa590c8b00446c50c4874601d5e31f`; Nightly mới có thể thay Stable, muốn quay Stable hãy đợi phiên bản Stable cao hơn. Chúng vẫn cài song song được với Mochy gốc.
- Mã nguồn tương ứng là commit gắn với tag. Tham số tái tạo version và checksum nằm trong Release/`release-info-*.json`. Build Fast là bản không debuggable, không chạy R8, có thể lớn hơn APK cũ.

Kiểm tra bộ cấp phiên bản: `python -m unittest discover -s scripts -v`.

Nếu chỉ bước ký/phát hành lỗi sau khi build thành công, có thể **Run workflow** với `reuse_run` là ID lần chạy gốc trong vòng 1 ngày. CI xác minh repo, commit và kế hoạch version rồi ký/phát hành lại đúng APK đó. Nếu đã sửa workflow sau lần build gốc, GitHub có thể yêu cầu người có quyền tạo trước bản nháp Release/tag tại commit cũ; trợ lý có thể làm bằng quyền GitHub được cho phép. Push app thông thường dùng commit hiện tại và token tự động của GitHub, không cần token cá nhân lưu trong CI.

Lần đầu đã xác minh: [hai job build](https://github.com/DDMinhUS/Emochy-android/actions/runs/50721637381) thành công; sau khi sửa cách đọc chứng thư SDK 37, [ký và phát hành](https://github.com/DDMinhUS/Emochy-android/actions/runs/50723755058) thành công từ cùng các artifact đó. APK 10.4.2/10.4.2.1 giữ mã nguồn commit `19bb2e43eb3521b51a6b3d932496af870ca58192`.
