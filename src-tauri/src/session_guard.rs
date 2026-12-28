//! The window decides when FormDesign may close: closing the main window, Cmd+Q and the system's quit all ask the
//! window first, so it can offer to save each document with unsaved changes. If the window does not answer within
//! three seconds (its engine or its page is gone), the app closes as before, so a hung window can never keep it open.
//!
//! Files handed to the app by the system (a double-clicked .fdes, Open With, a file dropped on the Dock icon, or the
//! paths a launcher passes on Windows and Linux) wait here until the window asks for them, then arrive as events.

use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Mutex;
use std::time::Duration;

use tauri::{Emitter, Manager};

pub const QUIT_EVENT: &str = "formdesign://quit-requested";
pub const OPEN_EVENT: &str = "formdesign://open-files";
const ANSWER_WAIT: Duration = Duration::from_secs(3);
const OPENABLE: &[&str] = &["fdes", "fdoc", "idml", "pdf", "pub", "qxd", "qxp", "pmd", "p65", "pm6", "pm5", "pm4", "pm3", "pt5", "pt6", "dxf", "dwg", "indd", "indt", "indb", "inx"];

static QUIT_OK: AtomicBool = AtomicBool::new(false);
static ANSWERED: AtomicBool = AtomicBool::new(false);
static WINDOW_READY: AtomicBool = AtomicBool::new(false);
static PENDING: Mutex<Vec<String>> = Mutex::new(Vec::new());

/// True when the close or quit was held back for the window to answer; false when it may go ahead.
pub fn hold(handle: &tauri::AppHandle) -> bool {
    if QUIT_OK.load(Ordering::SeqCst) {
        return false;
    }
    let Some(window) = handle.get_webview_window("main") else { return false };
    if !WINDOW_READY.load(Ordering::SeqCst) {
        return false;
    }
    ANSWERED.store(false, Ordering::SeqCst);
    if window.emit(QUIT_EVENT, ()).is_err() {
        return false;
    }
    let late = handle.clone();
    std::thread::spawn(move || {
        std::thread::sleep(ANSWER_WAIT);
        if !ANSWERED.load(Ordering::SeqCst) && !QUIT_OK.swap(true, Ordering::SeqCst) {
            late.exit(0);
        }
    });
    true
}

/// The window has the quit request and is asking about unsaved documents.
#[tauri::command]
pub fn quit_ack() {
    ANSWERED.store(true, Ordering::SeqCst);
}

/// Every document is saved or let go: close FormDesign.
#[tauri::command]
pub fn quit_now(app: tauri::AppHandle) {
    release();
    app.exit(0);
}

/// Lets the next close or quit go ahead without asking the window.
pub fn release() {
    QUIT_OK.store(true, Ordering::SeqCst);
}

fn openable(path: &str) -> bool {
    std::path::Path::new(path)
        .extension()
        .and_then(|e| e.to_str())
        .is_some_and(|e| OPENABLE.contains(&e.to_ascii_lowercase().as_str()))
}

/// Paths the system handed over: kept until the window asks, sent at once when it already has.
pub fn offer(handle: &tauri::AppHandle, paths: Vec<String>) {
    let paths: Vec<String> = paths.into_iter().filter(|p| openable(p)).collect();
    if paths.is_empty() {
        return;
    }
    if WINDOW_READY.load(Ordering::SeqCst) {
        if let Some(window) = handle.get_webview_window("main") {
            let _ = window.emit(OPEN_EVENT, &paths);
            let _ = window.set_focus();
            return;
        }
    }
    if let Ok(mut pending) = PENDING.lock() {
        pending.extend(paths);
    }
}

/// The paths a launcher passed on the command line (Windows and Linux open a file this way).
pub fn from_args() -> Vec<String> {
    std::env::args().skip(1).filter(|a| !a.starts_with('-')).collect()
}

/// Called once by the window when it can open documents and answer quit requests; returns the files waiting.
#[tauri::command]
pub fn window_ready() -> Vec<String> {
    WINDOW_READY.store(true, Ordering::SeqCst);
    PENDING.lock().map(|mut p| std::mem::take(&mut *p)).unwrap_or_default()
}
