use std::collections::HashMap;

use formdesign_model::doc::Doc;
use formdesign_model::geom::{Affine, BezPath, KShape, Point, Rect};
use formdesign_model::ids::{ItemId, StoryId};
use formdesign_model::item::{AutoSize, ItemKind, Shape, WrapMode};
use formdesign_model::page::format_number;
use formdesign_model::story::{Inline, Marker, Para, Seg};

use crate::compose::ParaInput;
use crate::flow::{Exclusion, Flow, FrameSpec, Flower};
use crate::fonts::FontBook;
use crate::onpath::{self, OnPath};
use crate::para::{self, Context};

pub struct StoryLayout {
    pub story: StoryId,
    pub frames: Vec<ItemId>,
    pub specs: Vec<FrameSpec>,
    pub flow: Flow,
    pub on_path: Option<OnPath>,
}

#[derive(Default)]
pub struct DocLayout {
    pub stories: HashMap<StoryId, StoryLayout>,
    pub frame_of: HashMap<ItemId, (StoryId, usize)>,
    pub on_page: HashMap<(StoryId, usize), StoryLayout>,
}

impl DocLayout {
    pub fn frame(&self, item: ItemId) -> Option<(&StoryLayout, usize)> {
        let (s, i) = self.frame_of.get(&item)?;
        Some((self.stories.get(s)?, *i))
    }

    pub fn frame_on(&self, item: ItemId, page: Option<usize>) -> Option<(&StoryLayout, usize)> {
        if let Some(p) = page
            && let Some((s, i)) = self.frame_of.get(&item)
            && let Some(sl) = self.on_page.get(&(*s, p))
        {
            return Some((sl, *i));
        }
        self.frame(item)
    }

    pub fn overset(&self, story: StoryId) -> bool {
        self.stories.get(&story).map(|s| s.flow.overset || s.on_path.as_ref().map(|p| p.overset).unwrap_or(false)).unwrap_or(false)
    }
}

struct DocCtx<'a> {
    doc: &'a Doc,
    pages: Vec<Option<usize>>,
    frame_items: Vec<ItemId>,
    exc: crate::compose::Exceptions,
    notes: std::collections::HashMap<usize, usize>,
    heads: &'a Headings,
}

/// The paragraphs in each running header style, in reading order, with the page each one starts on.
#[derive(Default)]
struct Headings(HashMap<String, Vec<(usize, String)>>);

impl Headings {
    fn collect(doc: &Doc, lay: &DocLayout) -> Headings {
        let names = header_names(doc);
        let styles: std::collections::HashSet<&str> = doc.variables.iter().filter(|v| names.contains(&v.name.as_str())).filter_map(|v| v.value.get("style").and_then(|s| s.as_str())).collect();
        if styles.is_empty() {
            return Headings::default();
        }
        let mut found: HashMap<&str, Vec<((usize, i64, i64, usize, usize, i64), String)>> = HashMap::new();
        for (order, (sid, story)) in doc.stories.iter().enumerate() {
            let Some(l) = lay.stories.get(sid) else { continue };
            if l.frames.first().is_none_or(|f| doc.parent_of(*f).is_some()) {
                continue;
            }
            let mut last = None;
            for line in &l.flow.lines {
                if last.is_some_and(|p| p >= line.para) {
                    continue;
                }
                last = Some(line.para);
                let Some(para) = story.paras.get(line.para) else { continue };
                let Some(style) = styles.get(para.style.as_str()).copied() else { continue };
                let Some(fid) = l.frames.get(line.frame) else { continue };
                let Some(page) = doc.page_of(*fid) else { continue };
                if uses_variable(std::slice::from_ref(para), &names) {
                    continue;
                }
                let text = para.plain();
                if text.trim().is_empty() {
                    continue;
                }
                let b = doc.bounds(*fid).unwrap_or_default();
                found.entry(style).or_default().push(((page, b.y0.round() as i64, b.x0.round() as i64, order, line.column, line.baseline.round() as i64), text));
            }
        }
        Headings(found.into_iter().map(|(style, mut list)| {
            list.sort_by_key(|h| h.0);
            (style.to_string(), list.into_iter().map(|(at, text)| (at.0, text)).collect())
        }).collect())
    }

    /// The first heading that starts on the page, or its last when `last` is set; a page without one keeps the
    /// latest heading before it.
    fn text(&self, style: &str, page: usize, last: bool) -> String {
        let Some(list) = self.0.get(style) else { return String::new() };
        let from = list.partition_point(|h| h.0 < page);
        let upto = list.partition_point(|h| h.0 <= page);
        let at = if !last && from < upto { Some(from) } else { upto.checked_sub(1) };
        at.map(|i| list[i].1.clone()).unwrap_or_default()
    }
}

fn header_names(doc: &Doc) -> Vec<&str> {
    doc.variables.iter().filter(|v| v.kind == "runningHeader").map(|v| v.name.as_str()).collect()
}

fn uses_variable(paras: &[Para], names: &[&str]) -> bool {
    paras.iter().any(|p| {
        p.segs.iter().any(|s| match s {
            Seg::Inline { inline: Inline::Variable { name }, .. } => names.contains(&name.as_str()),
            Seg::Inline { inline: Inline::Table { table }, .. } => table.cells.iter().any(|c| uses_variable(&c.paras, names)),
            Seg::Inline { inline: Inline::Footnote { paras }, .. } => uses_variable(paras, names),
            _ => false,
        })
    })
}

/// Footnote numbers that restart on every page or section, from where the previous flow placed each note.
fn note_numbers(doc: &Doc, flow: &Flow, pages: &[Option<usize>], restart: &str) -> std::collections::HashMap<usize, usize> {
    let mut placed: Vec<(usize, usize)> = flow.notes.iter().map(|n| (n.ordinal, n.frame)).collect();
    placed.sort_unstable();
    placed.dedup_by_key(|p| p.0);
    let mut count: std::collections::HashMap<Option<usize>, usize> = std::collections::HashMap::new();
    let mut out = std::collections::HashMap::new();
    for (ordinal, frame) in placed {
        let page = pages.get(frame).copied().flatten();
        let key = match restart {
            "section" => page.map(|p| doc.section_for(p).map(|s| s.start).unwrap_or(0)),
            _ => page,
        };
        let n = count.entry(key).or_insert(0);
        *n += 1;
        out.insert(ordinal, *n);
    }
    out
}

/// Numbers every placed footnote of every story in reading order of where it lands
/// (page, then the frame's top and left, then column and the story's own order), so
/// stories on one page share a sequence.
fn doc_note_numbers(doc: &Doc, lay: &DocLayout, restart: &str, start: usize) -> std::collections::HashMap<StoryId, std::collections::HashMap<usize, usize>> {
    let order: std::collections::HashMap<StoryId, usize> = doc.stories.keys().enumerate().map(|(i, s)| (*s, i)).collect();
    let mut all: Vec<(usize, i64, i64, usize, usize, usize, StoryId)> = Vec::new();
    for (sid, l) in &lay.stories {
        let mut seen = std::collections::HashSet::new();
        for n in &l.flow.notes {
            if !seen.insert(n.ordinal) {
                continue;
            }
            let Some(fid) = l.frames.get(n.frame) else { continue };
            let page = doc.page_of(*fid).unwrap_or(usize::MAX);
            let b = doc.bounds(*fid).unwrap_or_default();
            all.push((page, b.y0.round() as i64, b.x0.round() as i64, n.column, order.get(sid).copied().unwrap_or(0), n.ordinal, *sid));
        }
    }
    all.sort_unstable();
    let mut count: std::collections::HashMap<Option<usize>, usize> = std::collections::HashMap::new();
    let mut out: std::collections::HashMap<StoryId, std::collections::HashMap<usize, usize>> = std::collections::HashMap::new();
    for (page, _, _, _, _, ordinal, sid) in all {
        let key = match restart {
            "page" => Some(page),
            "section" => Some(doc.section_for(page).map(|s| s.start).unwrap_or(0)),
            _ => None,
        };
        let n = count.entry(key).or_insert(0);
        *n += 1;
        let value = if key.is_none() { start + *n - 1 } else { *n };
        out.entry(sid).or_default().insert(ordinal, value);
    }
    out
}

impl Context for DocCtx<'_> {
    fn inline_size(&self, item: ItemId) -> Option<(f64, f64)> {
        let it = self.doc.item(item)?;
        let b = it.xf.transform_rect_bbox(it.shape.bbox());
        Some((b.width(), b.height()))
    }

    fn variable(&self, name: &str, frame: usize) -> String {
        let page = self.pages.get(frame).copied().flatten();
        if let Some(v) = self.doc.variables.iter().find(|v| v.name == name).filter(|v| v.kind == "runningHeader") {
            let style = v.value.get("style").and_then(|s| s.as_str()).unwrap_or("");
            let last = v.value.get("use").and_then(|s| s.as_str()) == Some("last");
            return page.map(|p| self.heads.text(style, p, last)).unwrap_or_default();
        }
        self.doc.variable_text_in(name, page, self.frame_items.get(frame).copied())
    }

    fn marker(&self, marker: Marker, frame: usize) -> String {
        let page = self.pages.get(frame).copied().flatten();
        match (marker, page) {
            (Marker::PageNumber, Some(p)) => self.doc.page_name(p),
            (Marker::NextPageNumber, Some(p)) => {
                let next = self.pages.iter().skip(frame + 1).flatten().find(|q| **q != p).copied().unwrap_or(p + 1);
                self.doc.page_name(next.min(self.doc.page_count().saturating_sub(1)))
            }
            (Marker::PrevPageNumber, Some(p)) => {
                let prev = self.pages.iter().take(frame).flatten().rev().find(|q| **q != p).copied().unwrap_or(p.saturating_sub(1));
                self.doc.page_name(prev)
            }
            (Marker::SectionName, Some(p)) => self.doc.section_for(p).map(|s| s.marker.clone()).unwrap_or_default(),
            (Marker::PageNumber, None) => "#".into(),
            _ => String::new(),
        }
    }

    fn footnote_number(&self, ordinal: usize) -> String {
        let o = self.doc.prefs.get("footnotes");
        let style = o.and_then(|v| v.get("numbering")).and_then(|v| v.as_str()).unwrap_or("arabic");
        let start = o.and_then(|v| v.get("start")).and_then(|v| v.as_u64()).unwrap_or(1).max(1) as usize;
        let n = self.notes.get(&ordinal).copied().unwrap_or(ordinal + start - 1);
        if style == "symbols" {
            const SYM: [&str; 6] = ["*", "\u{2020}", "\u{2021}", "\u{a7}", "\u{2016}", "\u{b6}"];
            let i = n.saturating_sub(1);
            return SYM[i % SYM.len()].repeat(i / SYM.len() + 1);
        }
        format_number(n as u32, style)
    }

    fn footnote_label(&self, ordinal: usize) -> String {
        let o = self.doc.prefs.get("footnotes");
        let s = |k: &str, d: &str| o.and_then(|v| v.get(k)).and_then(|v| v.as_str()).unwrap_or(d).to_string();
        format!("{}{}{}{}", s("prefix", ""), self.footnote_number(ordinal), s("suffix", ""), s("separator", " "))
    }

    fn vertical(&self, frame: usize) -> bool {
        self.frame_items.get(frame).and_then(|f| self.doc.item(*f)).is_some_and(|it| matches!(&it.kind, ItemKind::Text(t) if t.vertical))
    }

    fn exceptions(&self) -> crate::compose::Exceptions {
        self.exc.clone()
    }

    fn hidden(&self, over: &formdesign_model::attrs::Attrs) -> bool {
        if over.get("change").and_then(|v| v.as_str()) == Some("deleted") {
            return true;
        }
        let Some(conds) = over.get("conditions").and_then(|v| v.as_array()).filter(|a| !a.is_empty()) else { return false };
        conds.iter().filter_map(|c| c.as_str()).all(|c| self.doc.conditions.iter().any(|d| d.name == c && !d.visible))
    }
}

fn frame_inner(shape: &Shape, insets: &formdesign_model::geom::Edges) -> Rect {
    let b = shape.bbox();
    Rect::new(b.x0 + insets.inside, b.y0 + insets.top, (b.x1 - insets.outside).max(b.x0 + insets.inside + 1.0), (b.y1 - insets.bottom).max(b.y0 + insets.top + 1.0))
}

fn exclusions(doc: &Doc, frame: ItemId, inv: Affine) -> Vec<Exclusion> {
    let Some(si) = doc.spread_of(frame) else { return Vec::new() };
    let spread = &doc.spreads[si];
    let mut out = Vec::new();
    let own_story = match doc.item(frame).map(|i| &i.kind) {
        Some(ItemKind::Text(t)) => Some(t.story),
        _ => None,
    };
    for id in doc.walk(&spread.items) {
        if id == frame {
            continue;
        }
        let Some(it) = doc.item(id) else { continue };
        let Some(w) = &it.wrap else { continue };
        if w.mode == WrapMode::None || it.hidden || (own_story.is_some() && it.anchored_in == own_story) {
            continue;
        }
        if doc.layer(it.layer).map(|l| !l.visible).unwrap_or(false) {
            continue;
        }
        let xf = inv * doc.world_xf(id);
        let local = if w.mode == WrapMode::Contour { it.contour_path().unwrap_or_else(|| it.shape.to_path(&it.corner)) } else { it.shape.to_path(&it.corner) };
        let path = xf * local;
        let b = path.bounding_box();
        let o = &w.offsets;
        let rect = Rect::new(b.x0 - o.inside, b.y0 - o.top, b.x1 + o.outside, b.y1 + o.bottom);
        out.push(Exclusion {
            rect,
            mode: w.mode,
            side: w.side.clone(),
            path: (w.mode == WrapMode::Contour).then_some(path),
            pad: o.max(),
            invert: w.invert,
        });
    }
    out
}

/// Text wrap for the story's own custom-positioned anchored objects, where the flow placed them: the object's
/// bounds set at its anchor point in the frame's coordinates, grown by its wrap offsets. Contour wrap uses the bounds.
fn anchored_wraps(doc: &Doc, flow: &Flow, specs: &[FrameSpec]) -> Vec<(usize, ItemId, Exclusion)> {
    let mut out = Vec::new();
    for a in flow.anchors.iter().filter(|a| !a.inline) {
        let Some(it) = doc.item(a.item) else { continue };
        let Some(w) = &it.wrap else { continue };
        if w.mode == WrapMode::None || it.hidden || specs.get(a.frame).is_none_or(|s| s.vertical) {
            continue;
        }
        let b = it.xf.transform_rect_bbox(it.shape.bbox());
        let o = &w.offsets;
        let rect = Rect::new(a.x - o.inside, a.y - o.top, a.x + b.width() + o.outside, a.y + b.height() + o.bottom);
        let mode = if w.mode == WrapMode::Contour { WrapMode::BoundingBox } else { w.mode };
        out.push((a.frame, a.item, Exclusion { rect, mode, side: w.side.clone(), path: None, pad: o.max(), invert: w.invert }));
    }
    out
}

pub fn frame_spec(doc: &Doc, id: ItemId) -> Option<FrameSpec> {
    let it = doc.item(id)?;
    let ItemKind::Text(t) = &it.kind else { return None };
    let world = doc.world_xf(id);
    let inv = world.inverse();
    let real_inner = frame_inner(&it.shape, &t.insets);
    let flip = vertical_frame_xf(real_inner).inverse();
    let inner = if t.vertical { Rect::new(real_inner.y0, real_inner.x0, real_inner.y1, real_inner.x1) } else { real_inner };
    let shape: Option<BezPath> = match it.shape {
        _ if t.vertical => None,
        Shape::Rect { .. } if it.corner.radius <= 0.0 => None,
        _ => Some(it.shape.to_path(&it.corner)),
    };
    let page = doc.page_of(id);
    let note_opts = doc.prefs.get("footnotes");
    let note_columns = note_opts.and_then(|v| v.get("columns")).and_then(|v| v.as_u64()).unwrap_or(0).min(6) as u32;
    let grid = if doc.settings.baseline.increment > 0.0 {
        let origin = world * Point::new(0.0, 0.0);
        let top = if doc.settings.baseline.from_margin { doc.settings.margins.top } else { 0.0 };
        Some((doc.settings.baseline.start + top - origin.y, doc.settings.baseline.increment))
    } else {
        None
    };
    Some(FrameSpec {
        item: id,
        inner,
        columns: t.column_plan(inner.width()).0,
        gutter: t.gutter,
        fixed_column: t.column_plan(inner.width()).1,
        vjust: t.vjust,
        first_baseline: t.first_baseline,
        first_min: t.first_baseline_min,
        balance: t.balance,
        exclusions: if t.ignore_wrap {
            Vec::new()
        } else if t.vertical {
            exclusions(doc, id, flip * inv)
        } else {
            exclusions(doc, id, inv)
        },
        right_page: page.map(|p| doc.is_right_page(p)).unwrap_or(true),
        grow: !t.vertical && matches!(t.autosize, AutoSize::Height | AutoSize::Both),
        grid: if t.vertical { None } else { grid },
        page: page.unwrap_or(0),
        page_number: doc.page_number(page.unwrap_or(0)),
        shape,
        vertical: t.vertical,
        span_notes: !t.vertical && ((t.span_notes && t.column_plan(inner.width()).0 > 1) || note_columns > 0),
        note_reserve: 0.0,
        note_columns,
        note_split: Vec::new(),
        note_join: note_opts.filter(|o| o.get("runIn").and_then(|v| v.as_bool()) == Some(true)).map(|o| o.get("runInSeparator").and_then(|v| v.as_str()).unwrap_or("\u{2003}").to_string()),
    })
}

/// Maps a vertical frame's composition space (lines run along x, stack downward in y)
/// onto the page: the line direction becomes top to bottom and the stacking direction
/// right to left.
pub fn vertical_frame_xf(real_inner: Rect) -> Affine {
    Affine::new([0.0, 1.0, -1.0, 0.0, real_inner.x0 + real_inner.x1, 0.0])
}

pub fn composition_xf(spec: &FrameSpec) -> Affine {
    if spec.vertical { Affine::new([0.0, 1.0, -1.0, 0.0, spec.inner.y0 + spec.inner.y1, 0.0]) } else { Affine::IDENTITY }
}

pub fn layout_story(doc: &Doc, fonts: &FontBook, sid: StoryId) -> Option<StoryLayout> {
    layout_story_at(doc, fonts, sid, None)
}

pub fn layout_story_at(doc: &Doc, fonts: &FontBook, sid: StoryId, page: Option<usize>) -> Option<StoryLayout> {
    layout_story_with(doc, fonts, sid, page, None, &Headings::default())
}

fn layout_story_with(doc: &Doc, fonts: &FontBook, sid: StoryId, page: Option<usize>, preset: Option<&std::collections::HashMap<usize, usize>>, heads: &Headings) -> Option<StoryLayout> {
    let story = doc.story(sid)?;
    let frames: Vec<ItemId> = story.frames.iter().copied().filter(|f| doc.item(*f).is_some()).collect();
    let pages: Vec<Option<usize>> = match page {
        Some(p) => vec![Some(p); frames.len()],
        None => frames.iter().map(|f| doc.page_of(*f)).collect(),
    };
    let words: Vec<String> = doc.prefs.get("hyphenationExceptions").and_then(|v| v.as_array()).map(|a| a.iter().filter_map(|w| w.as_str().map(str::to_string)).collect()).unwrap_or_default();
    let mut ctx = DocCtx { doc, pages, frame_items: frames.clone(), exc: crate::compose::parse_exceptions(&words), notes: preset.cloned().unwrap_or_default(), heads };
    let path_frame = frames.first().and_then(|f| doc.item(*f)).and_then(|it| match &it.kind {
        ItemKind::Text(t) => t.on_path.clone().map(|p| (it.shape.to_path(&it.corner), p)),
        _ => None,
    });
    if let Some((path, pt)) = path_frame {
        let inputs: Vec<ParaInput> = story.paras.iter().map(|p| para::build(&doc.styles, p, None, 0, &ctx, 0).input).collect();
        let lay = onpath::lay(fonts, &inputs, &path, pt.start, pt.flip, &pt.align);
        return Some(StoryLayout { story: sid, frames, specs: Vec::new(), flow: Flow::default(), on_path: Some(lay) });
    }
    let mut specs: Vec<FrameSpec> = frames.iter().filter_map(|f| frame_spec(doc, *f)).collect();
    let base: Vec<usize> = specs.iter().map(|s| s.exclusions.len()).collect();
    let mut flow = Flower::new(fonts, &doc.styles, &specs, &ctx).flow(&story.paras);
    let mut last: Vec<(ItemId, usize, i64, i64)> = Vec::new();
    for _ in 0..3 {
        let wraps = anchored_wraps(doc, &flow, &specs);
        let key: Vec<(ItemId, usize, i64, i64)> = wraps.iter().map(|(f, item, e)| (*item, *f, e.rect.x0.round() as i64, e.rect.y0.round() as i64)).collect();
        if wraps.is_empty() || key == last {
            break;
        }
        for (s, n) in specs.iter_mut().zip(&base) {
            s.exclusions.truncate(*n);
        }
        for (f, _, e) in wraps {
            if let Some(s) = specs.get_mut(f) {
                s.exclusions.push(e);
            }
        }
        last = key;
        flow = Flower::new(fonts, &doc.styles, &specs, &ctx).flow(&story.paras);
    }
    if specs.iter().any(|s| s.span_notes) && !flow.notes.is_empty() {
        for _ in 0..3 {
            let mut moved = false;
            for (i, s) in specs.iter_mut().enumerate().filter(|(_, s)| s.span_notes) {
                let want = flow.frames.get(i).map(|f| f.note_room).unwrap_or(0.0);
                if (want - s.note_reserve).abs() > 0.5 {
                    s.note_reserve = want;
                    moved = true;
                }
                if s.note_columns > 1 && s.note_join.is_none() {
                    let hs: Vec<f64> = flow.notes.iter().filter(|n| n.frame == i).map(|n| n.height).collect();
                    let split = crate::flow::note_split(&hs, s.note_columns as usize);
                    if split != s.note_split {
                        s.note_split = split;
                        moved = true;
                    }
                }
            }
            if !moved {
                break;
            }
            flow = Flower::new(fonts, &doc.styles, &specs, &ctx).flow(&story.paras);
        }
    }
    let restart = doc.prefs.get("footnotes").and_then(|v| v.get("restart")).and_then(|v| v.as_str()).unwrap_or("").to_string();
    if preset.is_none() && (restart == "page" || restart == "section") && !flow.notes.is_empty() {
        for _ in 0..2 {
            let map = note_numbers(doc, &flow, &ctx.pages, &restart);
            if map == ctx.notes {
                break;
            }
            ctx.notes = map;
            flow = Flower::new(fonts, &doc.styles, &specs, &ctx).flow(&story.paras);
        }
    }
    Some(StoryLayout { story: sid, frames, specs, flow, on_path: None })
}

pub fn layout_doc(doc: &Doc, fonts: &FontBook) -> DocLayout {
    let mut out = DocLayout::default();
    for sid in doc.stories.keys() {
        if let Some(l) = layout_story(doc, fonts, *sid) {
            for (i, f) in l.frames.iter().enumerate() {
                out.frame_of.insert(*f, (*sid, i));
            }
            out.stories.insert(*sid, l);
        }
    }
    let mut heads = Headings::collect(doc, &out);
    let names = header_names(doc);
    let users: Vec<StoryId> = doc.stories.iter().filter(|(_, st)| !names.is_empty() && st.frames.first().is_some_and(|f| doc.parent_of(*f).is_none()) && uses_variable(&st.paras, &names)).map(|(s, _)| *s).collect();
    for sid in &users {
        if let Some(l) = layout_story_with(doc, fonts, *sid, None, None, &heads) {
            out.stories.insert(*sid, l);
        }
    }
    if !users.is_empty() {
        heads = Headings::collect(doc, &out);
    }
    let notes = doc.prefs.get("footnotes");
    if notes.and_then(|v| v.get("scope")).and_then(|v| v.as_str()) == Some("document") {
        let restart = notes.and_then(|v| v.get("restart")).and_then(|v| v.as_str()).unwrap_or("").to_string();
        let start = notes.and_then(|v| v.get("start")).and_then(|v| v.as_u64()).unwrap_or(1).max(1) as usize;
        let mut maps: std::collections::HashMap<StoryId, std::collections::HashMap<usize, usize>> = std::collections::HashMap::new();
        for _ in 0..2 {
            let next = doc_note_numbers(doc, &out, &restart, start);
            if next == maps {
                break;
            }
            maps = next;
            for (sid, map) in &maps {
                if let Some(l) = layout_story_with(doc, fonts, *sid, None, Some(map), &heads) {
                    out.stories.insert(*sid, l);
                }
            }
        }
    }
    for (sid, st) in &doc.stories {
        let Some(first) = st.frames.first() else { continue };
        let Some(pi) = doc.parent_of(*first) else { continue };
        let paged = st.paras.iter().any(|p| p.segs.iter().any(|s| matches!(s, formdesign_model::story::Seg::Inline { inline: formdesign_model::story::Inline::Marker { .. } | formdesign_model::story::Inline::Variable { .. }, .. })));
        if !paged {
            continue;
        }
        let pid = doc.parents[pi].id;
        for abs in 0..doc.page_count() {
            let mut cur = doc.page(abs).and_then(|p| p.parent);
            let mut hit = false;
            let mut guard = 0;
            while let Some(c) = cur {
                if c == pid {
                    hit = true;
                    break;
                }
                guard += 1;
                cur = if guard < 8 { doc.parent(c).and_then(|p| p.based_on) } else { None };
            }
            if hit && let Some(l) = layout_story_with(doc, fonts, *sid, Some(abs), None, &heads) {
                out.on_page.insert((*sid, abs), l);
            }
        }
    }
    out
}
