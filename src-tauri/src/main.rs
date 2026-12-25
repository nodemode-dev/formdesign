#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod browser_menu;
#[cfg(target_os = "linux")]
mod desktop_entry;
mod engine_start;
mod native;
mod reveal;
mod session_guard;
#[cfg(target_os = "linux")]
mod system_wayland;
mod text_edit;
mod titlebar;
mod traffic_lights;
mod ui_scale;
#[cfg(windows)]
mod win_job;
mod window_store;

use std::sync::Mutex;

use tauri::{Manager, RunEvent, WebviewUrl, WebviewWindowBuilder, WindowEvent};
use tauri_plugin_dialog::{DialogExt, MessageDialogButtons};
use tauri_plugin_shell::process::{CommandChild, CommandEvent};
use tauri_plugin_shell::ShellExt;
use tauri_plugin_updater::UpdaterExt;

struct Backend(Mutex<Option<CommandChild>>);

type EngineStep = Result<CommandEvent, Option<engine_start::Wait>>;

const FALLBACK_LOGICAL: (f64, f64) = (1440.0, 900.0);
const MIN_LOGICAL: (f64, f64) = (1100.0, 700.0);
const SCREEN_FRACTION: f64 = 0.9;
#[cfg(target_os = "linux")]
const DESKTOP: desktop_entry::Spec = desktop_entry::Spec {
    id: "ai.nodemode.formdesign",
    name: "FormDesign",
    comment: "Page layout and publishing: magazines, books, reports, print and websites, with agents in the same window.",
    categories: "Graphics;Publishing;Office;",
};

#[cfg(target_os = "linux")]
#[tauri::command]
fn desktop_entry_status(app: tauri::AppHandle, state: tauri::State<'_, desktop_entry::DesktopEntry>) -> desktop_entry::Status {
    desktop_entry::status(&app, &state, &DESKTOP)
}

#[cfg(target_os = "linux")]
#[tauri::command]
fn desktop_entry_set(app: tauri::AppHandle, on: bool) -> Result<desktop_entry::Outcome, String> {
    desktop_entry::set_enabled(&app, &DESKTOP, on)
}

#[cfg(not(target_os = "linux"))]
#[tauri::command]
fn desktop_entry_status() -> serde_json::Value {
    serde_json::json!({ "outcome": "none", "appimage": false, "enabled": false, "path": "" })
}

#[cfg(not(target_os = "linux"))]
#[tauri::command]
fn desktop_entry_set(on: bool) -> serde_json::Value {
    let _ = on;
    serde_json::json!({ "outcome": "none", "appimage": false, "enabled": false, "path": "" })
}

#[cfg(unix)]
fn stop_gently(pid: u32) -> bool {
    let signal = |name: &str| {
        std::process::Command::new("kill")
            .args([name, &pid.to_string()])
            .stdout(std::process::Stdio::null())
            .stderr(std::process::Stdio::null())
            .status()
            .is_ok_and(|status| status.success())
    };
    if !signal("-TERM") {
        return false;
    }
    for _ in 0..60 {
        std::thread::sleep(std::time::Duration::from_millis(50));
        if !signal("-0") {
            return true;
        }
    }
    false
}

fn kill_backend(handle: &tauri::AppHandle) {
    if let Ok(mut guard) = handle.state::<Backend>().0.lock() {
        if let Some(child) = guard.take() {
            #[cfg(windows)]
            win_job::end();
            #[cfg(unix)]
            if stop_gently(child.pid()) {
                return;
            }
            let _ = child.kill();
        }
    }
}

fn start_limit(late: &tauri::async_runtime::Sender<EngineStep>, limit: std::time::Duration, wait: Option<engine_start::Wait>) {
    let late = late.clone();
    std::thread::spawn(move || {
        std::thread::sleep(limit);
        let _ = late.blocking_send(Err(wait));
    });
}

fn engine_failed(handle: &tauri::AppHandle, failure: engine_start::Failure, tail: &engine_start::Tail) {
    let text = engine_start::message(&failure, &tail.lines(), engine_start::engine_log().as_deref());
    eprintln!("formdesign: {text}");
    let _ = handle
        .dialog()
        .message(text)
        .title(engine_start::APP)
        .kind(tauri_plugin_dialog::MessageDialogKind::Error)
        .blocking_show();
    close_splash(handle);
    kill_backend(handle);
    std::process::exit(1);
}

fn engine_gone(handle: &tauri::AppHandle, code: Option<i32>) {
    let running = handle.state::<Backend>().0.lock().ok().and_then(|mut guard| guard.take());
    if running.is_none() {
        return;
    }
    session_guard::release();
    let app = engine_start::APP;
    let mut text = format!("{app}'s engine stopped while {app} was open, so changes can no longer be saved. Close {app} and open it again to go on.");
    if let Some(code) = code {
        text.push_str(&format!("\n\nThe engine's exit code: {code}"));
    }
    if let Some(path) = engine_start::engine_log() {
        text.push_str(&format!("\n\nThe engine's log: {}", path.display()));
    }
    eprintln!("formdesign: {text}");
    let close = handle.clone();
    let mut dialog = handle
        .dialog()
        .message(text)
        .title(app)
        .kind(tauri_plugin_dialog::MessageDialogKind::Warning)
        .buttons(MessageDialogButtons::OkCancelCustom(format!("Close {app}"), "Keep window open".to_string()));
    if let Some(window) = handle.get_webview_window("main") {
        dialog = dialog.parent(&window);
    }
    dialog.show(move |yes| {
        if yes {
            close.exit(0);
        }
    });
}

fn close_splash(handle: &tauri::AppHandle) {
    if let Some(splash) = handle.get_webview_window("splash") {
        let _ = splash.close();
    }
}

fn core_path() -> Option<String> {
    let exe = std::env::current_exe().ok()?;
    let dir = exe.parent()?;
    let name = format!("formdesign-core{}", std::env::consts::EXE_SUFFIX);
    let p = dir.join(name);
    p.is_file().then(|| p.to_string_lossy().into_owned())
}

fn updater_configured(handle: &tauri::AppHandle) -> bool {
    handle
        .config()
        .plugins
        .0
        .get("updater")
        .and_then(|updater| updater.get("pubkey"))
        .and_then(|key| key.as_str())
        .is_some_and(|key| !key.is_empty())
}

#[derive(Default)]
struct FoundUpdate(Mutex<Option<tauri_plugin_updater::Update>>);

#[derive(Default)]
struct FetchedUpdate(Mutex<Option<Vec<u8>>>);

#[derive(serde::Serialize)]
struct UpdateReport {
    status: &'static str,
    version: Option<String>,
    error: Option<String>,
}

fn update_report(status: &'static str, version: Option<String>, error: Option<String>) -> UpdateReport {
    UpdateReport { status, version, error }
}

#[tauri::command]
async fn check_for_update(app: tauri::AppHandle) -> UpdateReport {
    if !updater_configured(&app) {
        return update_report("unconfigured", None, None);
    }
    let updater = match app.updater() {
        Ok(updater) => updater,
        Err(err) => return update_report("failed", None, Some(err.to_string())),
    };
    match updater.check().await {
        Ok(Some(update)) => {
            let version = update.version.clone();
            if let Ok(mut slot) = app.state::<FoundUpdate>().0.lock() {
                *slot = Some(update);
            }
            update_report("available", Some(version), None)
        }
        Ok(None) => update_report("current", None, None),
        Err(err) => update_report("failed", None, Some(err.to_string())),
    }
}

#[tauri::command]
async fn download_update(app: tauri::AppHandle) -> Result<(), String> {
    let update = app
        .state::<FoundUpdate>()
        .0
        .lock()
        .ok()
        .and_then(|slot| slot.clone())
        .ok_or_else(|| "No update is waiting.".to_string())?;
    let bytes = update.download(|_, _| {}, || {}).await.map_err(|err| err.to_string())?;
    if let Ok(mut slot) = app.state::<FetchedUpdate>().0.lock() {
        *slot = Some(bytes);
    }
    Ok(())
}

#[tauri::command]
async fn install_update(app: tauri::AppHandle) -> Result<(), String> {
    let update = app.state::<FoundUpdate>().0.lock().ok().and_then(|slot| slot.clone());
    let bytes = app.state::<FetchedUpdate>().0.lock().ok().and_then(|mut slot| slot.take());
    let (Some(update), Some(bytes)) = (update, bytes) else { return Err("No update is waiting.".to_string()) };
    update.install(bytes).map_err(|err| err.to_string())?;
    kill_backend(&app);
    app.restart()
}

fn check_for_updates(handle: tauri::AppHandle) {
    if !updater_configured(&handle) {
        return;
    }
    tauri::async_runtime::spawn(async move {
        let Ok(updater) = handle.updater() else { return };
        let Ok(Some(update)) = updater.check().await else { return };
        let install = handle
            .dialog()
            .message(format!("FormDesign {} is available. Install it and restart?", update.version))
            .title("Update available")
            .buttons(MessageDialogButtons::OkCancel)
            .blocking_show();
        if install && update.download_and_install(|_, _| {}, || {}).await.is_ok() {
            kill_backend(&handle);
            handle.restart();
        }
    });
}

fn move_old_app_folders() {
    const OLD: &str = "ai.nodemode.formdes";
    const NEW: &str = "ai.nodemode.formdesign";
    let env = |key: &str| std::env::var_os(key).filter(|v| !v.is_empty()).map(std::path::PathBuf::from);
    let mut bases: Vec<std::path::PathBuf> = Vec::new();
    #[cfg(target_os = "macos")]
    if let Some(home) = env("HOME") {
        let library = home.join("Library");
        bases.extend([library.join("WebKit"), library.join("Application Support"), library.join("Caches")]);
    }
    #[cfg(all(unix, not(target_os = "macos")))]
    if let Some(home) = env("HOME") {
        bases.push(env("XDG_DATA_HOME").unwrap_or_else(|| home.join(".local").join("share")));
        bases.push(env("XDG_CONFIG_HOME").unwrap_or_else(|| home.join(".config")));
        bases.push(env("XDG_CACHE_HOME").unwrap_or_else(|| home.join(".cache")));
    }
    #[cfg(windows)]
    bases.extend(["LOCALAPPDATA", "APPDATA"].into_iter().filter_map(env));
    for base in bases {
        let (old, new) = (base.join(OLD), base.join(NEW));
        if old.is_dir() && !new.exists() {
            let _ = std::fs::rename(&old, &new);
        }
    }
}

fn main() {
    #[cfg(target_os = "linux")]
    system_wayland::use_system_wayland();
    reveal::mark_launch();
    move_old_app_folders();
    let builder = tauri::Builder::default();
    #[cfg(target_os = "linux")]
    let builder = builder.manage(desktop_entry::DesktopEntry::default());
    let app = builder
        .on_window_event(|window, event| {
            if let WindowEvent::CloseRequested { api, .. } = event {
                if window.label() == "main" && session_guard::hold(window.app_handle()) {
                    api.prevent_close();
                }
                return;
            }
            if window.label() == "main"
                && matches!(
                    event,
                    WindowEvent::Resized(_)
                        | WindowEvent::Focused(_)
                        | WindowEvent::ThemeChanged(_)
                        | WindowEvent::ScaleFactorChanged { .. }
                )
            {
                traffic_lights::place(window);
            }
        })
        .plugin(tauri_plugin_single_instance::init(|app, args, cwd| {
            let paths = args.into_iter().skip(1).filter(|a| !a.starts_with('-')).map(|a| std::path::Path::new(&cwd).join(a).display().to_string()).collect();
            if let Some(window) = app.get_webview_window("main") {
                let _ = window.unminimize();
                let _ = window.set_focus();
            }
            session_guard::offer(app, paths);
        }))
        .plugin(tauri_plugin_shell::init())
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_updater::Builder::new().build())
        .manage(Backend(Mutex::new(None)))
        .manage(native::NativeState::default())
        .manage(FoundUpdate::default())
        .manage(FetchedUpdate::default())
        .invoke_handler(tauri::generate_handler![
            native::native_canvas_start,
            native::native_canvas_frame,
            native::native_canvas_tile,
            native::native_canvas_resize,
            native::native_canvas_stop,
            traffic_lights::set_window_title,
            reveal::app_ready,
            text_edit::text_edit,
            desktop_entry_status,
            desktop_entry_set,
            ui_scale::ui_scale_get,
            ui_scale::ui_scale_set,
            session_guard::quit_ack,
            session_guard::quit_now,
            session_guard::window_ready,
            titlebar::titlebar_get,
            titlebar::titlebar_set,
            window_store::window_store_set,
            check_for_update,
            download_update,
            install_update
        ])
        .setup(|app| {
            session_guard::offer(app.handle(), session_guard::from_args());
            #[cfg(target_os = "linux")]
            desktop_entry::sync(app.handle(), &DESKTOP);
            let handle = app.handle().clone();
            reveal::round_splash(&handle);
            let started = app.shell().sidecar("formdesign-engine").map_err(|_| engine_start::Failure::Missing).and_then(|engine| {
                let mut cmd = engine
                    .env("FORMDESIGN_PORT", "8196")
                    .env("FORMDESIGN_WINDOW_KEY_STDOUT", "1")
                    .env(engine_start::SHELL_ENV, std::process::id().to_string());
                if let Some(core) = core_path() {
                    cmd = cmd.env("FORMDESIGN_CORE", core);
                }
                cmd.spawn().map_err(|err| engine_start::Failure::NotStarted(err.to_string()))
            });
            let (mut rx, child) = match started {
                Ok(pair) => pair,
                Err(failure) => {
                    std::thread::spawn(move || engine_failed(&handle, failure, &engine_start::Tail::default()));
                    return Ok(());
                }
            };
            #[cfg(windows)]
            win_job::hold_pid(child.pid());
            if let Ok(mut guard) = app.state::<Backend>().0.lock() {
                guard.replace(child);
            }
            tauri::async_runtime::spawn(async move {
                let pattern = regex::Regex::new(r"http://127\.0\.0\.1:(\d+)").ok();
                let key_pattern = regex::Regex::new(r"formdesign-window-key: ([A-Za-z0-9_-]{32,})").ok();
                let (tx, mut events) = tauri::async_runtime::channel::<EngineStep>(64);
                let late = tx.clone();
                tauri::async_runtime::spawn(async move {
                    while let Some(event) = rx.recv().await {
                        if tx.send(Ok(event)).await.is_err() {
                            break;
                        }
                    }
                    let _ = tx.send(Err(None)).await;
                });
                start_limit(&late, engine_start::Wait::Address.limit(), Some(engine_start::Wait::Address));
                let mut port: Option<u16> = None;
                let mut key: Option<String> = None;
                let mut waiting = false;
                let mut stopped = false;
                let mut tail = engine_start::Tail::default();
                let mut failure = engine_start::Failure::Stopped(None);
                while let Some(step) = events.recv().await {
                    let text = match step {
                        Ok(CommandEvent::Stdout(bytes)) => {
                            let text = String::from_utf8_lossy(&bytes).into_owned();
                            if key.is_none() {
                                key = key_pattern.as_ref().and_then(|p| p.captures(&text)).map(|found| found[1].to_string());
                            }
                            text
                        }
                        Ok(CommandEvent::Stderr(bytes)) => String::from_utf8_lossy(&bytes).into_owned(),
                        Ok(CommandEvent::Terminated(ended)) => {
                            failure = engine_start::Failure::Stopped(ended.code);
                            stopped = true;
                            start_limit(&late, engine_start::EXIT_WAIT, None);
                            continue;
                        }
                        Ok(_) => continue,
                        Err(None) => break,
                        Err(Some(_)) if stopped => break,
                        Err(Some(engine_start::Wait::Address)) if port.is_some() => continue,
                        Err(Some(wait)) => {
                            failure = engine_start::Failure::TimedOut(wait);
                            break;
                        }
                    };
                    for line in text.lines() {
                        tail.push(line);
                    }
                    if port.is_none() {
                        port = pattern.as_ref().and_then(|p| p.captures(&text)).and_then(|found| found[1].parse::<u16>().ok());
                    }
                    if port.is_some() && key.is_some() {
                        break;
                    }
                    if port.is_some() && !waiting {
                        waiting = true;
                        start_limit(&late, engine_start::Wait::Key.limit(), Some(engine_start::Wait::Key));
                    }
                }
                drop(late);
                let origin = port.map(|found| format!("http://127.0.0.1:{found}")).unwrap_or_default();
                let key_script = match &key {
                    Some(value) => format!("if (window.location.origin === {origin:?}) {{ window.__FORMDESIGN_WINDOW_KEY = {value:?}; }}"),
                    None => String::new(),
                };
                let url = port.filter(|_| key.is_some()).and_then(|found| format!("http://127.0.0.1:{found}").parse::<tauri::Url>().ok());
                match url {
                    Some(url) => {
                        let (width, height) = handle
                            .primary_monitor()
                            .ok()
                            .flatten()
                            .map(|monitor| {
                                let size = monitor.size();
                                let scale = monitor.scale_factor();
                                ((size.width as f64 / scale) * SCREEN_FRACTION, (size.height as f64 / scale) * SCREEN_FRACTION)
                            })
                            .unwrap_or(FALLBACK_LOGICAL);
                        let preset = match std::env::var("FORMDESIGN_RENDERER").as_deref() {
                            Ok("native") => "window.__FORMDESIGN_RENDERER__ = 'native';",
                            _ => "",
                        };
                        let builder = WebviewWindowBuilder::new(&handle, "main", WebviewUrl::External(url))
                            .transparent(true)
                            .visible(reveal::BUILD_VISIBLE)
                            .background_color(reveal::BACKGROUND)
                            .initialization_script(window_store::script(&handle, &origin))
                            .initialization_script(preset)
                            .initialization_script(key_script)
                            .initialization_script(titlebar::script(&handle))
                            .initialization_script_for_all_frames(browser_menu::FRAMES)
                            .decorations(titlebar::decorated(&handle))
                            .title("FormDesign")
                            .inner_size(width, height)
                            .min_inner_size(MIN_LOGICAL.0, MIN_LOGICAL.1)
                            .center();
                        #[cfg(target_os = "macos")]
                        let builder = builder.title_bar_style(tauri::TitleBarStyle::Overlay).hidden_title(true);
                        let builder = builder.on_page_load(|window, payload| {
                            if matches!(payload.event(), tauri::webview::PageLoadEvent::Started) {
                                ui_scale::apply(window.as_ref());
                            }
                            if matches!(payload.event(), tauri::webview::PageLoadEvent::Finished) {
                                traffic_lights::place(&window.as_ref().window());
                            }
                        });
                        if let Ok(window) = builder.build() {
                            reveal::conceal(&window);
                            traffic_lights::place(&window.as_ref().window());
                        } else {
                            engine_failed(&handle, engine_start::Failure::Window, &engine_start::Tail::default());
                            return;
                        }
                        check_for_updates(handle.clone());
                        while let Some(step) = events.recv().await {
                            if let Ok(CommandEvent::Terminated(ended)) = step {
                                engine_gone(&handle, ended.code);
                                break;
                            }
                        }
                    }
                    None => engine_failed(&handle, failure, &tail),
                }
            });
            Ok(())
        })
        .build(tauri::generate_context!());
    let Ok(app) = app else {
        eprintln!("formdesign: the desktop shell could not start");
        std::process::exit(1);
    };
    app.run(|handle, event| match event {
        RunEvent::ExitRequested { api, code, .. } => {
            if code.is_none() && session_guard::hold(handle) {
                api.prevent_exit();
            }
        }
        #[cfg(any(target_os = "macos", target_os = "ios"))]
        RunEvent::Opened { urls } => {
            let paths = urls.into_iter().filter_map(|u| u.to_file_path().ok()).map(|p| p.display().to_string()).collect();
            session_guard::offer(handle, paths);
        }
        RunEvent::Exit => kill_backend(handle),
        _ => {}
    });
}
