use formdesign_model::doc::Home;
use formdesign_model::geom::{Affine, Rect};
use formdesign_model::ids::ItemId;
use formdesign_model::item::ItemKind;
use formdesign_render::SceneOpts;
use serde_json::{Value, json};

use crate::registry::{Needs, Registry, cmd};
use crate::session::{Ctx, Selection};
use crate::target::items;
use crate::{EngineError, Result, args, artwork, ops};

fn size(p: &Value) -> Result<Option<(f64, f64)>> {
    match (args::opt_f64(p, "width"), args::opt_f64(p, "height")) {
        (Some(w), Some(h)) => Ok(Some((w, h))),
        (None, None) => Ok(None),
        _ => Err(EngineError::new("give both `width` and `height` (points), or neither to keep the drawing's own size")),
    }
}

/// The editor's document as text; an agent may send it as JSON.
fn source(p: &Value) -> Option<String> {
    match p.get("doc")? {
        Value::Null => None,
        Value::String(s) => Some(s.clone()),
        v => Some(v.to_string()),
    }
}

fn one(c: &Ctx, p: &Value) -> Result<ItemId> {
    let id = match args::item(p, "id") {
        Some(id) => id,
        None => *items(c, p)?.first().ok_or_else(|| EngineError::new("select an artwork"))?,
    };
    let doc = c.doc()?;
    let mut cur = Some(id);
    while let Some(x) = cur {
        let Some(it) = doc.item(x) else { break };
        if it.artwork().is_some() {
            return Ok(x);
        }
        cur = it.group;
    }
    Err(EngineError::new(format!("object {id} is not artwork: artwork.new with `ids` turns objects into artwork")))
}

fn new(c: &mut Ctx, p: &Value) -> Result<Value> {
    let svg = args::str_(p, "svg", "the drawing as SVG text")?.to_string();
    let renderer = c.session.renderer.clone();
    let drawing = artwork::read_svg(&renderer, svg.as_bytes(), size(p)?)?;
    let (w, h, pictures) = (drawing.width, drawing.height, drawing.pictures);
    let replaced = args::items(p, "ids").unwrap_or_default();
    let layer = c.target_layer()?;
    let doc = c.doc()?;
    let mut rect = p.get("rect").and_then(args::rect);
    let mut home = super::object::spread_home(doc, p.get("spread"))?;
    let mut index = None;
    let mut keep = None;
    if let Some(first) = replaced.first() {
        for id in &replaced {
            let it = doc.item(*id).ok_or_else(|| EngineError::new(format!("no object with id {id}")))?;
            if it.locked {
                return Err(EngineError::new(format!("object {id} is locked")));
            }
        }
        let homes: Vec<Home> = replaced.iter().filter_map(|i| doc.home(*i)).collect();
        home = homes.first().copied().ok_or_else(|| EngineError::new(format!("object {first} is not on a page")))?;
        if homes.iter().any(|x| *x != home) {
            return Err(EngineError::new("the objects are in different groups or spreads: convert them apart"));
        }
        if replaced.len() == 1 && doc.item(*first).is_some_and(|i| !matches!(i.kind, ItemKind::Group { .. } | ItemKind::States { .. })) {
            keep = Some(*first);
        } else if matches!(home, Home::Anchored(_)) {
            return Err(EngineError::new("anchored groups cannot become artwork: ungroup them first"));
        }
        rect = rect.or_else(|| ops::union_bounds(doc, &replaced));
        let list = ops::home_list(&mut doc.clone(), &home).cloned().unwrap_or_default();
        index = list.iter().rposition(|x| replaced.contains(x)).map(|top| list[..top].iter().filter(|x| !replaced.contains(x)).count());
    }
    let given = p.get("at").and_then(|v| serde_json::from_value::<[f64; 6]>(v.clone()).ok()).map(Affine::new).filter(|m| m.is_finite() && m.determinant().abs() > 1e-9);
    let old = replaced.iter().flat_map(|i| artwork::own_assets(doc, *i)).collect::<Vec<_>>();
    let at = match (given, rect, home) {
        (Some(m), _, _) => m,
        (_, Some(r), _) => artwork::contain(w, h, r),
        (_, _, Home::Spread(si)) => {
            let first = doc.first_page_of_spread(si);
            let page = args::opt_u64(p, "page").map(|n| n as usize).filter(|n| doc.page_slot(*n).is_some_and(|(s, _)| s == si)).unwrap_or(first);
            let r = doc.page_rect(page).unwrap_or(Rect::new(0.0, 0.0, w, h));
            let k = (r.width() * 0.8 / w).min(r.height() * 0.8 / h).min(1.0);
            artwork::contain(w, h, Rect::from_center_size(r.center(), (w * k, h * k)))
        }
        _ => Affine::IDENTITY,
    };
    let name = args::opt_str(p, "name").unwrap_or("Artwork").to_string();
    let doc = c.doc_mut()?;
    let id = match keep {
        Some(id) => {
            artwork::take_over(doc, id, at)?;
            id
        }
        None => {
            for id in &replaced {
                doc.remove_item(*id);
            }
            let parent = if let Home::Group(g) = home { doc.world_xf(g) } else { Affine::IDENTITY };
            let id = artwork::new_group(doc, home, layer, parent.inverse() * at, "");
            if let (Some(i), Some(list)) = (index, ops::home_list(doc, &home)) {
                list.retain(|x| *x != id);
                list.insert(i.min(list.len()), id);
            }
            id
        }
    };
    if let Some(it) = doc.item_mut(id).filter(|i| i.name.is_empty()) {
        it.name = name;
    }
    artwork::fill_group(doc, id, drawing, &svg, source(p).as_deref())?;
    artwork::drop_unused(doc, &old);
    let shapes = doc.walk(&[id]).len().saturating_sub(2);
    c.set_selection(Selection::items(vec![id]));
    c.label(if replaced.is_empty() { "New Artwork" } else { "Convert to Artwork" });
    Ok(json!({"id": id, "width": w, "height": h, "shapes": shapes, "pictures": pictures}))
}

fn edit(c: &mut Ctx, p: &Value) -> Result<Value> {
    let id = one(c, p)?;
    let svg = args::str_(p, "svg", "the changed drawing as SVG text; artwork.source gives the present one")?.to_string();
    let renderer = c.session.renderer.clone();
    let doc = c.doc()?;
    if doc.item(id).is_some_and(|i| i.locked) {
        return Err(EngineError::new(format!("object {id} is locked")));
    }
    let old = doc.item(id).map(|i| i.shape.bbox()).unwrap_or_default();
    let drawing = artwork::read_svg(&renderer, svg.as_bytes(), Some(size(p)?.unwrap_or((old.width(), old.height()))))?;
    let (w, h, pictures) = (drawing.width, drawing.height, drawing.pictures);
    let doc = c.doc_mut()?;
    artwork::fill_group(doc, id, drawing, &svg, source(p).as_deref())?;
    let shapes = doc.walk(&[id]).len().saturating_sub(2);
    c.set_selection(Selection::items(vec![id]));
    c.label("Edit Artwork");
    Ok(json!({"id": id, "width": w, "height": h, "shapes": shapes, "pictures": pictures}))
}

fn read(c: &mut Ctx, p: &Value) -> Result<Value> {
    let lay = c.layout()?;
    let renderer = c.session.renderer.clone();
    if let Ok(id) = one(c, p) {
        let doc = c.doc()?;
        let it = doc.item(id).ok_or_else(|| EngineError::new("no such artwork"))?;
        let a = it.artwork().cloned().unwrap_or_default();
        let text = |k: &str| a.get(k).and_then(Value::as_u64).and_then(|n| doc.assets.get(&formdesign_model::ids::AssetId(n))).and_then(|x| String::from_utf8(x.data.to_vec()).ok());
        let frame = it.shape.bbox();
        let svg = match text("svg") {
            Some(s) => Some(artwork::in_points(s, frame.width(), frame.height())),
            None => artwork::svg_of(doc, &renderer, &lay, id),
        };
        return Ok(json!({"kind": "artwork", "id": id, "name": it.name, "doc": text("doc"), "svg": svg, "width": a.get("width"), "height": a.get("height")}));
    }
    let ids = match args::item(p, "id") {
        Some(id) => vec![id],
        None => items(c, p)?,
    };
    let doc = c.doc()?;
    let ids = super::art::paint_order(doc, &ids);
    let b = ops::union_bounds(doc, &ids).ok_or_else(|| EngineError::new("the objects have no bounds"))?;
    let mut drawn = std::borrow::Cow::Borrowed(doc);
    if let [id] = ids[..] {
        if let Some((svg, (w, h), at)) = artwork::whole_svg(doc, id) {
            return Ok(json!({"kind": "objects", "ids": ids, "svg": svg, "at": at.as_coeffs(), "width": w, "height": h}));
        }
        // The frame keeps its own opacity and blending when it becomes artwork.
        if let Some(it) = doc.item(id).filter(|i| !matches!(i.kind, ItemKind::Group { .. } | ItemKind::States { .. }) && (i.opacity < 1.0 || i.blend != "normal")) {
            let mut it = it.clone();
            it.opacity = 1.0;
            it.blend = "normal".into();
            if let Some(x) = drawn.to_mut().item_mut(id) {
                *x = it;
            }
        }
    }
    let shapes = artwork::drawn_out(&drawn, &renderer, &ids)?;
    let doc = shapes.as_ref();
    let opts = SceneOpts { printing: false, bleed: false, overprint: false };
    let far = formdesign_render::scene::items_scene(doc, &lay, &ids, Affine::IDENTITY, (0.0, 0.0), &opts);
    let r = match artwork::extent(&far.ops) {
        Some(e) => e.union(b),
        None => return Ok(json!({"kind": "frame", "ids": ids, "rect": [b.x0, b.y0, b.x1, b.y1], "width": b.width().max(1.0), "height": b.height().max(1.0)})),
    };
    let (w, h) = (r.width().max(1.0), r.height().max(1.0));
    let scene = formdesign_render::scene::items_scene(doc, &lay, &ids, Affine::translate((-r.x0, -r.y0)), (w, h), &opts);
    Ok(json!({"kind": "objects", "ids": ids, "svg": super::prod::svg_text(doc, &renderer, &scene.ops, w, h), "rect": [r.x0, r.y0, r.x0 + w, r.y0 + h], "width": w, "height": h}))
}

pub fn register(r: &mut Registry) {
    cmd("artwork.new", "New Artwork").menu(&["Object", "Artwork", "New Artwork..."])
        .sig("{svg: the drawing as SVG text, doc?: the drawing editor's document (JSON), width?, height?: its frame in points (the SVG's own size by default), rect?: [x0, y0, x1, y1] in spread points to fit it in, at?: [a, b, c, d, e, f] from its points to the spread's in place of rect, spread?, page?: 0-based page to centre it on, name?, ids?: objects it takes the place of}")
        .help("Puts a vector drawing on the page as artwork: a frame of real shapes that stays editable.").reg(r, new);
    cmd("artwork.edit", "Edit Artwork").menu(&["Object", "Artwork", "Edit Artwork..."]).needs(Needs::Items)
        .sig("{svg: the changed drawing as SVG text, doc?: the drawing editor's document (JSON), width?, height?: a new frame size in points, id?: the artwork (the selection by default)}")
        .help("Changes an artwork's drawing in place, as one undo step.").reg(r, edit);
    cmd("artwork.source", "Artwork Source").needs(Needs::Items).query()
        .sig("{id?, ids?}")
        .help("The drawing of an artwork, or of any objects, as SVG.").reg(r, read);
}
