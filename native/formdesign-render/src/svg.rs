use std::borrow::Cow;
use std::sync::Arc;

use krilla::geom::Size;
use krilla::page::PageSettings;
use krilla_svg::{SurfaceExt, SvgSettings};
use usvg::fontdb::Database;

pub const PT_PER_PX: f64 = 0.75;
const MAX_SIDE: f64 = 14400.0;

/// Family names with a word that starts with a digit are not CSS names until they are quoted, and some writers leave
/// the quotes out. Inter, the default typeface of the drawing editor and of FormPath, is not among the bundled fonts:
/// Inter Tight stands in for it where the computer has no Inter.
fn named_families(svg: &[u8]) -> Cow<'_, [u8]> {
    let Ok(text) = std::str::from_utf8(svg) else { return Cow::Borrowed(svg) };
    let digits = fancy_regex::Regex::new(r#"font-family="((?:[^"',]* )?\d[^"',]*)""#).expect("a fixed pattern");
    let inter = fancy_regex::Regex::new(r#"(font-family="(?:[^"]*, ?)?)Inter(?=[,"])"#).expect("a fixed pattern");
    let quoted = digits.replace_all(text, "font-family=\"'$1'\"");
    match inter.replace_all(&quoted, "${1}Inter, 'Inter Tight'") {
        Cow::Owned(s) => Cow::Owned(s.into_bytes()),
        Cow::Borrowed(_) => match quoted {
            Cow::Borrowed(_) => Cow::Borrowed(svg),
            Cow::Owned(s) => Cow::Owned(s.into_bytes()),
        },
    }
}

/// The one reader of SVG files. Nothing outside the file is read: only pictures inside it as data addresses are drawn.
pub fn read(data: &[u8], fonts: Database) -> Result<usvg::Tree, String> {
    let bare = fonts.is_empty();
    let options = usvg::Options {
        font_resolver: if bare { usvg::FontResolver { select_font: Box::new(|_, _| None), select_fallback: Box::new(|_, _, _| None) } } else { Default::default() },
        image_href_resolver: usvg::ImageHrefResolver { resolve_data: usvg::ImageHrefResolver::default_data_resolver(), resolve_string: Box::new(|_, _| None) },
        fontdb: Arc::new(fonts),
        font_family: "Source Serif 4".into(),
        ..Default::default()
    };
    usvg::Tree::from_data(&named_families(data), &options).map_err(|e| e.to_string())
}

fn points(t: &usvg::Tree) -> Result<(f64, f64), String> {
    let (w, h) = (t.size().width() as f64 * PT_PER_PX, t.size().height() as f64 * PT_PER_PX);
    if w > MAX_SIDE || h > MAX_SIDE { Err(format!("the drawing is {w:.0} by {h:.0} points, and the limit is {MAX_SIDE:.0}")) } else { Ok((w, h)) }
}

pub fn size(data: &[u8]) -> Result<(f64, f64), String> {
    points(&read(data, Database::new())?)
}

pub fn to_pdf(data: &[u8], fonts: Database) -> Result<Vec<u8>, String> {
    let t = read(data, fonts)?;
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
