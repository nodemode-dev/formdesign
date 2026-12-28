fn main() {
    tauri_build::try_build(tauri_build::Attributes::new().app_manifest(tauri_build::AppManifest::new().commands(&[
        "native_canvas_start",
        "native_canvas_frame",
        "native_canvas_tile",
        "native_canvas_resize",
        "native_canvas_stop",
        "set_window_title",
        "app_ready",
        "text_edit",
        "desktop_entry_status",
        "desktop_entry_set",
        "ui_scale_get",
        "ui_scale_set",
        "quit_ack",
        "quit_now",
        "window_ready",
        "titlebar_get",
        "titlebar_set",
        "window_store_set",
        "check_for_update",
        "download_update",
        "install_update",
    ])))
    .expect("the tauri build failed");
}
