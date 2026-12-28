use std::collections::BTreeMap;
use std::sync::Arc;

use kurbo::{Affine, Rect};
use serde::{Deserialize, Serialize};
use serde_json::Value;

use crate::attrs::Attrs;
use crate::color::{Color, MixPart, Paint, Swatch, SwatchValue, swatch_key};
use crate::geom::Edges;
use crate::ids::{AssetId, ItemId, LayerId, PageId, ParentId, SpreadId, StoryId};
use crate::item::{Asset, Item, ItemKind};
use crate::page::{LAYER_COLORS, Layer, Page, Parent, Section, Spread, format_number};
use crate::story::Story;
use crate::style::Styles;
use crate::{Result, err};

pub const FORMAT_VERSION: u32 = 1;

/// A mixed ink worked out: display RGB, process-equivalent CMYK and the inks (name, tint) it is made of.
#[derive(Debug, Clone, PartialEq)]
pub struct MixEval {
    pub rgb: [f64; 3],
    pub cmyk: [f64; 4],
    pub parts: Vec<(String, f64)>,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Intent {
    Print,
    Web,
    Mobile,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Grid {
    pub start: f64,
    pub increment: f64,
    pub color: String,
    #[serde(default)]
    pub from_margin: bool,
    #[serde(default)]
    pub visible: bool,
}

impl Default for Grid {
    fn default() -> Self {
        Grid { start: 36.0, increment: 12.0, color: "#9fc2ff".into(), from_margin: false, visible: false }
    }
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct DocSettings {
    pub page_width: f64,
    pub page_height: f64,
    pub facing: bool,
    pub intent: Intent,
    pub bleed: Edges,
    pub slug: Edges,
    pub margins: Edges,
    pub columns: u32,
    pub gutter: f64,
    #[serde(default)]
    pub baseline: Grid,
    #[serde(default = "pt")]
    pub units: String,
    #[serde(default)]
    pub start_left: bool,
    #[serde(default)]
    pub primary_text_frame: bool,
    #[serde(default = "yes")]
    pub smart_reflow: bool,
}

fn pt() -> String {
    "pt".into()
}

fn yes() -> bool {
    true
}

impl Default for DocSettings {
    fn default() -> Self {
        DocSettings {
            page_width: 612.0,
            page_height: 792.0,
            facing: true,
            intent: Intent::Print,
            bleed: Edges::default(),
            slug: Edges::default(),
            margins: Edges::all(36.0),
            columns: 1,
            gutter: 12.0,
            baseline: Grid::default(),
            units: pt(),
            start_left: false,
            primary_text_frame: false,
            smart_reflow: true,
        }
    }
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(tag = "kind", rename_all = "camelCase")]
pub enum LinkSource {
    Text { story: StoryId, start: usize, end: usize },
    Item { item: ItemId },
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(tag = "kind", content = "value", rename_all = "camelCase")]
pub enum LinkDest {
    Url(String),
    Email(String),
    Page(usize),
    Anchor(String),
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Hyperlink {
    pub id: u64,
    pub name: String,
    pub source: LinkSource,
    pub dest: LinkDest,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Article {
    pub name: String,
    pub items: Vec<ItemId>,
    #[serde(default = "yes")]
    pub export: bool,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Condition {
    pub name: String,
    pub visible: bool,
    pub color: String,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Variable {
    pub name: String,
    pub kind: String,
    #[serde(default)]
    pub value: Attrs,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Home {
    Spread(usize),
    Parent(usize),
    Group(ItemId),
    Anchored(StoryId),
}

/// The rows of the data merge source. They are shared, so the copy of the document that an edit or an undo step
/// keeps does not repeat them.
#[derive(Debug, Clone, Default)]
pub struct DataRows(pub Arc<Vec<Vec<String>>>);

impl DataRows {
    pub fn is_empty(&self) -> bool {
        self.0.is_empty()
    }
}

impl Serialize for DataRows {
    fn serialize<S: serde::Serializer>(&self, s: S) -> std::result::Result<S::Ok, S::Error> {
        self.0.as_slice().serialize(s)
    }
}

impl<'de> Deserialize<'de> for DataRows {
    fn deserialize<D: serde::Deserializer<'de>>(d: D) -> std::result::Result<DataRows, D::Error> {
        Vec::deserialize(d).map(|rows| DataRows(Arc::new(rows)))
    }
}

/// The paragraphs in each running header style, in reading order, with the page each one starts on. Only a layout
/// knows the pages, so it is the layout that fills this.
#[derive(Debug, Default, Clone)]
pub struct Headings(pub BTreeMap<String, Vec<(usize, String)>>);

impl Headings {
    /// The first heading that starts on the page, or its last when `last` is set; a page without one keeps the
    /// latest heading before it.
    pub fn text(&self, style: &str, page: usize, last: bool) -> String {
        let Some(list) = self.0.get(style) else { return String::new() };
        let from = list.partition_point(|h| h.0 < page);
        let upto = list.partition_point(|h| h.0 <= page);
        let at = if !last && from < upto { Some(from) } else { upto.checked_sub(1) };
        at.map(|i| list[i].1.clone()).unwrap_or_default()
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Doc {
    pub format: u32,
    pub title: String,
    pub settings: DocSettings,
    pub spreads: Vec<Spread>,
    pub parents: Vec<Parent>,
    pub layers: Vec<Layer>,
    pub items: BTreeMap<ItemId, Arc<Item>>,
    pub stories: BTreeMap<StoryId, Arc<Story>>,
    #[serde(default)]
    pub assets: BTreeMap<AssetId, Asset>,
    pub styles: Styles,
    pub swatches: Vec<Swatch>,
    #[serde(default)]
    pub sections: Vec<Section>,
    #[serde(default)]
    pub hyperlinks: Vec<Hyperlink>,
    #[serde(default)]
    pub articles: Vec<Article>,
    #[serde(default)]
    pub conditions: Vec<Condition>,
    #[serde(default)]
    pub variables: Vec<Variable>,
    #[serde(default)]
    pub prefs: Attrs,
    #[serde(default, rename = "dataRows", skip_serializing_if = "DataRows::is_empty")]
    pub data_rows: DataRows,
    #[serde(default)]
    pub xml: Value,
    next_id: u64,
}

impl Doc {
    pub fn new(title: &str, settings: DocSettings, pages: usize) -> Doc {
        let mut d = Doc {
            format: FORMAT_VERSION,
            title: title.into(),
            settings,
            spreads: Vec::new(),
            parents: Vec::new(),
            layers: Vec::new(),
            items: BTreeMap::new(),
            stories: BTreeMap::new(),
            assets: BTreeMap::new(),
            styles: Styles::default(),
            swatches: Swatch::defaults(),
            sections: vec![Section { start: 0, start_at: Some(1), style: "arabic".into(), prefix: String::new(), marker: String::new(), include_prefix: false }],
            hyperlinks: Vec::new(),
            articles: Vec::new(),
            conditions: Vec::new(),
            variables: default_variables(),
            prefs: Attrs::new(),
            data_rows: DataRows::default(),
            xml: Value::Null,
            next_id: 1,
        };
        let layer = LayerId(d.alloc());
        d.layers.push(Layer::new(layer, "Layer 1", LAYER_COLORS[0]));
        let parent_pages = if d.settings.facing { 2 } else { 1 };
        let pid = ParentId(d.alloc());
        let ppages = (0..parent_pages).map(|_| d.blank_page()).collect();
        d.parents.push(Parent { id: pid, prefix: "A".into(), name: "Parent".into(), based_on: None, pages: ppages, items: Vec::new(), guides: Vec::new() });
        let mut flat = Vec::new();
        for _ in 0..pages.max(1) {
            let mut p = d.blank_page();
            p.parent = Some(pid);
            flat.push(p);
        }
        d.arrange(flat, Vec::new());
        d
    }

    pub fn alloc(&mut self) -> u64 {
        let id = self.next_id;
        self.next_id += 1;
        id
    }

    pub fn bump_ids(&mut self) {
        let mut max = 0;
        max = max.max(self.items.keys().map(|k| k.0).max().unwrap_or(0));
        max = max.max(self.stories.keys().map(|k| k.0).max().unwrap_or(0));
        max = max.max(self.assets.keys().map(|k| k.0).max().unwrap_or(0));
        for s in &self.spreads {
            max = max.max(s.id.0);
            for p in &s.pages {
                max = max.max(p.id.0);
            }
        }
        for p in &self.parents {
            max = max.max(p.id.0);
        }
        for l in &self.layers {
            max = max.max(l.id.0);
        }
        self.next_id = self.next_id.max(max + 1);
    }

    pub fn blank_page(&mut self) -> Page {
        let id = PageId(self.alloc());
        let s = &self.settings;
        Page { id, width: s.page_width, height: s.page_height, margins: s.margins, columns: s.columns, gutter: s.gutter, parent: None, detached: Vec::new(), layout_rule: None, joined: false }
    }

    pub fn arrange(&mut self, pages: Vec<Page>, carried: Vec<(ItemId, usize, Affine)>) {
        let mut spreads: Vec<Vec<Page>> = Vec::new();
        let facing = self.settings.facing;
        let mut cur: Vec<Page> = Vec::new();
        let first_alone = facing && !self.settings.start_left;
        let joins: Vec<bool> = pages.iter().map(|p| p.joined).collect();
        let mut natural = 0usize;
        for (i, p) in pages.into_iter().enumerate() {
            if !p.joined {
                natural += 1;
            }
            cur.push(p);
            let next_joined = joins.get(i + 1).copied().unwrap_or(false);
            let close = !next_joined && (!facing || (first_alone && natural == 1) || cur.iter().filter(|q| !q.joined).count() >= 2 || cur.len() >= 2 && cur.iter().any(|q| q.joined));
            if close {
                spreads.push(std::mem::take(&mut cur));
            }
        }
        if !cur.is_empty() {
            spreads.push(cur);
        }
        let mut new_spreads = Vec::new();
        for pages in spreads {
            let id = self.spreads.iter().find(|s| s.pages.first().map(|p| p.id) == pages.first().map(|p| p.id)).map(|s| s.id).unwrap_or_else(|| SpreadId(self.alloc()));
            new_spreads.push(Spread { id, pages, items: Vec::new(), guides: Vec::new(), transition: None });
        }
        let mut abs = 0;
        let mut page_slot: BTreeMap<usize, (usize, usize)> = BTreeMap::new();
        for (si, s) in new_spreads.iter().enumerate() {
            for pi in 0..s.pages.len() {
                page_slot.insert(abs, (si, pi));
                abs += 1;
            }
        }
        for (id, page_abs, local) in carried {
            let Some(&(si, pi)) = page_slot.get(&page_abs).or_else(|| page_slot.values().last()) else { continue };
            let x = new_spreads[si].page_x(pi);
            new_spreads[si].items.push(id);
            if let Some(it) = self.items.get_mut(&id) {
                Arc::make_mut(it).xf = Affine::translate((x, 0.0)) * local;
            }
        }
        self.spreads = new_spreads;
    }

    pub fn repaginate(&mut self, edit: impl FnOnce(&mut Vec<Page>, &mut Vec<(ItemId, usize, Affine)>, &mut Doc)) {
        let mut pages = Vec::new();
        let mut carried = Vec::new();
        let mut abs = 0;
        for s in std::mem::take(&mut self.spreads) {
            let first_abs = abs;
            abs += s.pages.len();
            for id in &s.items {
                let Some(it) = self.items.get(id) else { continue };
                let b = it.own_bounds();
                let pi = s.nearest_page(b.center().x);
                let x = s.page_x(pi);
                carried.push((*id, first_abs + pi, Affine::translate((-x, 0.0)) * it.xf));
            }
            pages.extend(s.pages);
            self.spreads.push(Spread { id: s.id, pages: Vec::new(), items: Vec::new(), guides: s.guides, transition: s.transition });
        }
        edit(&mut pages, &mut carried, self);
        let guides: Vec<_> = self.spreads.iter().map(|s| (s.id, s.guides.clone(), s.transition.clone())).collect();
        self.arrange(pages, carried);
        for s in self.spreads.iter_mut() {
            if let Some((_, g, t)) = guides.iter().find(|(id, _, _)| *id == s.id) {
                s.guides = g.clone();
                s.transition = t.clone();
            }
        }
    }

    pub fn page_count(&self) -> usize {
        self.spreads.iter().map(|s| s.pages.len()).sum()
    }

    pub fn first_page_of_spread(&self, si: usize) -> usize {
        self.spreads.iter().take(si).map(|s| s.pages.len()).sum()
    }

    pub fn page_slot(&self, abs: usize) -> Option<(usize, usize)> {
        let mut n = abs;
        for (si, s) in self.spreads.iter().enumerate() {
            if n < s.pages.len() {
                return Some((si, n));
            }
            n -= s.pages.len();
        }
        None
    }

    pub fn page(&self, abs: usize) -> Option<&Page> {
        let (si, pi) = self.page_slot(abs)?;
        self.spreads.get(si)?.pages.get(pi)
    }

    pub fn page_mut(&mut self, abs: usize) -> Option<&mut Page> {
        let (si, pi) = self.page_slot(abs)?;
        self.spreads.get_mut(si)?.pages.get_mut(pi)
    }

    pub fn page_rect(&self, abs: usize) -> Option<Rect> {
        let (si, pi) = self.page_slot(abs)?;
        let s = &self.spreads[si];
        let x = s.page_x(pi);
        let p = &s.pages[pi];
        Some(Rect::new(x, 0.0, x + p.width, p.height))
    }

    pub fn is_right_page(&self, abs: usize) -> bool {
        if !self.settings.facing {
            return true;
        }
        let Some((si, pi)) = self.page_slot(abs) else { return true };
        let s = &self.spreads[si];
        if s.pages.len() >= 2 {
            return pi == s.pages.len() - 1;
        }
        abs % 2 == usize::from(self.settings.start_left)
    }

    pub fn section_for(&self, abs: usize) -> Option<&Section> {
        self.sections.iter().filter(|s| s.start <= abs).max_by_key(|s| s.start)
    }

    pub fn page_number(&self, abs: usize) -> u32 {
        let Some(sec) = self.section_for(abs) else { return abs as u32 + 1 };
        let base = match sec.start_at {
            Some(n) => n,
            None => {
                let prev = self.sections.iter().filter(|s| s.start < sec.start).max_by_key(|s| s.start);
                match prev {
                    Some(_) => self.page_number(sec.start.saturating_sub(1)) + 1,
                    None => sec.start as u32 + 1,
                }
            }
        };
        base + (abs - sec.start) as u32
    }

    pub fn page_name(&self, abs: usize) -> String {
        let n = self.page_number(abs);
        match self.section_for(abs) {
            Some(sec) => {
                let num = format_number(n, &sec.style);
                if sec.include_prefix { format!("{}{num}", sec.prefix) } else { num }
            }
            None => n.to_string(),
        }
    }

    pub fn find_page_by_name(&self, name: &str) -> Option<usize> {
        (0..self.page_count()).find(|&i| self.page_name(i) == name)
    }

    pub fn item(&self, id: ItemId) -> Option<&Item> {
        self.items.get(&id).map(|a| a.as_ref())
    }

    pub fn item_mut(&mut self, id: ItemId) -> Option<&mut Item> {
        self.items.get_mut(&id).map(Arc::make_mut)
    }

    pub fn story(&self, id: StoryId) -> Option<&Story> {
        self.stories.get(&id).map(|a| a.as_ref())
    }

    pub fn story_mut(&mut self, id: StoryId) -> Option<&mut Story> {
        self.stories.get_mut(&id).map(Arc::make_mut)
    }

    pub fn new_story(&mut self, style: &str) -> StoryId {
        let id = StoryId(self.alloc());
        self.stories.insert(id, Arc::new(Story::new(id, style)));
        id
    }

    pub fn insert_item(&mut self, mut item: Item, home: Home) -> ItemId {
        if item.id.0 == 0 {
            item.id = ItemId(self.alloc());
        }
        let id = item.id;
        if let Home::Group(g) = home {
            item.group = Some(g);
        }
        if let Home::Anchored(s) = home {
            item.anchored_in = Some(s);
        }
        self.items.insert(id, Arc::new(item));
        match home {
            Home::Spread(si) => {
                if let Some(s) = self.spreads.get_mut(si) {
                    s.items.push(id);
                }
            }
            Home::Parent(pi) => {
                if let Some(p) = self.parents.get_mut(pi) {
                    p.items.push(id);
                }
            }
            Home::Group(g) => {
                if let Some(ItemKind::Group { children }) = self.item_mut(g).map(|i| &mut i.kind) {
                    children.push(id);
                }
            }
            Home::Anchored(_) => {}
        }
        id
    }

    pub fn home(&self, id: ItemId) -> Option<Home> {
        let it = self.item(id)?;
        if let Some(g) = it.group {
            return Some(Home::Group(g));
        }
        if let Some(s) = it.anchored_in {
            return Some(Home::Anchored(s));
        }
        if let Some(si) = self.spreads.iter().position(|s| s.items.contains(&id)) {
            return Some(Home::Spread(si));
        }
        self.parents.iter().position(|p| p.items.contains(&id)).map(Home::Parent)
    }

    pub fn top_of(&self, id: ItemId) -> ItemId {
        let mut cur = id;
        let mut guard = 0;
        while let Some(g) = self.item(cur).and_then(|i| i.group) {
            cur = g;
            guard += 1;
            if guard > 64 {
                break;
            }
        }
        cur
    }

    pub fn spread_of(&self, id: ItemId) -> Option<usize> {
        let top = self.top_of(id);
        if let Some(st) = self.item(top).and_then(|i| i.anchored_in) {
            let frame = self.story(st)?.frames.first().copied()?;
            return self.spread_of(frame);
        }
        self.spreads.iter().position(|s| s.items.contains(&top))
    }

    pub fn parent_of(&self, id: ItemId) -> Option<usize> {
        let top = self.top_of(id);
        self.parents.iter().position(|p| p.items.contains(&top))
    }

    pub fn page_of(&self, id: ItemId) -> Option<usize> {
        let si = self.spread_of(id)?;
        let b = self.bounds(id)?;
        let s = &self.spreads[si];
        let pi = s.page_at_x(b.center().x)?;
        Some(self.first_page_of_spread(si) + pi)
    }

    pub fn world_xf(&self, id: ItemId) -> Affine {
        let mut xf = Affine::IDENTITY;
        let mut cur = Some(id);
        let mut guard = 0;
        while let Some(c) = cur {
            let Some(it) = self.item(c) else { break };
            xf = it.xf * xf;
            cur = it.group;
            guard += 1;
            if guard > 64 {
                break;
            }
        }
        xf
    }

    pub fn bounds(&self, id: ItemId) -> Option<Rect> {
        let it = self.item(id)?;
        let parent_xf = match it.group {
            Some(g) => self.world_xf(g),
            None => Affine::IDENTITY,
        };
        match &it.kind {
            ItemKind::Group { .. } | ItemKind::States { .. } if it.artwork().is_none() => {
                let kids = it.children();
                let mut r: Option<Rect> = None;
                for k in kids {
                    if let Some(b) = self.bounds(k) {
                        r = Some(r.map_or(b, |a| a.union(b)));
                    }
                }
                r.or_else(|| Some((parent_xf * it.xf).transform_rect_bbox(it.shape.bbox())))
            }
            _ => Some((parent_xf * it.xf).transform_rect_bbox(it.shape.bbox())),
        }
    }

    /// Points a copied group's masks at its own children, which were copied in the order of `from`.
    pub fn follow_masks(&mut self, from: &[ItemId], id: ItemId) {
        let Some(to) = self.item(id).map(|i| i.children()) else { return };
        if from.len() != to.len() {
            return;
        }
        let Some(it) = self.item(id) else { return };
        let moved: Vec<(&str, u64)> = ["clipMask", "opacityMask"]
            .into_iter()
            .filter_map(|k| {
                let old = it.extra.get(k)?.as_u64()?;
                Some((k, to[from.iter().position(|c| c.0 == old)?].0))
            })
            .collect();
        if let Some(it) = self.item_mut(id).filter(|_| !moved.is_empty()) {
            for (k, v) in moved {
                it.extra.insert(k.into(), Value::from(v));
            }
        }
    }

    pub fn walk(&self, ids: &[ItemId]) -> Vec<ItemId> {
        let mut out = Vec::new();
        for id in ids {
            out.push(*id);
            if let Some(it) = self.item(*id) {
                out.extend(self.walk(&it.all_children()));
            }
        }
        out
    }

    pub fn all_items(&self) -> Vec<ItemId> {
        self.items.keys().copied().collect()
    }

    pub fn detach_from_home(&mut self, id: ItemId) {
        match self.home(id) {
            Some(Home::Spread(si)) => self.spreads[si].items.retain(|x| *x != id),
            Some(Home::Parent(pi)) => self.parents[pi].items.retain(|x| *x != id),
            Some(Home::Group(g)) => {
                if let Some(ItemKind::Group { children }) = self.item_mut(g).map(|i| &mut i.kind) {
                    children.retain(|x| *x != id);
                }
                if let Some(it) = self.item_mut(id) {
                    it.group = None;
                }
            }
            Some(Home::Anchored(_)) | None => {}
        }
    }

    pub fn remove_item(&mut self, id: ItemId) {
        let Some(it) = self.item(id).cloned() else { return };
        for c in it.all_children() {
            self.remove_item(c);
        }
        self.detach_from_home(id);
        if let Some(sid) = it.story() {
            let mut drop_story = false;
            if let Some(st) = self.story_mut(sid) {
                st.frames.retain(|f| *f != id);
                drop_story = st.frames.is_empty();
            }
            if drop_story {
                if let Some(st) = self.story(sid) {
                    for a in st.anchored_items() {
                        self.remove_item(a);
                    }
                }
                self.stories.remove(&sid);
            }
        }
        self.items.remove(&id);
        for a in self.articles.iter_mut() {
            a.items.retain(|x| *x != id);
        }
        self.hyperlinks.retain(|h| !matches!(h.source, LinkSource::Item { item } if item == id));
    }

    pub fn add_asset(&mut self, mut asset: Asset) -> AssetId {
        if asset.id.0 == 0 {
            asset.id = AssetId(self.alloc());
        }
        let id = asset.id;
        self.assets.insert(id, asset);
        id
    }

    pub fn swatch(&self, name: &str) -> Option<&Swatch> {
        let k = swatch_key(name);
        self.swatches.iter().find(|s| s.name == k || s.name.eq_ignore_ascii_case(&k))
    }

    pub fn swatch_color(&self, name: &str, tint: f64, depth: u32) -> Option<Color> {
        if depth > 16 {
            return None;
        }
        let k = swatch_key(name);
        if k.eq_ignore_ascii_case("paper") {
            if let Some(s) = self.swatch("Paper")
                && let SwatchValue::Color { color } = &s.value
            {
                return Some(*color);
            }
            return Some(Color::white());
        }
        let s = self.swatch(&k)?;
        match &s.value {
            SwatchValue::Color { color } => Some(color.tinted(tint)),
            SwatchValue::Tint { base, tint: t } => self.swatch_color(base, t * tint, depth + 1),
            SwatchValue::Gradient { gradient } => gradient.stops.first().map(|s| s.color.tinted(tint)),
            SwatchValue::Mixed { parts } => self.mix_eval(parts, tint).map(|e| Color::Rgb(e.rgb)),
        }
    }

    /// The process-equivalent CMYK of a colour that is an ink's alternate (spot swatches defined in RGB or Lab are
    /// converted the way the plates convert them).
    fn alt_cmyk(c: Color) -> [f64; 4] {
        match c {
            Color::Cmyk(v) => v,
            Color::Gray(g) => [0.0, 0.0, 0.0, g],
            Color::Ink { cmyk: Some(v), .. } => v,
            other => {
                let [r, g, b] = other.to_rgb();
                let k = 1.0 - r.max(g).max(b);
                let d = (1.0 - k).max(1e-6);
                [(1.0 - r - k) / d, (1.0 - g - k) / d, (1.0 - b - k) / d, k]
            }
        }
    }

    /// Mixes a mixed ink's parts: display colour by multiplying each ink's transmittance (each component laid over
    /// the others, as overprinting inks do), the process equivalent by the same union per channel, and the ink parts
    /// (swatch key or process name, tint) the plates split it into.
    pub fn mix_eval(&self, parts: &[MixPart], scale: f64) -> Option<MixEval> {
        let mut rgb = [1.0f64; 3];
        let mut cmyk = [0.0f64; 4];
        let mut out = Vec::new();
        for p in parts {
            let t = (p.tint * scale).clamp(0.0, 1.0);
            let (full_rgb, full_cmyk, key) = if let Some(i) = crate::color::process_plate(&p.ink) {
                let mut u = [0.0; 4];
                u[i] = 1.0;
                (Color::Cmyk(u).to_rgb(), u, ["Cyan", "Magenta", "Yellow", "Black"][i].to_string())
            } else {
                let s = self.swatch(&p.ink)?;
                let SwatchValue::Color { color } = &s.value else { return None };
                (color.to_rgb(), Self::alt_cmyk(*color), s.name.clone())
            };
            for k in 0..3 {
                rgb[k] *= 1.0 - (1.0 - full_rgb[k]) * t;
            }
            for k in 0..4 {
                cmyk[k] = 1.0 - (1.0 - cmyk[k]) * (1.0 - full_cmyk[k] * t);
            }
            out.push((key, t));
        }
        if out.is_empty() {
            return None;
        }
        Some(MixEval { rgb, cmyk, parts: out })
    }

    /// Like `swatch_color`, but a spot or mixed ink comes back as `Color::Ink` so plates and separations can see its inks.
    pub fn swatch_ink_color(&self, name: &str, tint: f64, depth: u32) -> Option<Color> {
        if depth > 16 {
            return None;
        }
        let k = swatch_key(name);
        let Some(i) = self.swatches.iter().position(|s| s.name == k || s.name.eq_ignore_ascii_case(&k)) else { return self.swatch_color(name, tint, depth) };
        let s = &self.swatches[i];
        match &s.value {
            SwatchValue::Color { color } if s.spot => {
                let c = color.tinted(tint);
                Some(Color::Ink { sw: i as u32, tint, rgb: c.to_rgb(), cmyk: matches!(c, Color::Cmyk(_)).then(|| Self::alt_cmyk(c)) })
            }
            SwatchValue::Tint { base, tint: t } => self.swatch_ink_color(base, t * tint, depth + 1),
            SwatchValue::Mixed { parts } => self.mix_eval(parts, tint).map(|e| Color::Ink { sw: i as u32, tint, rgb: e.rgb, cmyk: Some(e.cmyk) }),
            _ => self.swatch_color(name, tint, depth),
        }
    }

    /// `paint_color` with ink identity kept for spot and mixed ink swatches.
    pub fn paint_ink_color(&self, paint: &Paint) -> Option<Color> {
        match paint {
            Paint::Swatch { name, tint } => self.swatch_ink_color(name, *tint, 0),
            other => self.paint_color(other),
        }
    }

    /// Whether a spot ink prints as process (Ink Manager "All Spots to Process" or its own setting), and the spot it
    /// is an alias of, if any.
    pub fn ink_setting(&self, ink: &str) -> (bool, Option<String>) {
        let Some(inks) = self.prefs.get("inks").and_then(|v| v.as_object()) else { return (false, None) };
        let all = inks.get("$allToProcess").and_then(|v| v.as_bool()).unwrap_or(false);
        let o = inks.get(ink);
        let process = all || o.and_then(|o| o.get("toProcess")).and_then(|v| v.as_bool()).unwrap_or(false);
        let alias = o.and_then(|o| o.get("alias")).and_then(|v| v.as_str()).filter(|a| !a.is_empty()).map(str::to_string);
        (process, alias)
    }

    /// The ink parts (ink name, tint) a colour is made of: an ink colour's components, empty for any other colour.
    pub fn ink_parts(&self, c: &Color) -> Vec<(String, f64)> {
        let Color::Ink { sw, tint, .. } = c else { return Vec::new() };
        let Some(s) = self.swatches.get(*sw as usize) else { return Vec::new() };
        match &s.value {
            SwatchValue::Color { .. } => vec![(s.name.clone(), *tint)],
            SwatchValue::Mixed { parts } => self.mix_eval(parts, *tint).map(|e| e.parts).unwrap_or_default(),
            _ => Vec::new(),
        }
    }

    /// The plates a separation makes: Cyan, Magenta, Yellow, Black, then each spot ink that does not print as
    /// process (an aliased spot shares its target's plate).
    pub fn plate_names(&self) -> Vec<String> {
        let mut out: Vec<String> = ["Cyan", "Magenta", "Yellow", "Black"].iter().map(|s| s.to_string()).collect();
        for s in self.swatches.iter().filter(|s| s.spot && matches!(s.value, SwatchValue::Color { .. })) {
            let (process, alias) = self.ink_setting(&s.name);
            if !process && alias.is_none() {
                out.push(s.name.clone());
            }
        }
        out
    }

    /// How much of `plate` (an index into `plate_names`) a colour puts down, 0 to 1. Ink colours split into their
    /// inks; any other colour is separated into process plates; registration colour is on every plate.
    pub fn plate_density(&self, c: Color, plate: usize) -> f64 {
        let names = self.plate_names();
        let mut d = 0.0f64;
        let mut add = |v: f64| d = 1.0 - (1.0 - d) * (1.0 - v.clamp(0.0, 1.0));
        match c {
            Color::Ink { .. } => {
                for (ink, t) in self.ink_parts(&c) {
                    if let Some(i) = crate::color::process_plate(&ink) {
                        if i == plate {
                            add(t);
                        }
                        continue;
                    }
                    let (process, alias) = self.ink_setting(&ink);
                    if process {
                        if plate < 4
                            && let Some(SwatchValue::Color { color }) = self.swatch(&ink).map(|s| &s.value)
                        {
                            add(Self::alt_cmyk(*color)[plate] * t);
                        }
                        continue;
                    }
                    let target = alias.as_deref().and_then(|a| self.swatch(a)).map(|s| s.name.clone()).unwrap_or(ink);
                    if names.get(plate) == Some(&target) {
                        add(t);
                    }
                }
            }
            Color::Cmyk([1.0, 1.0, 1.0, 1.0]) => add(1.0),
            other if plate < 4 => add(Self::alt_cmyk(other)[plate]),
            _ => {}
        }
        d
    }

    pub fn paint_color(&self, paint: &Paint) -> Option<Color> {
        match paint {
            Paint::None => None,
            Paint::Swatch { name, tint } => self.swatch_color(name, *tint, 0),
            Paint::Color { color } => Some(*color),
            Paint::Gradient { gradient } => gradient.stops.first().map(|s| s.color),
        }
    }

    pub fn gradient_of(&self, paint: &Paint) -> Option<crate::color::Gradient> {
        match paint {
            Paint::Gradient { gradient } => Some(gradient.clone()),
            Paint::Swatch { name, .. } => match &self.swatch(name)?.value {
                SwatchValue::Gradient { gradient } => Some(gradient.clone()),
                _ => None,
            },
            _ => None,
        }
    }

    pub fn layer(&self, id: LayerId) -> Option<&Layer> {
        self.layers.iter().find(|l| l.id == id)
    }

    pub fn layer_index(&self, id: LayerId) -> usize {
        self.layers.iter().position(|l| l.id == id).unwrap_or(0)
    }

    pub fn parent(&self, id: ParentId) -> Option<&Parent> {
        self.parents.iter().find(|p| p.id == id)
    }

    pub fn parent_by_label(&self, label: &str) -> Option<&Parent> {
        let l = label.trim();
        self.parents.iter().find(|p| p.label() == l || p.prefix == l || p.name == l || format!("{}-{}", p.prefix, p.name).eq_ignore_ascii_case(l))
    }

    pub fn variable_text(&self, name: &str, page: Option<usize>) -> String {
        self.variable_text_in(name, page, None)
    }

    pub fn variable_text_in(&self, name: &str, page: Option<usize>, frame: Option<ItemId>) -> String {
        self.variable_text_with(name, page, frame, &Headings::default())
    }

    /// As `variable_text_in`, with the headings of a laid-out document for running headers.
    pub fn variable_text_with(&self, name: &str, page: Option<usize>, frame: Option<ItemId>, heads: &Headings) -> String {
        let Some(v) = self.variables.iter().find(|v| v.name == name) else { return String::new() };
        let text = |k: &str| v.value.get(k).and_then(Value::as_str).unwrap_or("").to_string();
        match v.kind.as_str() {
            "custom" => text("text"),
            "fileName" => self.title.clone(),
            "chapterNumber" => text("number"),
            "lastPageNumber" => self.page_name(self.page_count().saturating_sub(1)),
            "modificationDate" | "creationDate" | "outputDate" => text("date"),
            "liveCaption" => self.live_caption_text(v, frame),
            "runningHeader" => page.map(|p| heads.text(&text("style"), p, text("use") == "last")).unwrap_or_default(),
            _ => text("text"),
        }
    }

    /// Moves every stored page destination after pages move: `to` gives an old page index its new one, or None when
    /// the page is gone.
    pub fn remap_pages(&mut self, to: impl Fn(usize) -> Option<usize>) {
        for h in self.hyperlinks.iter_mut() {
            if let LinkDest::Page(n) = h.dest {
                h.dest = to(n).map_or_else(|| LinkDest::Anchor(String::new()), LinkDest::Page);
            }
        }
        let page = |v: &Value| v.get("page").and_then(Value::as_u64).map(|n| n as usize);
        if let Some(Value::Array(marks)) = self.prefs.get_mut("bookmarks") {
            marks.retain_mut(|m| match page(m).map(&to) {
                Some(Some(n)) => {
                    m["page"] = Value::from(n);
                    true
                }
                Some(None) => false,
                None => true,
            });
            marks.sort_by_key(|m| page(m).unwrap_or(0));
        }
        for it in self.items.values_mut() {
            let Some(action) = it.extra.get("button").and_then(|b| b.get("action")) else { continue };
            if action.get("kind").and_then(Value::as_str) != Some("goToPage") {
                continue;
            }
            let Some(old) = page(action) else { continue };
            let new = to(old);
            if new == Some(old) {
                continue;
            }
            if let Some(action) = Arc::make_mut(it).extra.get_mut("button").and_then(|b| b.get_mut("action")) {
                match new {
                    Some(n) => action["page"] = Value::from(n),
                    None => *action = serde_json::json!({"kind": "none", "pageGone": true}),
                }
            }
        }
    }

    pub fn check(&self) -> Result<()> {
        if self.spreads.is_empty() {
            return err("a document needs at least one page");
        }
        if self.layers.is_empty() {
            return err("a document needs a layer");
        }
        for (id, st) in &self.stories {
            if st.id != *id {
                return err(format!("story {id} is filed under the wrong id"));
            }
            st.check()?;
        }
        Ok(())
    }
}

fn default_variables() -> Vec<Variable> {
    let mk = |name: &str, kind: &str| Variable { name: name.into(), kind: kind.into(), value: Attrs::new() };
    vec![
        mk("Chapter Number", "chapterNumber"),
        mk("Creation Date", "creationDate"),
        mk("File Name", "fileName"),
        mk("Last Page Number", "lastPageNumber"),
        mk("Modification Date", "modificationDate"),
        mk("Output Date", "outputDate"),
        mk("Running Header", "runningHeader"),
    ]
}
