use std::sync::{Arc, OnceLock};

use krilla::geom::Size;
use krilla::page::PageSettings;
use krilla_svg::{SurfaceExt, SvgSettings};
use usvg::fontdb::Database;

const PT_PER_PX: f64 = 0.75;
const MAX_SIDE: f64 = 14400.0;

static BUNDLED: OnceLock<&'static [&'static [u8]]> = OnceLock::new();

pub fn bundle(fonts: &'static [&'static [u8]]) {
    let _ = BUNDLED.set(fonts);
}

fn fonts() -> Arc<Database> {
    static FONTS: OnceLock<Arc<Database>> = OnceLock::new();
    FONTS
        .get_or_init(|| {
            let mut db = Database::new();
            for data in BUNDLED.get().copied().unwrap_or_default() {
                db.load_font_data(data.to_vec());
            }
            for dir in std::env::var_os("FORMDESIGN_FONT_DIRS").iter().flat_map(std::env::split_paths) {
                db.load_fonts_dir(dir);
            }
            if std::env::var("FORMDESIGN_SYSTEM_FONTS").map(|v| v != "0").unwrap_or(true) {
                db.load_system_fonts();
            }
            db.set_serif_family("Source Serif 4");
            db.set_sans_serif_family("Source Sans 3");
            Arc::new(db)
        })
        .clone()
}

fn tree(data: &[u8], text: bool) -> Result<usvg::Tree, String> {
    let options = usvg::Options {
        image_href_resolver: usvg::ImageHrefResolver { resolve_data: usvg::ImageHrefResolver::default_data_resolver(), resolve_string: Box::new(|_, _| None) },
        fontdb: if text { fonts() } else { Arc::new(Database::new()) },
        font_family: "Source Serif 4".into(),
        ..Default::default()
    };
    usvg::Tree::from_data(data, &options).map_err(|e| e.to_string())
}

fn points(t: &usvg::Tree) -> Result<(f64, f64), String> {
    let (w, h) = (t.size().width() as f64 * PT_PER_PX, t.size().height() as f64 * PT_PER_PX);
    if w > MAX_SIDE || h > MAX_SIDE { Err(format!("the drawing is {w:.0} by {h:.0} points, and the limit is {MAX_SIDE:.0}")) } else { Ok((w, h)) }
}

pub fn size(data: &[u8]) -> Result<(f64, f64), String> {
    points(&tree(data, false)?)
}

pub fn to_pdf(data: &[u8]) -> Result<Vec<u8>, String> {
    let t = tree(data, true)?;
    let (w, h) = points(&t)?;
    let size = Size::from_wh(w as f32, h as f32).ok_or("the drawing has no size")?;
    let mut doc = krilla::Document::new();
    let mut page = doc.start_page_with(PageSettings::new(size));
    let mut surface = page.surface();
    surface.draw_svg(&t, size, SvgSettings::default()).ok_or("the drawing could not be drawn")?;
    surface.finish();
    page.finish();
    doc.finish().map_err(|e| format!("{e:?}"))
}
