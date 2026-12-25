# Releasing

A release is a version bump on `main`, a `compile_vX.Y.Z` branch at main's head, and the draft release formcompiler (nodemode-dev/formcompiler) builds from that branch. FormDesign's own repository builds no release; its GitHub Actions only run the checks.

## Steps

1. **The work** lands on main through pull requests that the owner's `fpush` signs, opens and merges with a merge commit, never squashed.
2. **The changelog.** Add the release's section to `CHANGELOG.md`, newest first, dated in US Eastern time, with Added, Changed and Fixed written for the people who use the app.
3. **The release commit**, `chore(release): X.Y.Z`, last in the series, changes every version site at once. The v0.98.0 release commit (`git show --stat cf8a9f2`) changed: `README.md` (the badges), `backend/app/__init__.py`, `frontend/package.json`, `frontend/package-lock.json`, `frontend/src/version.ts`, `native/Cargo.toml` and `native/Cargo.lock` (the workspace version of every crate), `src-tauri/Cargo.toml`, `src-tauri/Cargo.lock` and `src-tauri/tauri.conf.json` (the file formcompiler and the Android build read), plus the version line at the top of `backend/HASHOUT_LOG.md`, `frontend/HASHOUT_LOG.md` and `native/HASHOUT_LOG.md`.
4. **The build.** The owner runs `formai-build`, which offers FormDesign when the version on main is new and creates or moves `compile_vX.Y.Z` to main's head. Nobody pushes a compile branch by hand. The name must match the version in `src-tauri/tauri.conf.json`, or formcompiler refuses it and says why. formcompiler's watch also runs every hour. Once CI has passed on that commit, it runs the jobs below and the experimental Android extra, `setup/build_android "$FORMCOMPILER_VERSION"` on ubuntu-24.04 with Node 22, Python 3.13, Java 17 and Rust for `aarch64-linux-android`, which uploads the APK ([[Android]]). An experimental extra that fails does not block the release. The job table below was written for v0.7.0 and has not been checked against formcompiler's current workflow:

| Job | Runner | Produces |
| --- | --- | --- |
| `build` (macos-arm64) | macos-latest | `.dmg`, `.app.tar.gz` (renamed per platform), `formdesign-core-aarch64-apple-darwin` |
| `build` (linux-x64) | ubuntu-22.04 | `.deb`, `.rpm`, `.AppImage`, `formdesign-core-x86_64-unknown-linux-gnu` |
| `build` (windows-x64) | windows-latest | `.msi`, `-setup.exe`, `formdesign-core-x86_64-pc-windows-msvc.exe` |
| `core` | macos-latest | `formdesign-core-x86_64-apple-darwin` for Intel Macs |
| `release` | ubuntu-latest | the updater's latest.json when signatures exist, then a draft release `formdesign-vX.Y.Z` with every file on formcompiler's release page |

5. **Publish.** Download and try the bundles, then publish the draft on formcompiler. The bundles carry the layout core as `formdesign-core-[triple]`; `./formdesign install-core` does not download it and builds the core from source with cargo.

## Secrets

Set these in formcompiler's repository (Settings, Secrets and variables, Actions), never in FormDesign's. Each pair is optional; without it the bundle is built unsigned.

| Secret | Used for |
| --- | --- |
| `APPLE_CERTIFICATE`, `APPLE_CERTIFICATE_PASSWORD`, `APPLE_SIGNING_IDENTITY` | signing the macOS app (base64 .p12, its password, the identity name) |
| `APPLE_ID`, `APPLE_PASSWORD`, `APPLE_TEAM_ID` | notarising it (an app-specific password) |
| `TAURI_SIGNING_PRIVATE_KEY`, `TAURI_SIGNING_PRIVATE_KEY_PASSWORD` | signing updater artifacts |

Empty secrets are unset before the build so Tauri does not try to import a blank certificate.

## The updater

The updater stays off until `plugins.updater.pubkey` in `src-tauri/tauri.conf.json` holds a public key:

1. `npx tauri signer generate -w ~/.tauri/formdesign.key` (from `frontend/`), once. Keep the private key out of the repository.
2. Put the public key in `plugins.updater.pubkey` and the private key and its password in formcompiler's two `TAURI_SIGNING_*` secrets.
3. Release builds then pass `--config src-tauri/tauri.updater.conf.json`, sign the update archives, and the release job writes latest.json, which installed apps read from `https://dl.formai.studio/formdesign/updates/latest.json` once the release is published. The app looks there at start and from Help, Check for Updates, and asks about unsaved documents before it installs.

## Unsigned builds

An unsigned macOS app opens with right-click, Open the first time. An unsigned Windows installer shows SmartScreen; More info, Run anyway. Linux packages need nothing.
