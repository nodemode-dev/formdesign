use std::collections::HashMap;
use std::io::{Cursor, Read};
use std::sync::Arc;

use formdesign_model::attrs::Attrs;
use formdesign_model::color::{Color, Gradient, Paint, Stop, Swatch, SwatchValue};
use formdesign_model::doc::{Doc, DocSettings, Home, Hyperlink, Intent, LinkDest, LinkSource};
use formdesign_model::geom::{Affine, BezPath, Edges, Point, Rect};
use formdesign_model::ids::{AssetId, ItemId, LayerId, ParentId, StoryId};
use formdesign_model::item::{Asset, AutoSize, Corner, FirstBaseline, Graphic, Item, ItemKind, PathText, Shape, Stroke, StrokeAlign, TextFrame, TextWrap, VJust, WrapMode};
use formdesign_model::page::{Layer, Page, Parent, Section, Spread};
use formdesign_model::story::{BreakKind, Inline, Marker, Para, Seg, Table, TableCell};
use formdesign_model::style::{BASIC_PARA, NamedStyle, StyleKind};
use serde_json::{Value, json};

use super::dom::{El, Node, parse};
use super::unb64;

struct Ctx {
    files: HashMap<String, String>,
    paints: HashMap<String, Paint>,
    pstyles: HashMap<String, String>,
    cstyles: HashMap<String, String>,
    ostyles: HashMap<String, String>,
    layers: HashMap<String, LayerId>,
    masters: HashMap<String, ParentId>,
    stories: HashMap<String, StoryId>,
    frames: Vec<(String, ItemId, String, String, String)>,
    pending_anchors: Vec<(ItemId, StoryId)>,
    item_ids: HashMap<String, ItemId>,
    topics: HashMap<String, (String, String, String)>,
    sources: HashMap<String, (StoryId, usize, usize)>,
    dests: HashMap<String, String>,
    nested: usize,
    story_hangs: bool,
}

fn labelled(el: &El, key: &str) -> Option<String> {
    el.prop("Label")?.all("KeyValuePair").iter().find(|p| p.attr("Key") == Some(key)).and_then(|p| p.attr("Value")).map(str::to_string)
}

fn topics(c: &mut Ctx, el: &El, parent: Option<&str>, refs: &HashMap<String, String>) {
    for t in el.all("Topic") {
        let name = t.attr("Name").unwrap_or("").to_string();
        let see = t.all("CrossReference").iter().find(|x| x.attr("CrossReferenceType") == Some("See")).and_then(|x| x.attr("ReferencedTopic")).and_then(|r| refs.get(r)).cloned().unwrap_or_default();
        let (topic, sub) = match parent {
            Some(p) => (p.to_string(), name.clone()),
            None => (name.clone(), String::new()),
        };
        c.topics.insert(t.attr("Self").unwrap_or("").to_string(), (topic, sub, see));
        topics(c, t, parent.or(Some(&name)), refs);
    }
}

fn wrap_of(w: &El) -> Option<TextWrap> {
    let mode = match w.attr("TextWrapMode") {
        Some("BoundingBoxTextWrap") => WrapMode::BoundingBox,
        Some("Contour") => WrapMode::Contour,
        Some("JumpObjectTextWrap") => WrapMode::JumpObject,
        Some("NextColumnTextWrap") => WrapMode::NextColumn,
        _ => return None,
    };
    let o = w.prop("TextWrapOffset");
    let g = |k: &str| o.and_then(|o| o.num(k)).unwrap_or(0.0);
    let side = match w.attr("TextWrapSide") {
        Some("LeftSide") => "left",
        Some("RightSide") => "right",
        Some("LargestArea") => "largest",
        _ => "both",
    };
    Some(TextWrap { mode, offsets: Edges { top: g("Top"), bottom: g("Bottom"), inside: g("Left"), outside: g("Right") }, invert: w.flag("Inverse") == Some(true), side: side.into() })
}

fn corner_kind(option: Option<&str>) -> &'static str {
    match option {
        Some("BevelCorner") => "bevel",
        Some("InsetCorner") => "inset",
        Some("InverseRoundedCorner") => "inverse",
        Some("FancyCorner") => "fancy",
        _ => "rounded",
    }
}

fn matrix(s: Option<&str>) -> Affine {
    let n: Vec<f64> = s.unwrap_or("").split_whitespace().filter_map(|v| v.parse().ok()).collect();
    if n.len() == 6 { Affine::new([n[0], n[1], n[2], n[3], n[4], n[5]]) } else { Affine::IDENTITY }
}

fn pt(s: Option<&str>) -> Option<Point> {
    let n: Vec<f64> = s?.split_whitespace().filter_map(|v| v.parse().ok()).collect();
    (n.len() == 2).then(|| Point::new(n[0], n[1]))
}

fn unesc(s: &str) -> String {
    s.replace("%3a", ":").replace("%3A", ":")
}

fn style_name(r: &str) -> String {
    let n = r.split_once('/').map(|(_, n)| n).unwrap_or(r);
    let n = unesc(n);
    match n.as_str() {
        "$ID/NormalParagraphStyle" | "$ID/[Basic Paragraph]" => BASIC_PARA.into(),
        "$ID/[No paragraph style]" => "No Paragraph Style".into(),
        "$ID/[No character style]" => "None".into(),
        "$ID/[None]" => "None".into(),
        "$ID/[Basic Table]" => "Basic Table".into(),
        "$ID/[No table style]" => "No Table Style".into(),
        "$ID/[Normal Graphics Frame]" => "Basic Graphics Frame".into(),
        "$ID/[Normal Text Frame]" => "Basic Text Frame".into(),
        other => {
            let o = other.strip_prefix("$ID/").unwrap_or(other);
            o.rsplit(':').next().unwrap_or(o).to_string()
        }
    }
}

fn color_of(space: &str, v: &str) -> Option<Color> {
    let n: Vec<f64> = v.split_whitespace().filter_map(|x| x.parse().ok()).collect();
    match (space, n.len()) {
        ("CMYK", 4) => Some(Color::Cmyk([n[0] / 100.0, n[1] / 100.0, n[2] / 100.0, n[3] / 100.0])),
        ("RGB", 3) => Some(Color::Rgb([n[0] / 255.0, n[1] / 255.0, n[2] / 255.0])),
        ("LAB", 3) => Some(Color::Lab([n[0], n[1], n[2]])),
        _ => None,
    }
}

fn path_of(el: &El) -> Option<(BezPath, bool)> {
    let geo = el.prop("PathGeometry")?;
    let mut p = BezPath::new();
    let mut closed_all = true;
    for g in geo.all("GeometryPathType") {
        let open = g.attr("PathOpen") == Some("true");
        closed_all &= !open;
        let pts: Vec<(Point, Point, Point)> = g
            .child("PathPointArray")
            .map(|a| a.all("PathPointType").iter().filter_map(|pp| Some((pt(pp.attr("Anchor"))?, pt(pp.attr("LeftDirection"))?, pt(pp.attr("RightDirection"))?))).collect())
            .unwrap_or_default();
        if pts.is_empty() {
            continue;
        }
        p.move_to(pts[0].0);
        let n = pts.len();
        let segs = if open { n - 1 } else { n };
        for i in 0..segs {
            let a = pts[i];
            let b = pts[(i + 1) % n];
            if (a.2 - a.0).hypot() < 1e-6 && (b.1 - b.0).hypot() < 1e-6 {
                p.line_to(b.0);
            } else {
                p.curve_to(a.2, b.1, b.0);
            }
        }
        if !open {
            p.close_path();
        }
    }
    (!p.elements().is_empty()).then_some((p, closed_all))
}

fn shape_of(el: &El) -> Shape {
    let Some((path, closed)) = path_of(el) else { return Shape::Rect { rect: Rect::ZERO } };
    let bb = kurbo::Shape::bounding_box(&path);
    let curves = path.elements().iter().any(|e| matches!(e, kurbo::PathEl::CurveTo(..) | kurbo::PathEl::QuadTo(..)));
    let pts: Vec<Point> = path.elements().iter().filter_map(|e| match e {
        kurbo::PathEl::MoveTo(p) | kurbo::PathEl::LineTo(p) => Some(*p),
        _ => None,
    }).collect();
    match el.name.as_str() {
        "Oval" => Shape::Ellipse { rect: bb },
        "GraphicLine" if pts.len() == 2 && !curves => Shape::Line { from: (pts[0].x, pts[0].y), to: (pts[1].x, pts[1].y) },
        _ if closed && !curves && pts.len() == 4 && pts.iter().all(|p| ((p.x - bb.x0).abs() < 1e-3 || (p.x - bb.x1).abs() < 1e-3) && ((p.y - bb.y0).abs() < 1e-3 || (p.y - bb.y1).abs() < 1e-3)) => Shape::Rect { rect: bb },
        _ => Shape::Path { path, closed },
    }
}

impl Ctx {
    fn file(&self, name: &str) -> Option<El> {
        self.files.get(name).and_then(|s| parse(s).ok())
    }

    fn paint(&self, r: Option<&str>) -> Option<Paint> {
        let r = r?;
        if r == "n" || r.is_empty() {
            return None;
        }
        Some(self.paints.get(r).cloned().unwrap_or_else(|| {
            let n = unesc(r.split_once('/').map(|(_, n)| n).unwrap_or(r));
            if n == "None" { Paint::None } else { Paint::Swatch { name: n, tint: 1.0 } }
        }))
    }

    fn paint_value(&self, r: Option<&str>) -> Option<Value> {
        self.paint(r).map(|p| p.to_value())
    }

    fn char_attrs(&self, el: &El, a: &mut Attrs) {
        let num = |k: &str| el.num(k);
        for (key, idml, f) in [("size", "PointSize", 1.0), ("tracking", "Tracking", 1.0), ("hScale", "HorizontalScale", 0.01), ("vScale", "VerticalScale", 0.01), ("baselineShift", "BaselineShift", 1.0), ("skew", "Skew", 1.0), ("strokeWeight", "StrokeWeight", 1.0)] {
            if let Some(v) = num(idml) {
                a.insert(key.into(), json!(v * f));
            }
        }
        if let Some(v) = num("FillTint").filter(|v| *v >= 0.0) {
            a.insert("fillTint".into(), json!(v / 100.0));
        }
        if let Some(v) = el.attr("KerningMethod") {
            a.insert("kerning".into(), json!(if v.contains("Optical") { "optical" } else if v.ends_with("None") { "none" } else { "metrics" }));
        }
        if let Some(v) = el.attr("FontStyle") {
            a.insert("fontStyle".into(), json!(v));
        }
        for (k, idml) in [("underline", "Underline"), ("strike", "StrikeThru"), ("ligatures", "Ligatures"), ("noBreak", "NoBreak")] {
            if let Some(v) = el.flag(idml) {
                a.insert(k.into(), json!(v));
            }
        }
        if let Some(v) = el.attr("Capitalization") {
            a.insert("caps".into(), json!(match v {
                "AllCaps" => "allCaps",
                "SmallCaps" => "smallCaps",
                "CapToSmallCap" => "allSmallCaps",
                _ => "normal",
            }));
        }
        if let Some(v) = el.attr("Position") {
            a.insert("position".into(), json!(match v {
                "Superscript" | "OTSuperscript" => "superscript",
                "Subscript" | "OTSubscript" => "subscript",
                "OTNumerator" => "numerator",
                "OTDenominator" => "denominator",
                _ => "normal",
            }));
        }
        if let Some(v) = self.paint_value(el.attr("FillColor")) {
            a.insert("fill".into(), v);
        }
        if let Some(v) = self.paint_value(el.attr("StrokeColor")) {
            a.insert("stroke".into(), v);
        }
        if let Some(v) = el.attr("AppliedLanguage") {
            let l = unesc(v.trim_start_matches("$ID/"));
            a.insert("language".into(), json!(lang(&l)));
        }
        if let Some(p) = el.child("Properties") {
            if let Some(f) = p.child("AppliedFont") {
                a.insert("font".into(), json!(f.text()));
            }
            if let Some(l) = p.child("Leading") {
                let t = l.text();
                match t.trim().parse::<f64>() {
                    Ok(v) => {
                        a.insert("leading".into(), json!(v));
                    }
                    Err(_) => {
                        a.insert("leading".into(), json!("auto"));
                    }
                }
            }
        }
    }

    fn para_attrs(&self, el: &El, a: &mut Attrs) {
        self.char_attrs(el, a);
        for (key, idml, f) in [
            ("leftIndent", "LeftIndent", 1.0),
            ("rightIndent", "RightIndent", 1.0),
            ("firstIndent", "FirstLineIndent", 1.0),
            ("lastIndent", "LastLineIndent", 1.0),
            ("spaceBefore", "SpaceBefore", 1.0),
            ("spaceAfter", "SpaceAfter", 1.0),
            ("autoLeading", "AutoLeading", 0.01),
            ("hyphZone", "HyphenationZone", 1.0),
        ] {
            if let Some(v) = el.num(idml) {
                a.insert(key.into(), json!(v * f));
            }
        }
        for (key, idml) in [("dropLines", "DropCapLines"), ("dropChars", "DropCapCharacters"), ("hyphMinWord", "HyphenateWordsLongerThan"), ("hyphAfter", "HyphenateAfterFirst"), ("hyphBefore", "HyphenateBeforeLast"), ("hyphLimit", "HyphenateLadderLimit"), ("keepNext", "KeepWithNext"), ("keepFirst", "KeepFirstLines"), ("keepLast", "KeepLastLines"), ("startAt", "NumberingStartAt")] {
            if let Some(v) = el.num(idml) {
                a.insert(key.into(), json!(v.round() as i64));
            }
        }
        for (key, idml) in [("hyphenate", "Hyphenation"), ("hyphCaps", "HyphenateCapitalizedWords"), ("keepTogether", "KeepAllLinesTogether"), ("balance", "BalanceRaggedLines")] {
            if let Some(v) = el.flag(idml) {
                a.insert(key.into(), json!(v));
            }
        }
        if let Some(v) = el.attr("Justification") {
            a.insert("align".into(), json!(match v {
                "CenterAlign" => "center",
                "RightAlign" => "right",
                "LeftJustified" => "justify",
                "CenterJustified" => "justifyCenter",
                "RightJustified" => "justifyRight",
                "FullyJustified" => "justifyAll",
                "ToBindingSide" => "towardsSpine",
                "AwayFromBindingSide" => "awayFromSpine",
                _ => "left",
            }));
        }
        if let Some(v) = el.attr("StartParagraph") {
            a.insert("start".into(), json!(match v {
                "NextColumn" => "nextColumn",
                "NextFrame" => "nextFrame",
                "NextPage" => "nextPage",
                "NextOddPage" => "nextOddPage",
                "NextEvenPage" => "nextEvenPage",
                _ => "anywhere",
            }));
        }
        if let Some(v) = el.attr("GridAlignment") {
            a.insert("gridAlign".into(), json!(v != "None"));
        }
        if let Some(v) = el.attr("BulletsAndNumberingListType") {
            a.insert("list".into(), json!(match v {
                "BulletList" => "bullet",
                "NumberedList" => "number",
                _ => "none",
            }));
        }
        for (key, pre) in [("ruleAbove", "RuleAbove"), ("ruleBelow", "RuleBelow")] {
            if el.flag(pre) == Some(true) {
                let color = self.paint_value(el.attr(&format!("{pre}Color"))).unwrap_or(json!("Black"));
                a.insert(key.into(), json!({
                    "weight": el.num(&format!("{pre}LineWeight")).unwrap_or(1.0), "color": color,
                    "offset": el.num(&format!("{pre}Offset")).unwrap_or(0.0), "left": el.num(&format!("{pre}LeftIndent")).unwrap_or(0.0),
                    "right": el.num(&format!("{pre}RightIndent")).unwrap_or(0.0),
                    "width": if el.attr(&format!("{pre}Width")) == Some("TextWidth") { "text" } else { "column" },
                }));
            }
        }
        for (key, prefix, normal) in [("wordSpace", "WordSpacing", [80.0, 100.0, 133.0]), ("letterSpace", "LetterSpacing", [0.0, 0.0, 0.0]), ("glyphScale", "GlyphScaling", [100.0, 100.0, 100.0])] {
            let v = ["Minimum", "Desired", "Maximum"].map(|p| el.num(&format!("{p}{prefix}")));
            if v.iter().any(Option::is_some) {
                a.insert(key.into(), json!([0, 1, 2].map(|i| v[i].unwrap_or(normal[i]) / 100.0)));
            }
        }
        if let Some(kind) = el.attr("SpanColumnType") {
            let count = el.prop("SpanSplitColumnCount").map(|x| x.text()).or_else(|| el.attr("SpanSplitColumnCount").map(str::to_string)).unwrap_or_default();
            let count = if count.trim() == "All" { -1 } else { count.trim().parse::<i64>().unwrap_or(0) };
            match kind {
                "SpanColumns" => {
                    a.insert("spanColumns".into(), json!(if count == 0 { -1 } else { count }));
                }
                "SplitColumns" => {
                    a.insert("splitColumns".into(), json!(count.max(2)));
                }
                _ => {
                    a.insert("spanColumns".into(), json!(0));
                    a.insert("splitColumns".into(), json!(0));
                }
            }
        }
        if let Some(v) = el.flag("IgnoreEdgeAlignment") {
            a.insert("opticalMargin".into(), json!(!v));
        }
        if let Some(v) = el.attr("NumberingExpression") {
            a.insert("numberFormat".into(), json!(v));
        }
        if let Some(c) = el.prop("BulletChar").and_then(|b| b.num("BulletCharacterValue")).and_then(|v| char::from_u32(v as u32)) {
            a.insert("bullet".into(), json!(c.to_string()));
        }
        if let Some(tl) = el.prop("TabList") {
            let tabs: Vec<Value> = tl
                .all("ListItem")
                .iter()
                .filter_map(|li| {
                    let pos: f64 = li.child("Position")?.text().trim().parse().ok()?;
                    let al = match li.child("Alignment").map(|x| x.text()).as_deref() {
                        Some("CenterAlign") => "center",
                        Some("RightAlign") => "right",
                        Some("CharacterAlign") => "decimal",
                        _ => "left",
                    };
                    Some(json!({"position": pos, "align": al, "leader": li.child("Leader").map(|x| x.text()).unwrap_or_default(), "alignOn": li.child("AlignmentCharacter").map(|x| x.text()).unwrap_or_else(|| ".".into())}))
                })
                .collect();
            a.insert("tabs".into(), Value::Array(tabs));
        }
    }
}

fn lang(l: &str) -> String {
    match l {
        "English: USA" | "English: USA Medical" => "en-US",
        "English: UK" => "en-GB",
        "English: Canadian" => "en-CA",
        "German: 2006 Reform" | "German: Reformed" | "German" => "de-DE",
        "French" => "fr-FR",
        "Spanish" | "Spanish: Castilian" => "es-ES",
        "Italian" => "it-IT",
        "Dutch: 2005 Reform" | "Dutch" => "nl-NL",
        "Portuguese" => "pt-PT",
        "Portuguese: Brazilian" => "pt-BR",
        "Swedish" => "sv-SE",
        "Danish" => "da-DK",
        "Norwegian: Bokmal" => "nb-NO",
        "Finnish" => "fi-FI",
        "Polish" => "pl-PL",
        "[No Language]" => "",
        _ if l.len() <= 16 && l.contains('-') && !l.contains(' ') => l,
        _ => "en-US",
    }
    .to_string()
}

fn mime(name: &str) -> String {
    match name.rsplit('.').next().unwrap_or("").to_ascii_lowercase().as_str() {
        "png" => "image/png",
        "gif" => "image/gif",
        "tif" | "tiff" => "image/tiff",
        "webp" => "image/webp",
        "pdf" | "ai" => "application/pdf",
        "psd" => "image/vnd.adobe.photoshop",
        "eps" => "application/postscript",
        _ => "image/jpeg",
    }
    .to_string()
}

fn uri_path(u: &str) -> String {
    let p = u.strip_prefix("file://").or_else(|| u.strip_prefix("file:")).unwrap_or(u);
    let mut out: Vec<u8> = Vec::new();
    let b = p.as_bytes();
    let mut i = 0;
    while i < b.len() {
        if b[i] == b'%'
            && i + 2 < b.len()
            && b[i + 1].is_ascii_hexdigit()
            && b[i + 2].is_ascii_hexdigit()
            && let Ok(v) = u8::from_str_radix(&p[i + 1..i + 3], 16)
        {
            out.push(v);
            i += 3;
            continue;
        }
        out.push(b[i]);
        i += 1;
    }
    String::from_utf8_lossy(&out).into_owned()
}

fn read_link(path: &str) -> Vec<u8> {
    use std::io::Read;
    const CAP: u64 = 256 << 20;
    if path.starts_with("\\\\") || path.starts_with("//") {
        return Vec::new();
    }
    let Ok(meta) = std::fs::metadata(path) else { return Vec::new() };
    if !meta.is_file() || meta.len() > CAP {
        return Vec::new();
    }
    let Ok(mut f) = std::fs::File::open(path) else { return Vec::new() };
    let mut head = [0u8; 12];
    if f.read_exact(&mut head).is_err() {
        return Vec::new();
    }
    let known = head.starts_with(b"\x89PNG")
        || head.starts_with(&[0xFF, 0xD8, 0xFF])
        || head.starts_with(b"GIF8")
        || head.starts_with(b"II*\0")
        || head.starts_with(b"MM\0*")
        || (head.starts_with(b"RIFF") && &head[8..12] == b"WEBP")
        || head.starts_with(b"%PDF")
        || head.starts_with(b"8BPS")
        || head.starts_with(b"%!PS")
        || head.starts_with(&[0xC5, 0xD0, 0xD3, 0xC6]);
    if !known {
        return Vec::new();
    }
    let mut data = head.to_vec();
    if f.take(CAP).read_to_end(&mut data).is_err() {
        return Vec::new();
    }
    data
}

const ITEM_TAGS: &[&str] = &["TextFrame", "Rectangle", "Oval", "Polygon", "GraphicLine", "Group"];

fn build_item(c: &mut Ctx, doc: &mut Doc, el: &El, xf: Affine, home: Home) -> Option<ItemId> {
    if !ITEM_TAGS.contains(&el.name.as_str()) {
        return None;
    }
    let layer = el.attr("ItemLayer").and_then(|l| c.layers.get(l)).copied().or_else(|| doc.layers.first().map(|l| l.id)).unwrap_or(LayerId(0));
    let shape = if el.name == "Group" { Shape::Rect { rect: Rect::ZERO } } else { shape_of(el) };
    let kind = match el.name.as_str() {
        "Group" => ItemKind::Group { children: Vec::new() },
        "TextFrame" => ItemKind::Text(TextFrame::new(StoryId(0))),
        _ => {
            let media = el.child("Image").or_else(|| el.child("PDF")).or_else(|| el.child("EPS")).or_else(|| el.child("ImportedPage"));
            match (media, el.attr("ContentType")) {
                (Some(_), _) | (None, Some("GraphicType")) => ItemKind::Graphic(Graphic { asset: None, content: Affine::IDENTITY, fitting: None }),
                _ => ItemKind::Plain,
            }
        }
    };
    let mut it = Item::new(ItemId(0), kind, shape, layer);
    it.xf = xf;
    it.name = el.attr("Name").filter(|n| !n.starts_with("$ID/")).unwrap_or("").to_string();
    it.fill = c.paint(el.attr("FillColor")).unwrap_or(Paint::None);
    if let (Some(t), Paint::Swatch { tint, .. }) = (el.num("FillTint").filter(|t| *t >= 0.0), &mut it.fill) {
        *tint = t / 100.0;
    }
    it.stroke = Stroke {
        paint: c.paint(el.attr("StrokeColor")).unwrap_or(Paint::None),
        weight: el.num("StrokeWeight").unwrap_or(if el.attr("StrokeColor").is_some_and(|s| s != "Swatch/None") { 1.0 } else { 0.0 }),
        align: match el.attr("StrokeAlignment") {
            Some("InsideAlignment") => StrokeAlign::Inside,
            Some("OutsideAlignment") => StrokeAlign::Outside,
            _ => StrokeAlign::Center,
        },
        ..Stroke::default()
    };
    if let (Some(t), Paint::Swatch { tint, .. }) = (el.num("StrokeTint").filter(|t| *t >= 0.0), &mut it.stroke.paint) {
        *tint = t / 100.0;
    }
    it.hidden = el.flag("Visible") == Some(false);
    it.locked = el.flag("Locked") == Some(true);
    it.nonprinting = el.flag("Nonprinting") == Some(true);
    if let Some(o) = el.child("TransparencySetting").and_then(|t| t.child("BlendingSetting")) {
        if let Some(op) = o.num("Opacity") {
            it.opacity = (op / 100.0).clamp(0.0, 1.0);
        }
        if let Some(b) = o.attr("BlendMode") {
            let mut s = b.to_string();
            if let Some(f) = s.get_mut(0..1) {
                f.make_ascii_lowercase();
            }
            it.blend = s;
        }
    }
    if let Some(os) = el.attr("AppliedObjectStyle") {
        let n = c.ostyles.get(os).cloned().unwrap_or_else(|| style_name(os));
        if n != "None" {
            it.style = Some(n);
        }
    }
    if let Some(r) = el.num("TopLeftCornerRadius").filter(|r| *r > 0.0)
        && el.attr("TopLeftCornerOption").is_some_and(|o| o != "None")
    {
        it.corner = Corner { radius: r, kind: corner_kind(el.attr("TopLeftCornerOption")).into(), each: Vec::new() };
    }
    if let Some(w) = el.child("TextWrapPreference") {
        it.wrap = wrap_of(w);
    }
    if let ItemKind::Text(tf) = &mut it.kind
        && let Some(p) = el.child("TextFramePreference")
    {
        if let Some(n) = p.num("TextColumnCount") {
            tf.columns = n.max(1.0) as u32;
        }
        if let Some(g) = p.num("TextColumnGutter") {
            tf.gutter = g;
        }
        if let Some(w) = p.num("TextColumnFixedWidth").filter(|w| *w > 0.0) {
            tf.fixed_column_width = Some(w);
        }
        if let Some(w) = p.num("TextColumnMaxWidth").filter(|w| *w > 0.0) {
            tf.max_column_width = w;
        }
        if p.flag("UseFixedColumnWidth") == Some(true) {
            tf.column_rule = formdesign_model::item::ColumnRule::Fixed;
        } else if p.flag("UseFlexibleColumnWidth") == Some(true) {
            tf.column_rule = formdesign_model::item::ColumnRule::Flexible;
        }
        let ins: Vec<f64> = p.attr("InsetSpacing").unwrap_or("").split_whitespace().filter_map(|v| v.parse().ok()).collect();
        if ins.len() == 4 {
            tf.insets = Edges { top: ins[0], inside: ins[1], bottom: ins[2], outside: ins[3] };
        } else if ins.len() == 1 {
            tf.insets = Edges::all(ins[0]);
        }
        tf.vjust = match p.attr("VerticalJustification") {
            Some("CenterAlign") => VJust::Center,
            Some("BottomAlign") => VJust::Bottom,
            Some("JustifyAlign") => VJust::Justify,
            _ => VJust::Top,
        };
        tf.first_baseline = match p.attr("FirstBaselineOffset") {
            Some("CapHeight") => FirstBaseline::CapHeight,
            Some("XHeight") => FirstBaseline::XHeight,
            Some("LeadingOffset") => FirstBaseline::Leading,
            Some("FixedHeight") => FirstBaseline::Fixed,
            _ => FirstBaseline::Ascent,
        };
        tf.autosize = match p.attr("AutoSizingType") {
            Some("HeightOnly") => AutoSize::Height,
            Some("WidthOnly") => AutoSize::Width,
            Some("HeightAndWidth" | "HeightAndWidthProportionally") => AutoSize::Both,
            _ => AutoSize::Off,
        };
        if let Some(v) = p.num("MinimumFirstBaselineOffset") {
            tf.first_baseline_min = v;
        }
        tf.ignore_wrap = p.flag("IgnoreWrap") == Some(true);
        tf.span_notes = p.flag("FootnotesSpanAcrossColumns") == Some(true);
    }
    if let ItemKind::Text(tf) = &mut it.kind
        && let Some(tp) = el.child("TextPath")
    {
        tf.on_path = Some(PathText { start: tp.num("StartBracket").unwrap_or(0.0), flip: tp.attr("FlipPathEffect") == Some("Flipped"), align: tp.attr("PathAlignment").unwrap_or("baseline").to_string() });
    }
    let media = el.child("Image").or_else(|| el.child("PDF")).or_else(|| el.child("EPS"));
    let id = doc.insert_item(it, home);
    if let Some(s) = el.attr("Self") {
        c.item_ids.insert(s.to_string(), id);
    }
    if el.name == "TextFrame" {
        c.frames.push((el.attr("ParentStory").unwrap_or("").to_string(), id, el.attr("Self").unwrap_or("").to_string(), el.attr("PreviousTextFrame").unwrap_or("n").to_string(), el.attr("NextTextFrame").unwrap_or("n").to_string()));
    }
    if el.name == "Group" {
        for k in el.els() {
            build_item(c, doc, k, matrix(k.attr("ItemTransform")), Home::Group(id));
        }
    }
    if let Some(m) = media {
        let content = matrix(m.attr("ItemTransform"));
        let gb = m.prop("GraphicBounds");
        let (w, h) = gb.map(|g| (g.num("Right").unwrap_or(100.0) - g.num("Left").unwrap_or(0.0), g.num("Bottom").unwrap_or(100.0) - g.num("Top").unwrap_or(0.0))).unwrap_or((100.0, 100.0));
        let ppi: Vec<f64> = m.attr("EffectivePpi").or(m.attr("ActualPpi")).unwrap_or("").split_whitespace().filter_map(|v| v.parse().ok()).collect();
        let link = m.child("Link").and_then(|l| l.attr("LinkResourceURI")).map(uri_path);
        let name = link.as_deref().and_then(|l| l.rsplit(['/', '\\']).next()).unwrap_or("image").to_string();
        let mut data = m.prop("Contents").map(|c| unb64(&c.text())).unwrap_or_default();
        if data.is_empty()
            && let Some(l) = &link
        {
            data = read_link(l);
        }
        let (px, py) = if ppi.len() == 2 && m.name == "Image" { (ppi[0], ppi[1]) } else { (72.0, 72.0) };
        let mut mt = mime(&name);
        if m.name == "PDF" || data.starts_with(b"%PDF") {
            mt = "application/pdf".into();
        }
        let embedded = !data.is_empty() && m.prop("Contents").is_some();
        let asset = Asset {
            id: AssetId(0),
            name,
            mime: mt,
            link: if embedded { None } else { link },
            data: Arc::new(data),
            pixels: Some(((w * px / 72.0).round().max(1.0) as u32, (h * py / 72.0).round().max(1.0) as u32)),
            ppi: Some((px, py)),
            page: m.child("PDFAttribute").and_then(|a| a.num("PageNumber")).map(|n| (n.max(1.0) - 1.0) as u32).unwrap_or(0),
            embedded,
            modified: 0,
        };
        let aid = doc.add_asset(asset);
        if let Some(ItemKind::Graphic(g)) = doc.item_mut(id).map(|i| &mut i.kind) {
            g.asset = Some(aid);
            g.content = content;
        }
    }
    Some(id)
}

fn pages_of(el: &El) -> (Vec<(f64, f64, Affine, &El)>, Affine) {
    let pages: Vec<(f64, f64, Affine, &El)> = el
        .all("Page")
        .into_iter()
        .map(|p| {
            let gb: Vec<f64> = p.attr("GeometricBounds").unwrap_or("0 0 792 612").split_whitespace().filter_map(|v| v.parse().ok()).collect();
            let (t, l, b, r) = if gb.len() == 4 { (gb[0], gb[1], gb[2], gb[3]) } else { (0.0, 0.0, 792.0, 612.0) };
            let xf = matrix(p.attr("ItemTransform")) * Affine::translate((l, t));
            (r - l, b - t, xf, p)
        })
        .collect();
    let minx = pages.iter().map(|p| p.2.translation().x).fold(f64::INFINITY, f64::min);
    let miny = pages.iter().map(|p| p.2.translation().y).fold(f64::INFINITY, f64::min);
    let off = if minx.is_finite() { Affine::translate((-minx, -miny)) } else { Affine::IDENTITY };
    (pages, off)
}

fn make_page(doc: &mut Doc, w: f64, h: f64, p: &El) -> Page {
    let mut pg = doc.blank_page();
    pg.width = w;
    pg.height = h;
    if let Some(m) = p.child("MarginPreference") {
        pg.columns = m.num("ColumnCount").unwrap_or(1.0).max(1.0) as u32;
        pg.gutter = m.num("ColumnGutter").unwrap_or(12.0);
        pg.margins = Edges { top: m.num("Top").unwrap_or(36.0), bottom: m.num("Bottom").unwrap_or(36.0), inside: m.num("Left").unwrap_or(36.0), outside: m.num("Right").unwrap_or(36.0) };
    }
    pg
}

fn story_content(c: &mut Ctx, doc: &mut Doc, sid: StoryId, root: &El, paras: &mut Vec<Para>) {
    for psr in root.els() {
        match psr.name.as_str() {
            "ParagraphStyleRange" => paragraph_range(c, doc, sid, psr, paras),
            "XMLElement" => story_content(c, doc, sid, psr, paras),
            _ => {}
        }
    }
}

fn cur<'a>(paras: &'a mut Vec<Para>, style: &str, over: &Attrs) -> &'a mut Para {
    if paras.is_empty() {
        paras.push(Para { style: style.into(), over: over.clone(), segs: Vec::new() });
    }
    paras.last_mut().expect("just pushed")
}

fn paragraph_range(c: &mut Ctx, doc: &mut Doc, sid: StoryId, psr: &El, paras: &mut Vec<Para>) {
    let style = psr.attr("AppliedParagraphStyle").map(|s| c.pstyles.get(s).cloned().unwrap_or_else(|| style_name(s))).unwrap_or_else(|| BASIC_PARA.into());
    let mut pover = Attrs::new();
    c.para_attrs(psr, &mut pover);
    let hung = doc.styles.para_props(&style, &Attrs::new()).optical_margin;
    match pover.get("opticalMargin").and_then(Value::as_bool) {
        Some(false) if c.story_hangs && !hung && !psr.kids.iter().any(|k| matches!(k, Node::Pi(pi) if pi.starts_with("formdesign-own-margin"))) => {
            pover.remove("opticalMargin");
        }
        None if c.story_hangs && !hung => {
            pover.insert("opticalMargin".into(), json!(true));
        }
        _ => {}
    }
    {
        let p = cur(paras, &style, &pover);
        if p.segs.is_empty() {
            p.style = style.clone();
            p.over = pover.clone();
        }
    }
    let bare = El::default();
    let run = Run { sid, style: &style, pover: &pover, csr: &bare, cstyle: None, over: Attrs::new() };
    for csr in psr.els() {
        if csr.name == "XMLElement" {
            paragraph_range(c, doc, sid, csr, paras);
            continue;
        }
        run_node(c, doc, &run, csr, paras);
    }
}

struct Run<'a> {
    sid: StoryId,
    style: &'a str,
    pover: &'a Attrs,
    csr: &'a El,
    cstyle: Option<String>,
    over: Attrs,
}

fn story_pos(paras: &[Para]) -> usize {
    paras.iter().map(|p| p.len() + 1).sum::<usize>().saturating_sub(1)
}

fn run_kids(c: &mut Ctx, doc: &mut Doc, r: &Run, holder: &El, paras: &mut Vec<Para>) {
    for k in &holder.kids {
        match k {
            Node::El(e) => run_node(c, doc, r, e, paras),
            Node::Pi(pi) if pi.starts_with("formdesign-continue") && paras.len() > 1 && paras.last().is_some_and(|p| p.segs.is_empty()) => {
                paras.pop();
            }
            _ => {}
        }
    }
}

fn run_node(c: &mut Ctx, doc: &mut Doc, r: &Run, e: &El, paras: &mut Vec<Para>) {
    let (sid, csr) = (r.sid, r.csr);
    let push_inline = |paras: &mut Vec<Para>, inline: Inline| {
        cur(paras, r.style, r.pover).segs.push(Seg::Inline { inline, style: r.cstyle.clone(), over: r.over.clone() });
    };
    match e.name.as_str() {
        "CharacterStyleRange" => {
            let cstyle = e.attr("AppliedCharacterStyle").map(|s| c.cstyles.get(s).cloned().unwrap_or_else(|| style_name(s))).filter(|s| s != "None");
            let mut over = Attrs::new();
            c.char_attrs(e, &mut over);
            run_kids(c, doc, &Run { csr: e, cstyle, over, ..*r }, e, paras);
        }
        "HyperlinkTextSource" => {
            let start = story_pos(paras);
            run_kids(c, doc, r, e, paras);
            if c.nested == 0 {
                c.sources.insert(e.attr("Self").unwrap_or("").to_string(), (sid, start, story_pos(paras)));
            }
        }
        "CrossReferenceSource" | "XMLElement" => run_kids(c, doc, r, e, paras),
        "HyperlinkTextDestination" => {
            let selfr = e.attr("Self").unwrap_or("");
            let name = e.attr("Name").map(str::to_string).unwrap_or_else(|| unesc(selfr.trim_start_matches("HyperlinkTextDestination/")));
            c.dests.insert(selfr.to_string(), name.clone());
            push_inline(paras, Inline::Anchor { name });
        }
        "PageReference" => {
            if let Some((topic, sub, see)) = e.attr("ReferencedTopic").and_then(|t| c.topics.get(t)).cloned() {
                let see = labelled(e, "formdesign.see").unwrap_or(see);
                push_inline(paras, Inline::Index { topic, sub, see });
            }
        }
        "Content" => {
            for n in &e.kids {
                match n {
                    Node::Text(t) => cur(paras, r.style, r.pover).segs.push(Seg::Text { text: t.replace('\r', "").replace('\n', "\u{2028}"), style: r.cstyle.clone(), over: r.over.clone() }),
                    Node::Pi(pi) => {
                        let code: String = pi.chars().filter(|ch| ch.is_ascii_digit()).collect();
                        let inline = match code.as_str() {
                            "18" => Some(Inline::Marker {
                                marker: match csr.attr("PageNumberType") {
                                    Some("NextPageNumber") => Marker::NextPageNumber,
                                    Some("PreviousPageNumber") => Marker::PrevPageNumber,
                                    _ => Marker::PageNumber,
                                },
                            }),
                            "19" => Some(Inline::Marker { marker: Marker::SectionName }),
                            "7" => Some(Inline::IndentHere),
                            "8" => Some(Inline::RightTab),
                            _ => None,
                        };
                        if let Some(i) = inline {
                            push_inline(paras, i);
                        }
                    }
                    Node::El(_) => {}
                }
            }
        }
        "Br" => {
            let brk = match csr.attr("ParagraphBreakType") {
                Some("NextColumn") => Some(BreakKind::Column),
                Some("NextFrame") => Some(BreakKind::Frame),
                Some("NextPage") => Some(BreakKind::Page),
                Some("NextOddPage") => Some(BreakKind::OddPage),
                Some("NextEvenPage") => Some(BreakKind::EvenPage),
                _ => None,
            };
            if let Some(brk) = brk {
                push_inline(paras, Inline::Break { brk });
            }
            let p = cur(paras, r.style, r.pover);
            if p.segs.is_empty() {
                p.segs.push(Seg::text(""));
            }
            paras.push(Para { style: r.style.to_string(), over: r.pover.clone(), segs: Vec::new() });
        }
        "TextVariableInstance" => {
            let name = e.attr("AssociatedTextVariable").map(|v| unesc(v.trim_start_matches("dTextVariable"))).or_else(|| e.attr("Name").map(str::to_string)).unwrap_or_default();
            push_inline(paras, Inline::Variable { name });
        }
        "Note" => {
            let text = e.text();
            let id = doc.alloc();
            push_inline(paras, Inline::Note { id, author: e.attr("UserName").unwrap_or("").to_string(), text });
        }
        "Footnote" => {
            let mut fp = Vec::new();
            c.nested += 1;
            story_content(c, doc, sid, e, &mut fp);
            c.nested -= 1;
            if fp.is_empty() {
                fp.push(Para::empty(BASIC_PARA));
            }
            for p in fp.iter_mut() {
                if p.segs.is_empty() {
                    p.segs.push(Seg::text(""));
                }
            }
            push_inline(paras, Inline::Footnote { paras: fp });
        }
        "Table" => {
            c.nested += 1;
            let t = table_of(c, doc, sid, e);
            c.nested -= 1;
            push_inline(paras, Inline::Table { table: Box::new(t) });
        }
        n if ITEM_TAGS.contains(&n) => {
            if let Some(id) = build_item(c, doc, e, matrix(e.attr("ItemTransform")), Home::Anchored(sid)) {
                c.pending_anchors.push((id, sid));
                push_inline(paras, Inline::Anchored { item: id, attrs: Attrs::new() });
            }
        }
        _ => {}
    }
}

fn table_of(c: &mut Ctx, doc: &mut Doc, sid: StoryId, e: &El) -> Table {
    let mut rows = e.all("Row");
    let mut cols = e.all("Column");
    cols.truncate(1000);
    rows.truncate((100_000 / cols.len().max(1)).max(1));
    let mut t = Table::new(rows.len().max(1), cols.len().max(1), 100.0 * cols.len().max(1) as f64);
    t.cells.clear();
    t.heights = rows.iter().map(|r| r.num("SingleRowHeight").unwrap_or(18.0)).collect();
    t.exact = rows.iter().map(|r| r.flag("AutoGrow") == Some(false)).collect();
    t.widths = cols.iter().map(|r| r.num("SingleColumnWidth").unwrap_or(100.0)).collect();
    if t.heights.is_empty() {
        t.heights = vec![18.0];
        t.exact = vec![false];
    }
    if t.widths.is_empty() {
        t.widths = vec![100.0];
    }
    t.header_rows = e.num("HeaderRowCount").unwrap_or(0.0) as usize;
    t.footer_rows = e.num("FooterRowCount").unwrap_or(0.0) as usize;
    t.style = e.attr("AppliedTableStyle").map(style_name).filter(|s| s != "No Table Style");
    for cell in e.all("Cell") {
        let (col, row) = cell.attr("Name").and_then(|n| n.split_once(':')).map(|(a, b)| (a.parse().unwrap_or(0), b.parse().unwrap_or(0))).unwrap_or((0, 0));
        if row >= t.rows() || col >= t.cols() {
            continue;
        }
        let mut paras = Vec::new();
        story_content(c, doc, sid, cell, &mut paras);
        for p in paras.iter_mut() {
            if p.segs.is_empty() {
                p.segs.push(Seg::text(""));
            }
        }
        if paras.is_empty() {
            paras.push(Para::empty(BASIC_PARA));
        }
        let mut attrs = Attrs::new();
        if let Some(f) = c.paint_value(cell.attr("FillColor")) {
            attrs.insert("fill".into(), f);
        }
        let strokes = edge_strokes(c, cell);
        if !strokes.is_empty() {
            attrs.insert("strokes".into(), serde_json::Value::Object(strokes));
        }
        t.cells.push(TableCell { row, col, rows: cell.num("RowSpan").unwrap_or(1.0).max(1.0) as usize, cols: cell.num("ColumnSpan").unwrap_or(1.0).max(1.0) as usize, paras, attrs, style: cell.attr("AppliedCellStyle").map(style_name).filter(|s| s != "None") });
    }
    let (nr, nc) = (t.rows(), t.cols());
    let mut covered = vec![false; nr * nc];
    for cl in &t.cells {
        for r in cl.row..cl.row.saturating_add(cl.rows).min(nr) {
            for col in cl.col..cl.col.saturating_add(cl.cols).min(nc) {
                covered[r * nc + col] = true;
            }
        }
    }
    for r in 0..nr {
        for col in 0..nc {
            if !covered[r * nc + col] {
                t.cells.push(TableCell { row: r, col, rows: 1, cols: 1, paras: vec![Para::empty(BASIC_PARA)], attrs: Attrs::new(), style: None });
            }
        }
    }
    t
}

fn styled_paint(c: &Ctx, el: &El, paint: &str, tint: &str) -> Option<Value> {
    let mut p = c.paint(el.attr(paint))?;
    if let (Some(t), Paint::Swatch { tint, .. }) = (el.num(tint).filter(|t| *t >= 0.0), &mut p) {
        *tint = t / 100.0;
    }
    serde_json::to_value(p).ok()
}

/// What IDML itself says about an object style, over the copy of the style's attributes FormDesign keeps in
/// its label (effects, dashes and arrowheads have no attribute of their own here).
fn object_attrs(c: &Ctx, s: &El) -> Attrs {
    let mut a: Attrs = labelled(s, "formdesign.attrs").and_then(|v| serde_json::from_str(&v).ok()).unwrap_or_default();
    let gradient = |v: Option<&Value>| v.and_then(|v| v.get("kind")).and_then(Value::as_str) == Some("gradient");
    if let Some(v) = styled_paint(c, s, "FillColor", "FillTint")
        && !gradient(a.get("fill"))
    {
        a.insert("fill".into(), v);
    }
    if ["StrokeColor", "StrokeWeight", "StrokeAlignment"].iter().any(|k| s.attr(k).is_some()) {
        let mut o = a.get("stroke").and_then(Value::as_object).cloned().or_else(|| serde_json::to_value(Stroke::default()).ok().and_then(|v| v.as_object().cloned())).unwrap_or_default();
        if let Some(v) = styled_paint(c, s, "StrokeColor", "StrokeTint")
            && !gradient(o.get("paint"))
        {
            o.insert("paint".into(), v);
        }
        if let Some(w) = s.num("StrokeWeight") {
            o.insert("weight".into(), json!(w));
        }
        if let Some(v) = s.attr("StrokeAlignment") {
            o.insert("align".into(), json!(match v {
                "InsideAlignment" => "inside",
                "OutsideAlignment" => "outside",
                _ => "center",
            }));
        }
        a.insert("stroke".into(), Value::Object(o));
    }
    if let Some(r) = s.num("TopLeftCornerRadius").filter(|r| *r > 0.0) {
        let mut o = a.get("corner").and_then(Value::as_object).cloned().unwrap_or_default();
        o.insert("radius".into(), json!(r));
        o.insert("kind".into(), json!(corner_kind(s.attr("TopLeftCornerOption"))));
        a.insert("corner".into(), Value::Object(o));
    }
    if let Some(p) = s.attr("AppliedParagraphStyle")
        && s.flag("EnableParagraphStyle") != Some(false)
        && !p.contains("[No ")
    {
        a.insert("paragraphStyle".into(), json!(c.pstyles.get(p).cloned().unwrap_or_else(|| style_name(p))));
    }
    if let Some(p) = s.child("TextFramePreference") {
        let mut o = a.get("textFrame").and_then(Value::as_object).cloned().unwrap_or_default();
        if let Some(v) = p.num("TextColumnCount") {
            o.insert("columns".into(), json!(v.max(1.0) as u64));
        }
        if let Some(v) = p.num("TextColumnGutter") {
            o.insert("gutter".into(), json!(v));
        }
        let i: Vec<f64> = p.attr("InsetSpacing").unwrap_or("").split_whitespace().filter_map(|v| v.parse().ok()).collect();
        if i.len() == 4 {
            o.insert("insets".into(), json!({"top": i[0], "inside": i[1], "bottom": i[2], "outside": i[3]}));
        }
        if let Some(v) = p.attr("VerticalJustification") {
            o.insert("vjust".into(), json!(match v {
                "CenterAlign" => "center",
                "BottomAlign" => "bottom",
                "JustifyAlign" => "justify",
                _ => "top",
            }));
        }
        if let Some(v) = p.attr("AutoSizingType") {
            o.insert("autosize".into(), json!(match v {
                "HeightOnly" => "height",
                "WidthOnly" => "width",
                "HeightAndWidth" | "HeightAndWidthProportionally" => "both",
                _ => "off",
            }));
        }
        for (key, idml) in [("ignoreWrap", "IgnoreWrap"), ("spanFootnotes", "FootnotesSpanAcrossColumns")] {
            if let Some(v) = p.flag(idml) {
                o.insert(key.into(), json!(v));
            }
        }
        if !o.is_empty() {
            a.insert("textFrame".into(), Value::Object(o));
        }
    }
    if let Some(w) = s.child("TextWrapPreference").and_then(wrap_of).and_then(|w| serde_json::to_value(w).ok()) {
        a.insert("wrap".into(), w);
    }
    if let Some(v) = s.child("TransparencySetting").and_then(|t| t.child("BlendingSetting")).and_then(|b| b.num("Opacity")) {
        a.insert("opacity".into(), json!((v / 100.0).clamp(0.0, 1.0)));
    }
    a
}

fn edge_strokes(c: &Ctx, el: &El) -> serde_json::Map<String, Value> {
    let mut strokes = serde_json::Map::new();
    for (key, edge) in [("top", "Top"), ("bottom", "Bottom"), ("left", "Left"), ("right", "Right")] {
        let mut one = serde_json::Map::new();
        if let Some(v) = c.paint_value(el.attr(&format!("{edge}EdgeStrokeColor"))) {
            one.insert("color".into(), v);
        }
        if let Some(w) = el.num(&format!("{edge}EdgeStrokeWeight")) {
            one.insert("weight".into(), json!(w));
        }
        if let Some(t) = el.num(&format!("{edge}EdgeStrokeTint")).filter(|t| *t >= 0.0) {
            one.insert("tint".into(), json!(t / 100.0));
        }
        if let Some(k) = el.attr(&format!("{edge}EdgeStrokeType")) {
            one.insert("type".into(), json!(stroke_kind(k)));
        }
        if !one.is_empty() {
            strokes.insert(key.into(), Value::Object(one));
        }
    }
    strokes
}

fn stroke_kind(k: &str) -> &'static str {
    let k = k.rsplit('/').next().unwrap_or("Solid").to_ascii_lowercase();
    if k.contains("dash") { "dashed" } else if k.contains("dot") { "dotted" } else if k == "none" { "none" } else { "solid" }
}

fn cell_attrs(c: &Ctx, s: &El) -> Attrs {
    let mut a = Attrs::new();
    if let Some(v) = c.paint_value(s.attr("FillColor")) {
        a.insert("fill".into(), v);
    }
    if let Some(t) = s.num("FillTint").filter(|t| *t >= 0.0) {
        a.insert("fillTint".into(), json!(t / 100.0));
    }
    let strokes = edge_strokes(c, s);
    if !strokes.is_empty() {
        a.insert("strokes".into(), Value::Object(strokes));
    }
    if let Some(v) = s.attr("VerticalJustification") {
        a.insert("vj".into(), json!(match v {
            "CenterAlign" => "center",
            "BottomAlign" => "bottom",
            "JustifyAlign" => "justify",
            _ => "top",
        }));
    }
    if let Some(r) = s.num("RotationAngle") {
        a.insert("rotate".into(), json!(r));
    }
    let (down, up) = (s.flag("TopLeftDiagonalLine") == Some(true), s.flag("TopRightDiagonalLine") == Some(true));
    if down || up {
        let mut line = serde_json::Map::new();
        if let Some(v) = c.paint_value(s.attr("DiagonalLineStrokeColor")) {
            line.insert("color".into(), v);
        }
        if let Some(w) = s.num("DiagonalLineStrokeWeight") {
            line.insert("weight".into(), json!(w));
        }
        let mut d = serde_json::Map::new();
        for (on, key) in [(down, "down"), (up, "up")] {
            if on {
                d.insert(key.into(), Value::Object(line.clone()));
            }
        }
        if s.flag("DiagonalLineInFront") == Some(false) {
            d.insert("front".into(), json!(false));
        }
        a.insert("diagonal".into(), Value::Object(d));
    }
    if let Some(p) = s.prop("AppliedParagraphStyle").map(|p| p.text()) {
        a.insert("paraStyle".into(), json!(c.pstyles.get(&p).cloned().unwrap_or_else(|| style_name(&p))));
    }
    a
}

fn table_attrs(c: &Ctx, s: &El) -> Attrs {
    let mut a = Attrs::new();
    for (key, region) in [
        ("headerCellStyle", "HeaderRegionCellStyle"),
        ("footerCellStyle", "FooterRegionCellStyle"),
        ("leftColumnCellStyle", "LeftColumnRegionCellStyle"),
        ("rightColumnCellStyle", "RightColumnRegionCellStyle"),
        ("bodyCellStyle", "BodyRegionCellStyle"),
    ] {
        if let Some(n) = s.attr(region).map(style_name).filter(|n| n != "None") {
            a.insert(key.into(), json!(n));
        }
    }
    for (key, axis, what) in [("altRows", "Row", "Fill"), ("altCols", "Column", "Fill"), ("altRowStrokes", "Row", "Stroke"), ("altColStrokes", "Column", "Stroke")] {
        let mut o = serde_json::Map::new();
        for (side, tag) in [("first", "Start"), ("next", "End")] {
            let at = |k: &str| format!("{tag}{axis}{k}");
            if let Some(n) = s.num(&at(&format!("{what}Count"))) {
                o.insert(side.into(), json!(n as u64));
            }
            if let Some(v) = c.paint_value(s.attr(&at(&format!("{what}Color")))) {
                o.insert(format!("{side}Color"), v);
            }
            if let Some(t) = s.num(&at(&format!("{what}Tint"))).filter(|t| *t >= 0.0) {
                o.insert(format!("{side}Tint"), json!(t / 100.0));
            }
            if what == "Stroke" {
                if let Some(w) = s.num(&at("StrokeWeight")) {
                    o.insert(format!("{side}Weight"), json!(w));
                }
                if let Some(k) = s.attr(&at("StrokeType")) {
                    o.insert(format!("{side}Type"), json!(stroke_kind(k)));
                }
            }
        }
        for (name, idml) in [("skipFirst", "SkipFirst"), ("skipLast", "SkipLast")] {
            if let Some(n) = s.num(&format!("{idml}Alternating{what}{axis}s")).filter(|n| !o.is_empty() || *n > 0.0) {
                o.insert(name.into(), json!(n as u64));
            }
        }
        if !o.is_empty() {
            a.insert(key.into(), Value::Object(o));
        }
    }
    a
}

fn styles(c: &mut Ctx, doc: &mut Doc, root: &El) {
    let mut ps = Vec::new();
    root.find_all("ParagraphStyle", &mut ps);
    let mut cs = Vec::new();
    root.find_all("CharacterStyle", &mut cs);
    let mut os = Vec::new();
    root.find_all("ObjectStyle", &mut os);
    let mut cells = Vec::new();
    root.find_all("CellStyle", &mut cells);
    let mut tables = Vec::new();
    root.find_all("TableStyle", &mut tables);
    for (kind, list) in [(StyleKind::Paragraph, &ps), (StyleKind::Character, &cs), (StyleKind::Object, &os), (StyleKind::Cell, &cells), (StyleKind::Table, &tables)] {
        for s in list.iter() {
            let selfr = s.attr("Self").unwrap_or("");
            let name = style_name(s.attr("Name").map(|n| format!("x/{n}")).as_deref().unwrap_or(selfr));
            match kind {
                StyleKind::Paragraph => c.pstyles.insert(selfr.to_string(), name.clone()),
                StyleKind::Character => c.cstyles.insert(selfr.to_string(), name.clone()),
                StyleKind::Object => c.ostyles.insert(selfr.to_string(), name.clone()),
                _ => None,
            };
            if name == "No Paragraph Style" || name == "None" || name == "No Table Style" {
                continue;
            }
            let mut attrs = Attrs::new();
            match kind {
                StyleKind::Paragraph => c.para_attrs(s, &mut attrs),
                StyleKind::Character => c.char_attrs(s, &mut attrs),
                StyleKind::Object => attrs = object_attrs(c, s),
                StyleKind::Cell => attrs = cell_attrs(c, s),
                StyleKind::Table => attrs = table_attrs(c, s),
            }
            let based = s.prop("BasedOn").map(|b| b.text()).filter(|b| !b.contains("[No ")).map(|b| style_name(&b));
            let next = s.attr("NextStyle").map(style_name).filter(|n| *n != name);
            let list = doc.styles.list_mut(kind);
            let st = match list.iter_mut().find(|x| x.name == name) {
                Some(x) => x,
                None => {
                    list.push(NamedStyle::new(&name));
                    list.last_mut().expect("pushed")
                }
            };
            st.attrs.extend(attrs);
            st.based_on = based;
            st.next = next;
        }
    }
}

fn graphic(c: &mut Ctx, doc: &mut Doc, root: &El) {
    for col in root.all("Color") {
        let selfr = col.attr("Self").unwrap_or("").to_string();
        let name = col.attr("Name").unwrap_or("");
        let Some(color) = color_of(col.attr("Space").unwrap_or("CMYK"), col.attr("ColorValue").unwrap_or("")) else { continue };
        if name.is_empty() || name.starts_with("$ID/") || col.flag("Visible") == Some(false) {
            c.paints.insert(selfr, Paint::Color { color });
            continue;
        }
        let spot = col.attr("Model") == Some("Spot");
        match doc.swatches.iter_mut().find(|s| s.name == name) {
            Some(s) => {
                if !s.locked {
                    s.value = SwatchValue::Color { color };
                    s.spot = spot;
                }
            }
            None => {
                let mut s = Swatch::color(name, color, spot);
                s.locked = col.flag("ColorEditable") == Some(false);
                doc.swatches.push(s);
            }
        }
        c.paints.insert(selfr, Paint::Swatch { name: name.to_string(), tint: 1.0 });
    }
    for t in root.all("Tint") {
        let name = t.attr("Name").unwrap_or("").to_string();
        let base = t.attr("BaseColor").map(|b| match c.paints.get(b) {
            Some(Paint::Swatch { name, .. }) => name.clone(),
            _ => unesc(b.split_once('/').map(|(_, n)| n).unwrap_or(b)),
        });
        let (Some(base), Some(v)) = (base, t.num("TintValue")) else { continue };
        if name.is_empty() || name.starts_with("$ID/") {
            c.paints.insert(t.attr("Self").unwrap_or("").to_string(), Paint::Swatch { name: base, tint: v / 100.0 });
            continue;
        }
        if !doc.swatches.iter().any(|s| s.name == name) {
            doc.swatches.push(Swatch { name: name.clone(), value: SwatchValue::Tint { base, tint: v / 100.0 }, spot: false, group: None, locked: false });
        }
        c.paints.insert(t.attr("Self").unwrap_or("").to_string(), Paint::Swatch { name, tint: 1.0 });
    }
    for g in root.all("Gradient") {
        let name = g.attr("Name").unwrap_or("").to_string();
        let stops: Vec<Stop> = g
            .all("GradientStop")
            .iter()
            .filter_map(|s| {
                let sc = s.attr("StopColor")?;
                let color = match sc.split_once(':') {
                    Some((sp, v)) if ["CMYK", "RGB", "LAB"].contains(&sp) => color_of(sp, v),
                    _ => match c.paints.get(sc) {
                        Some(Paint::Color { color }) => Some(*color),
                        Some(Paint::Swatch { name, .. }) => doc.swatch_color(name, 1.0, 0),
                        _ => None,
                    },
                }?;
                Some(Stop { at: s.num("Location").unwrap_or(0.0) / 100.0, color, opacity: 1.0 })
            })
            .collect();
        if stops.len() < 2 || name.is_empty() {
            continue;
        }
        if !doc.swatches.iter().any(|s| s.name == name) {
            doc.swatches.push(Swatch { name: name.clone(), value: SwatchValue::Gradient { gradient: Gradient { radial: g.attr("Type") == Some("Radial"), stops, angle: 0.0 } }, spot: false, group: None, locked: false });
        }
        c.paints.insert(g.attr("Self").unwrap_or("").to_string(), Paint::Swatch { name, tint: 1.0 });
    }
}

fn links(c: &Ctx, doc: &mut Doc, dm: &El, page_selfs: &[String]) {
    let by_self = |tag: &str| -> HashMap<&str, &El> { dm.all(tag).into_iter().filter_map(|e| Some((e.attr("Self")?, e))).collect() };
    let (urls, pages, objects) = (by_self("HyperlinkURLDestination"), by_self("HyperlinkPageDestination"), by_self("HyperlinkPageItemSource"));
    let page_at = |r: &str| page_selfs.iter().position(|p| p == r);
    let page_of = |r: &str| pages.get(r).and_then(|p| p.attr("DestinationPage")).and_then(page_at);
    let mut joined: HashMap<&str, usize> = HashMap::new();
    for h in dm.all("Hyperlink") {
        let Some(target) = h.prop("Destination").map(|d| d.text()) else { continue };
        let dest = if let Some(u) = urls.get(target.as_str()).and_then(|u| u.attr("DestinationURL")) {
            match u.strip_prefix("mailto:") {
                Some(e) => LinkDest::Email(e.to_string()),
                None => LinkDest::Url(u.to_string()),
            }
        } else if let Some(p) = page_of(&target) {
            LinkDest::Page(p)
        } else if let Some(a) = c.dests.get(&target) {
            LinkDest::Anchor(a.clone())
        } else if let Some(a) = target.strip_prefix("HyperlinkTextDestination/") {
            LinkDest::Anchor(unesc(a))
        } else {
            continue;
        };
        let from = h.attr("Source").unwrap_or("");
        let source = if let Some(&(story, start, end)) = c.sources.get(from) {
            LinkSource::Text { story, start, end }
        } else if let Some(item) = objects.get(from).and_then(|o| o.attr("SourcePageItem")).and_then(|i| c.item_ids.get(i)) {
            LinkSource::Item { item: *item }
        } else {
            continue;
        };
        let pieces = from.starts_with("fdhs").then(|| from.rsplit_once('_')).flatten().map(|p| p.0);
        if let Some(&i) = pieces.and_then(|p| joined.get(p))
            && let (LinkSource::Text { story, start, end }, Some(before)) = (&source, doc.hyperlinks.get_mut(i))
            && let LinkSource::Text { story: s, start: a, end: b } = &mut before.source
            && s == story
        {
            *a = (*a).min(*start);
            *b = (*b).max(*end);
            continue;
        }
        if let Some(p) = pieces {
            joined.insert(p, doc.hyperlinks.len());
        }
        let name = labelled(h, "formdesign.name").unwrap_or_else(|| h.attr("Name").unwrap_or("").to_string());
        doc.hyperlinks.push(Hyperlink { id: doc.hyperlinks.len() as u64 + 1, name, source, dest });
    }
    fn marks(b: &El, depth: u64, page: &dyn Fn(&str) -> Option<usize>, out: &mut Vec<Value>) {
        for m in b.all("Bookmark") {
            if let Some(p) = m.attr("Destination").and_then(page) {
                let level = labelled(m, "formdesign.level").and_then(|v| v.parse().ok()).unwrap_or(depth.min(2));
                let y: f64 = labelled(m, "formdesign.y").and_then(|v| v.parse().ok()).unwrap_or(0.0);
                out.push(json!({"name": m.attr("Name").unwrap_or(""), "page": p, "level": level, "y": y}));
            }
            if depth < 64 {
                marks(m, depth + 1, page, out);
            }
        }
    }
    let mut list = Vec::new();
    marks(dm, 1, &|r| page_at(r).or_else(|| page_of(r)), &mut list);
    if !list.is_empty() {
        doc.prefs.insert("bookmarks".into(), Value::Array(list));
    }
}

pub fn read(bytes: &[u8]) -> Result<Doc, String> {
    let mut z = zip::ZipArchive::new(Cursor::new(bytes)).map_err(|e| format!("not an IDML package: {e}"))?;
    let mut files = HashMap::new();
    let cap: u64 = 64 << 20;
    let mut total: u64 = 0;
    for i in 0..z.len() {
        let mut f = z.by_index(i).map_err(|e| e.to_string())?;
        if !f.name().ends_with(".xml") {
            continue;
        }
        if f.size() > cap {
            return Err(format!("IDML part {} is too large", f.name()));
        }
        let mut s = String::new();
        if (&mut f).take(cap + 1).read_to_string(&mut s).is_ok() {
            total += s.len() as u64;
            if s.len() as u64 > cap || total > 8 * cap {
                return Err(format!("IDML part {} is too large", f.name()));
            }
            files.insert(f.name().to_string(), s);
        }
    }
    let mut c = Ctx { files, paints: HashMap::new(), pstyles: HashMap::new(), cstyles: HashMap::new(), ostyles: HashMap::new(), layers: HashMap::new(), masters: HashMap::new(), stories: HashMap::new(), frames: Vec::new(), pending_anchors: Vec::new(), item_ids: HashMap::new(), topics: HashMap::new(), sources: HashMap::new(), dests: HashMap::new(), nested: 0, story_hangs: false };
    let dm = c.file("designmap.xml").ok_or("not an IDML package: no designmap.xml")?;
    let dm = dm.child("Document").cloned().ok_or("designmap.xml has no Document")?;
    let prefs = c.file("Resources/Preferences.xml");
    let dp = prefs.as_ref().and_then(|p| p.find("DocumentPreference").cloned());
    let mut s = DocSettings::default();
    if let Some(d) = &dp {
        s.page_width = d.num("PageWidth").unwrap_or(612.0);
        s.page_height = d.num("PageHeight").unwrap_or(792.0);
        s.facing = d.flag("FacingPages").unwrap_or(true);
        s.bleed = Edges { top: d.num("DocumentBleedTopOffset").unwrap_or(0.0), bottom: d.num("DocumentBleedBottomOffset").unwrap_or(0.0), inside: d.num("DocumentBleedInsideOrLeftOffset").unwrap_or(0.0), outside: d.num("DocumentBleedOutsideOrRightOffset").unwrap_or(0.0) };
        s.slug = Edges { top: d.num("SlugTopOffset").unwrap_or(0.0), bottom: d.num("SlugBottomOffset").unwrap_or(0.0), inside: d.num("SlugInsideOrLeftOffset").unwrap_or(0.0), outside: d.num("SlugRightOrOutsideOffset").unwrap_or(0.0) };
        s.intent = if d.attr("Intent") == Some("WebIntent") { Intent::Web } else { Intent::Print };
    }
    if let Some(m) = prefs.as_ref().and_then(|p| p.find("MarginPreference")) {
        s.margins = Edges { top: m.num("Top").unwrap_or(36.0), bottom: m.num("Bottom").unwrap_or(36.0), inside: m.num("Left").unwrap_or(36.0), outside: m.num("Right").unwrap_or(36.0) };
        s.columns = m.num("ColumnCount").unwrap_or(1.0).max(1.0) as u32;
        s.gutter = m.num("ColumnGutter").unwrap_or(12.0);
    }
    if let Some(g) = prefs.as_ref().and_then(|p| p.find("GridPreference")) {
        s.baseline.start = g.num("BaselineStart").unwrap_or(36.0);
        s.baseline.increment = g.num("BaselineDivision").unwrap_or(12.0);
        s.baseline.from_margin = g.attr("BaselineGridRelativeOption") == Some("TopOfMarginOfBaselineGridRelativeOption");
    }
    let mut doc = Doc::new(dm.attr("Name").unwrap_or("Untitled").trim_end_matches(".indd"), s, 1);
    doc.layers.clear();
    doc.parents.clear();
    doc.spreads.clear();
    doc.sections.clear();
    for l in dm.all("Layer") {
        let id = LayerId(doc.alloc());
        let mut layer = Layer::new(id, l.attr("Name").unwrap_or("Layer"), formdesign_model::page::LAYER_COLORS[doc.layers.len() % formdesign_model::page::LAYER_COLORS.len()]);
        layer.visible = l.flag("Visible").unwrap_or(true);
        layer.locked = l.flag("Locked").unwrap_or(false);
        layer.printable = l.flag("Printable").unwrap_or(true);
        c.layers.insert(l.attr("Self").unwrap_or("").to_string(), id);
        doc.layers.push(layer);
    }
    if doc.layers.is_empty() {
        let id = LayerId(doc.alloc());
        doc.layers.push(Layer::new(id, "Layer 1", formdesign_model::page::LAYER_COLORS[0]));
    }
    if let Some(g) = c.file("Resources/Graphic.xml") {
        let g = g.els().next().cloned().unwrap_or_default();
        graphic(&mut c, &mut doc, &g);
    }
    if let Some(st) = c.file("Resources/Styles.xml") {
        styles(&mut c, &mut doc, &st);
    }
    let src = |tag: &str| -> Vec<String> { dm.all(tag).iter().filter_map(|e| e.attr("src").map(str::to_string)).collect() };
    let master_files = src("idPkg:MasterSpread");
    let mut master_els = Vec::new();
    for f in &master_files {
        if let Some(x) = c.file(f)
            && let Some(ms) = x.find("MasterSpread").cloned()
        {
            let pid = ParentId(doc.alloc());
            c.masters.insert(ms.attr("Self").unwrap_or("").to_string(), pid);
            master_els.push((pid, ms));
        }
    }
    for (pid, ms) in &master_els {
        let (pages, off) = pages_of(ms);
        let pgs: Vec<Page> = pages.iter().map(|(w, h, _, p)| make_page(&mut doc, *w, *h, p)).collect();
        let based = ms.attr("BasedOn").and_then(|b| c.masters.get(b)).copied();
        doc.parents.push(Parent { id: *pid, prefix: ms.attr("NamePrefix").unwrap_or("A").to_string(), name: ms.attr("BaseName").unwrap_or("Parent").to_string(), based_on: based, pages: pgs, items: Vec::new(), guides: Vec::new() });
        let pi = doc.parents.len() - 1;
        for k in ms.els() {
            build_item(&mut c, &mut doc, k, off * matrix(k.attr("ItemTransform")), Home::Parent(pi));
        }
    }
    let mut page_selfs: Vec<String> = Vec::new();
    for f in src("idPkg:Spread") {
        let Some(x) = c.file(&f) else { continue };
        let Some(sp) = x.find("Spread").cloned() else { continue };
        let (pages, off) = pages_of(&sp);
        let pgs: Vec<Page> = pages
            .iter()
            .map(|(w, h, _, p)| {
                let mut pg = make_page(&mut doc, *w, *h, p);
                pg.parent = p.attr("AppliedMaster").and_then(|m| c.masters.get(m)).copied();
                pg.detached = p.attr("OverrideList").unwrap_or("").split_whitespace().filter_map(|s| c.item_ids.get(s).copied()).collect();
                page_selfs.push(p.attr("Self").unwrap_or("").to_string());
                pg
            })
            .collect();
        let id = formdesign_model::ids::SpreadId(doc.alloc());
        doc.spreads.push(Spread { id, pages: pgs, items: Vec::new(), guides: Vec::new(), transition: None });
        let si = doc.spreads.len() - 1;
        for k in sp.els() {
            build_item(&mut c, &mut doc, k, off * matrix(k.attr("ItemTransform")), Home::Spread(si));
        }
    }
    if doc.spreads.is_empty() {
        let pg = doc.blank_page();
        let id = formdesign_model::ids::SpreadId(doc.alloc());
        doc.spreads.push(Spread { id, pages: vec![pg], items: Vec::new(), guides: Vec::new(), transition: None });
    }
    if let Some(index) = dm.child("Index") {
        let mut found = Vec::new();
        index.find_all("Topic", &mut found);
        let refs: HashMap<String, String> = found.iter().map(|t| (t.attr("Self").unwrap_or("").to_string(), t.attr("Name").unwrap_or("").to_string())).collect();
        topics(&mut c, index, None, &refs);
    }
    for f in src("idPkg:Story") {
        let Some(x) = c.file(&f) else { continue };
        let Some(st) = x.find("Story").cloned() else { continue };
        let selfr = st.attr("Self").unwrap_or("").to_string();
        c.story_hangs = st.child("StoryPreference").is_some_and(|p| p.flag("OpticalMarginAlignment") == Some(true));
        let sid = doc.new_story(BASIC_PARA);
        c.stories.insert(selfr, sid);
        let mut paras = Vec::new();
        story_content(&mut c, &mut doc, sid, &st, &mut paras);
        for p in paras.iter_mut() {
            if p.segs.is_empty() {
                p.segs.push(Seg::text(""));
            }
            p.normalize();
        }
        if paras.len() > 1 && paras.last().is_some_and(|p| p.is_empty()) {
            paras.pop();
        }
        if let Some(s) = doc.story_mut(sid)
            && !paras.is_empty()
        {
            s.paras = paras;
        }
    }
    let frames = std::mem::take(&mut c.frames);
    let mut by_story: HashMap<String, Vec<(ItemId, String, String, String)>> = HashMap::new();
    for (story, id, selfr, prev, next) in frames {
        by_story.entry(story).or_default().push((id, selfr, prev, next));
    }
    for (story, list) in by_story {
        let sid = match c.stories.get(&story) {
            Some(s) => *s,
            None => doc.new_story(BASIC_PARA),
        };
        let mut order = Vec::new();
        let mut curr = list.iter().find(|f| f.2 == "n" || !list.iter().any(|g| g.1 == f.2)).or(list.first());
        let mut guard = 0;
        while let Some(f) = curr {
            if order.contains(&f.0) || guard > list.len() {
                break;
            }
            order.push(f.0);
            guard += 1;
            curr = list.iter().find(|g| g.1 == f.3);
        }
        for f in &list {
            if !order.contains(&f.0) {
                order.push(f.0);
            }
        }
        for id in &order {
            if let Some(ItemKind::Text(tf)) = doc.item_mut(*id).map(|i| &mut i.kind) {
                tf.story = sid;
            }
        }
        if let Some(s) = doc.story_mut(sid) {
            s.frames = order;
        }
    }
    let orphans: Vec<StoryId> = doc.stories.values().filter(|s| s.frames.is_empty()).map(|s| s.id).collect();
    let anchored_in: Vec<StoryId> = c.pending_anchors.iter().map(|a| a.1).collect();
    for s in orphans {
        if !anchored_in.contains(&s) {
            doc.stories.remove(&s);
        }
    }
    let dangling: Vec<ItemId> = doc.items.values().filter(|i| matches!(&i.kind, ItemKind::Text(t) if t.story.0 == 0)).map(|i| i.id).collect();
    for id in dangling {
        let sid = doc.new_story(BASIC_PARA);
        if let Some(ItemKind::Text(tf)) = doc.item_mut(id).map(|i| &mut i.kind) {
            tf.story = sid;
        }
        if let Some(s) = doc.story_mut(sid) {
            s.frames = vec![id];
        }
    }
    for sec in dm.all("Section") {
        let start = sec.attr("PageStart").and_then(|p| page_selfs.iter().position(|x| x == p)).unwrap_or(0);
        let style = match sec.attr("PageNumberStyle") {
            Some("LowerRoman") => "roman",
            Some("UpperRoman") => "ROMAN",
            Some("LowerLetters") => "alpha",
            Some("UpperLetters") => "ALPHA",
            _ => "arabic",
        };
        let cont = sec.flag("ContinueNumbering") == Some(true);
        doc.sections.push(Section {
            start,
            start_at: if cont && start > 0 { None } else { Some(sec.num("PageNumberStart").unwrap_or(1.0).max(1.0) as u32) },
            style: style.into(),
            prefix: sec.attr("SectionPrefix").unwrap_or("").to_string(),
            marker: sec.attr("Marker").unwrap_or("").to_string(),
            include_prefix: sec.flag("IncludeSectionPrefix") == Some(true),
        });
    }
    if !doc.sections.iter().any(|s| s.start == 0) {
        doc.sections.insert(0, Section { start: 0, start_at: Some(1), style: "arabic".into(), prefix: String::new(), marker: String::new(), include_prefix: false });
    }
    doc.sections.sort_by_key(|s| s.start);
    doc.sections.dedup_by_key(|s| s.start);
    links(&c, &mut doc, &dm, &page_selfs);
    doc.bump_ids();
    doc.check().map_err(|e| e.0)?;
    Ok(doc)
}
