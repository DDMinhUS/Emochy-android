"""Allocate and publish Emochy releases. Python stdlib + GitHub CLI; no signing secrets."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
CERT = "27fd29d70542974663d8efc081c0947213fa590c8b00446c50c4874601d5e31f"


def versions(releases):
    for release in releases:
        match = re.fullmatch(r"emochy-(?:nightly-)?(\d+)\.(\d+)\.(\d+)(?:\.(\d+))?", release["tag_name"])
        if match:
            yield tuple(map(int, match.groups()[:3]))


def increment(base):
    major, minor, patch = base
    patch += 1
    if patch >= 1000:
        minor, patch = minor + 1, 0
    if minor >= 100:
        major, minor = major + 1, 0
    return major, minor, patch


def code(base, nightly):
    major, minor, patch = base
    value = major * 10_000_000 + minor * 100_000 + patch * 100 + int(nightly)
    if not (0 <= minor < 100 and 0 <= patch < 1000 and 0 < value <= 2_100_000_000):
        raise ValueError("Version exceeds Android versionCode range")
    return value


def make_plan(releases, source_version, channel, sha, run_id):
    marker = f"<!-- emochy-run:{run_id} -->"
    reused = list(versions([r for r in releases if marker in (r.get("body") or "")]))
    source = tuple(map(int, source_version.split(".")[:3]))
    existing = list(versions(releases))
    # A user may bump the source version; otherwise advance beyond BOTH channels.
    base = max(reused) if reused else max(source, increment(max(existing))) if existing else source
    channels = ["stable", "nightly"] if channel == "both" else [channel]
    entries = []
    for item in channels:
        nightly = item == "nightly"
        version = ".".join(map(str, base)) + (".1" if nightly else "")
        tag = ("emochy-nightly-" if nightly else "emochy-") + version
        entries.append(dict(channel=item, version=version, code=code(base, nightly), tag=tag,
                            file=f"Emochy-{version}-{item}-arm64.apk", nightly=nightly))
    return dict(source_commit=sha, run_id=run_id, marker=marker, certificate_sha256=CERT,
                package="com.emu.emochy", include=entries)


def get_releases():
    result = []
    for page in range(1, 21):
        req = urllib.request.Request(
            f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/releases?per_page=100&page={page}",
            headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}",
                     "Accept": "application/vnd.github+json", "User-Agent": "Emochy-release"})
        with urllib.request.urlopen(req, timeout=60) as response:
            batch = json.load(response)
        result.extend(batch)
        if len(batch) < 100:
            return result
    raise RuntimeError("Too many releases; extend pagination before allocating a version")


def prepare(channel):
    source = re.search(r'versionName = .*?: "([\d.]+)"', (ROOT / "app/build.gradle.kts").read_text()).group(1)
    plan = make_plan(get_releases(), source, channel, os.environ["GITHUB_SHA"], os.environ["GITHUB_RUN_ID"])
    plan["change_summary"] = subprocess.check_output(["git", "log", "-1", "--format=%s"], text=True).strip()
    Path("release-plan.json").write_text(json.dumps(plan, indent=2) + "\n")
    with open(os.environ["GITHUB_OUTPUT"], "a") as output:
        output.write("matrix=" + json.dumps({"include": plan["include"]}, separators=(",", ":")) + "\n")
    print(json.dumps(plan, indent=2))


def gh(*args):
    result = subprocess.run(["gh", *args], text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "GitHub CLI request failed")
    return result.stdout


def recover(run_id):
    if not run_id.isdigit():
        raise ValueError("Expected a numeric GitHub Actions run ID")
    repo = os.environ["GITHUB_REPOSITORY"]
    run = json.loads(gh("api", f"repos/{repo}/actions/runs/{run_id}"))
    if run["path"] != ".github/workflows/emochy-release.yml" or run["status"] != "completed":
        raise RuntimeError("Only a completed run of this repository's Android workflow can be reused")
    if run["head_repository"]["full_name"].lower() != repo.lower():
        raise RuntimeError("Cannot sign artifacts built from another repository")
    gh("run", "download", run_id, "--repo", repo, "--name", "release-plan", "--dir", ".")
    plan = json.loads(Path("release-plan.json").read_text())
    if plan["source_commit"] != run["head_sha"] or plan["run_id"] != run_id:
        raise RuntimeError("Release plan does not match its original build run")
    if plan["package"] != "com.emu.emochy" or plan["certificate_sha256"] != CERT:
        raise RuntimeError("Unexpected package or signing identity")
    if plan["marker"] != f"<!-- emochy-run:{run_id} -->" or not 1 <= len(plan["include"]) <= 2:
        raise RuntimeError("Unexpected original release plan")
    for item in plan["include"]:
        if item["channel"] not in ("stable", "nightly"):
            raise RuntimeError("Unexpected release channel")
        version = item["version"]
        if not re.fullmatch(r"\d+\.\d+\.\d+(?:\.1)?", version):
            raise RuntimeError("Invalid release version")
        nightly = item["channel"] == "nightly"
        base = tuple(map(int, version.split(".")[:3]))
        expected = make_plan([], ".".join(map(str, base)), item["channel"], plan["source_commit"], run_id)["include"][0]
        if item != expected or item["code"] != code(base, nightly):
            raise RuntimeError("Unexpected artifact metadata")
    with open(os.environ["GITHUB_OUTPUT"], "a") as output:
        output.write("matrix=" + json.dumps({"include": plan["include"]}, separators=(",", ":")) + "\n")
    print(f"Reusing APK builds from {run_id}, source {plan['source_commit']}; all signing checks still apply.")


def publish():
    plan = json.loads(Path("release-plan.json").read_text())
    destination = Path("signed")
    # Validate the whole release set before making either channel public.
    for entry in plan["include"]:
        apk = destination / entry["file"]
        if not apk.is_file() or apk.stat().st_size < 1_000_000:
            raise RuntimeError(f"Missing signed APK: {apk}")
    for entry in plan["include"]:
        apk = destination / entry["file"]
        digest = hashlib.file_digest(apk.open("rb"), "sha256").hexdigest()
        metadata = dict(**entry, source_commit=plan["source_commit"], sha256=digest,
                        certificate_sha256=CERT, package=plan["package"], run_id=plan["run_id"])
        manifest = destination / f"release-info-{entry['channel']}.json"
        manifest.write_text(json.dumps(metadata, indent=2) + "\n")
        sums = destination / f"SHA256SUMS-{entry['channel']}.txt"
        sums.write_text(f"{digest}  {apk.name}\n")
        notes = destination / f"notes-{entry['channel']}.md"
        notes.write_text(
            f"Emochy {entry['version']} • Emu • {entry['channel'].title()}\n\n"
            "Emochy do Emu tùy chỉnh và duy trì.\n\n"
            f"{plan.get('change_summary', 'Cập nhật Emochy.')}\n\n"
            "Cài đè bằng cùng khóa Emu để giữ dữ liệu. Android yêu cầu bạn xác nhận cài đặt.\n\n"
            "[Website Emochy](https://emochy.vercel.app) · "
            "[GitHub của Emu](https://github.com/DDMinhUS/Emochy-android) · "
            "[Giấy phép và nguồn gốc](https://emochy.vercel.app/legal.html)\n\n"
            f"Thông tin bản build và checksum nằm trong các tệp đính kèm.\n\n{plan['marker']}\n")
        found = subprocess.run(["gh", "release", "view", entry["tag"], "--json", "body,targetCommitish,isDraft"],
                               text=True, capture_output=True)
        if found.returncode == 0:
            previous = json.loads(found.stdout)
            if plan["marker"] not in previous["body"] or previous["targetCommitish"] != plan["source_commit"]:
                raise RuntimeError("Refusing to overwrite a release belonging to another run/commit")
            if not previous["isDraft"]:
                print(f"Already published: {entry['tag']}")
                continue
        else:
            gh("release", "create", entry["tag"], "--draft", "--target", plan["source_commit"],
               "--title", f"Emochy {entry['version']} • Emu • {entry['channel'].title()}",
               "--notes-file", str(notes), *( ["--prerelease"] if entry["nightly"] else []))
        gh("release", "upload", entry["tag"], str(apk), str(manifest), str(sums), "--clobber")
        gh("release", "edit", entry["tag"], "--draft=false", "--latest=false" if entry["nightly"] else "--latest")
        print(f"Published {entry['tag']}: {digest}")
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
            summary.write(f"- [{entry['version']} {entry['channel']}](https://github.com/{os.environ['GITHUB_REPOSITORY']}/releases/tag/{entry['tag']}) — versionCode {entry['code']} — Emu signed\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["prepare", "recover", "publish"])
    parser.add_argument("--channel", choices=["both", "stable", "nightly"], default="both")
    parser.add_argument("--run", default="")
    options = parser.parse_args()
    if options.action == "prepare":
        prepare(options.channel)
    elif options.action == "recover":
        recover(options.run)
    else:
        publish()
