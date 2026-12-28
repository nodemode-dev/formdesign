use std::path::Path;

use formdesign_interchange::idml::unb64;
use formdesign_interchange::text::is_text_name;
use formdesign_model::attrs::Attrs;
use formdesign_model::color::Paint;
use formdesign_model::doc::Doc;
use formdesign_model::geom::{Affine, Rect};
use formdesign_model::ids::{AssetId, ItemId};
use formdesign_model::item::{Asset, Corner, Graphic, ItemKind, Shape, Stroke};
use formdesign_model::style::BASIC_GRAPHIC;
use serde_json::{Value, json};

use crate::cmd::imaging;
use crate::registry::{Needs, Registry, cmd};
use crate::session::{Ctx, Selection};
use crate::target::one_id;
use crate::{EngineError, Result, args, artwork, assets, ops};

const SAME_SHAPE: f64 = 0.01;

fn over_old(old: (f64, f64), new: (f64, f64)) -> Affine {
    let (kx, ky) = (old.0 / new.0.max(1e-6), old.1 / new.1.max(1e-6));
    if (kx / ky.max(1e-9) - 1.0).abs() <= SAME_SHAPE {
        return Affine::scale_non_uniform(kx, ky);
    }
    let k = kx.max(ky);
    Affine::translate(((old.0 - new.0 * k) / 2.0, (old.1 - new.1 * k) / 2.0)) * Affine::scale(k)
}

fn swap_picture(c: &mut Ctx, id: ItemId, old: AssetId, was: (f64, f64), asset: Asset) -> Result<AssetId> {
    let fit = over_old(was, asset.natural_size());
    let doc = c.doc_mut()?;
    let new = doc.add_asset(asset);
    if let Some(ItemKind::Graphic(g)) = doc.item_mut(id).map(|i| &mut i.kind) {
        g.content = g.content * fit;
        g.asset = Some(new);
    }
    imaging::content_replaced(c, id, new)?;
    artwork::drop_unused(c.doc_mut()?, &[old]);
    Ok(new)
}

fn into_frame(doc: &mut Doc, id: ItemId, asset: Asset) -> Result<AssetId> {
    let area = ops::visual_bounds(doc, &[id]).ok_or_else(|| EngineError::new(format!("object {id} has no area")))?;
    let it = doc.item(id).cloned().ok_or_else(|| EngineError::new(format!("no object with id {id}")))?;
    let outer = it.group.map(|g| doc.world_xf(g)).unwrap_or(Affine::IDENTITY);
    let old = artwork::own_assets(doc, id);
    for child in it.all_children() {
        doc.remove_item(child);
    }
    if let Some(story) = it.story() {
        let empty = doc.story_mut(story).is_some_and(|st| {
            st.frames.retain(|f| *f != id);
            st.frames.is_empty()
        });
        if empty {
            doc.stories.remove(&story);
        }
    }
    let (w, h) = asset.natural_size();
    let new = doc.add_asset(asset);
    if let Some(x) = doc.item_mut(id) {
        x.kind = ItemKind::Graphic(Graphic { asset: Some(new), content: Affine::translate((area.x0, area.y0)) * over_old((area.width().max(0.01), area.height().max(0.01)), (w, h)), fitting: None });
        x.shape = Shape::Rect { rect: Rect::new(area.x0, area.y0, area.x1, area.y1) };
        x.xf = outer.inverse();
        x.fill = Paint::None;
        x.stroke = Stroke::default();
        x.corner = Corner::default();
        x.style = Some(BASIC_GRAPHIC.into());
        x.opacity = 1.0;
        x.blend = "normal".into();
        x.effects = Attrs::new();
        for k in ["artwork", "clipMask", "opacityMask", "isolate"] {
            x.extra.remove(k);
        }
    }
    artwork::drop_unused(doc, &old);
    Ok(new)
}

fn file_of(p: &Value) -> Result<(String, Vec<u8>)> {
    match (args::opt_str(p, "base64"), args::opt_str(p, "path")) {
        (Some(b), _) => Ok((args::opt_str(p, "name").unwrap_or("picture.png").to_string(), unb64(b))),
        (None, Some(path)) => Ok((Path::new(path).file_name().and_then(|n| n.to_str()).unwrap_or("picture").to_string(), std::fs::read(path).map_err(|e| EngineError::new(format!("cannot read {path}: {e}")))?)),
        (None, None) => Err(EngineError::new("missing `path` (the file) or `base64` with `name`")),
    }
}

fn measure(_: &mut Ctx, p: &Value) -> Result<Value> {
    let (name, data) = file_of(p)?;
    let a = assets::make(&name, data, None, args::opt_u64(p, "page").unwrap_or(0) as u32)?;
    let (w, h) = a.natural_size();
    Ok(json!({"name": a.name, "mime": a.mime, "width": w, "height": h, "pixels": a.pixels.map(|(w, h)| [w, h])}))
}

fn replace_content(c: &mut Ctx, p: &Value) -> Result<Value> {
    let id = match one_id(p, "id") {
        Some(id) => id,
        None => *c.selection().items.first().ok_or_else(|| EngineError::new("needs a selection: select one object, or pass `id`"))?,
    };
    let (name, data) = file_of(p)?;
    if is_text_name(&name) {
        return Err(EngineError::new(format!("{name} holds text: a picture, a drawing or a PDF page can replace an object")));
    }
    let doc = c.doc()?;
    let it = doc.item(id).cloned().ok_or_else(|| EngineError::new(format!("no object with id {id}")))?;
    let asset = assets::make(&name, data, None, args::opt_u64(p, "page").unwrap_or(0) as u32)?;
    let held = it.graphic().and_then(|g| g.asset);
    let was = held.and_then(|a| doc.assets.get(&a)).map(Asset::natural_size);
    let new = match (held, was) {
        (Some(old), Some(was)) => swap_picture(c, id, old, was, asset)?,
        _ => into_frame(c.doc_mut()?, id, asset)?,
    };
    c.set_selection(Selection::items(vec![id]));
    c.label("Replace Content");
    Ok(json!({"id": id, "asset": new, "name": name}))
}

pub fn register(r: &mut Registry) {
    cmd("file.measure", "Measure a File").needs(Needs::Nothing).query().sig("{path? | base64 with name, page?: 0-based}").reg(r, measure);
    cmd("frame.replaceContent", "Replace Content").sig("{id?, path? | base64 with name, page?: 0-based}").reg(r, replace_content);
}
