use std::collections::BTreeMap;
use std::sync::Arc;

use formdesign_model::color::Paint;
use formdesign_model::doc::{Doc, Home, LinkSource};
use formdesign_model::geom::{Affine, Point, Rect, Vec2};
use formdesign_model::ids::{ItemId, LayerId, StoryId};
use formdesign_model::item::{Graphic, Item, ItemKind, Shape, Stroke, StrokeAlign, TextFrame};
use formdesign_model::story::{Inline, Para, Seg};

use crate::{EngineError, Result};

pub fn active_layer(doc: &Doc) -> LayerId {
    doc.layers.iter().find(|l| l.visible && !l.locked).or(doc.layers.first()).map(|l| l.id).unwrap_or(LayerId(0))
}

pub fn page_origin(doc: &Doc, abs: usize) -> Result<(usize, f64)> {
    let (si, pi) = doc.page_slot(abs).ok_or_else(|| EngineError::new(format!("no page {}", abs + 1)))?;
    Ok((si, doc.spreads[si].page_x(pi)))
}

pub fn black() -> Paint {
    Paint::swatch("Black")
}

pub fn frame_kind(doc: &mut Doc, content: &str, text: Option<&str>, style: &str) -> (ItemKind, Option<StoryId>) {
    match content {
        "text" => {
            let sid = doc.new_story(style);
            if let Some(t) = text
                && let Some(st) = doc.story_mut(sid)
            {
                st.set_text(t);
            }
            (ItemKind::Text(TextFrame::new(sid)), Some(sid))
        }
        "graphic" | "image" => (ItemKind::Graphic(Graphic { asset: None, content: Affine::IDENTITY, fitting: None }), None),
        _ => (ItemKind::Plain, None),
    }
}

pub fn shape_for(kind: &str, r: Rect) -> Shape {
    match kind {
        "ellipse" | "oval" => Shape::Ellipse { rect: r },
        "polygon" => Shape::Polygon { rect: r, sides: 6, inset: 0.0 },
        "star" => Shape::Polygon { rect: r, sides: 5, inset: 0.5 },
        "line" => Shape::Line { from: (r.x0, r.y0), to: (r.x1, r.y1) },
        _ => Shape::Rect { rect: r },
    }
}

pub fn add_item(doc: &mut Doc, page: usize, local: Shape, kind: ItemKind, fill: Paint, stroke: Stroke) -> Result<ItemId> {
    let (si, x) = page_origin(doc, page)?;
    let layer = active_layer(doc);
    let mut it = Item::new(ItemId(0), kind, local, layer);
    it.xf = Affine::translate((x, 0.0));
    it.fill = fill;
    it.stroke = stroke;
    let story = it.story();
    let id = doc.insert_item(it, Home::Spread(si));
    if let Some(sid) = story
        && let Some(st) = doc.story_mut(sid)
    {
        st.frames.push(id);
    }
    Ok(id)
}

pub fn default_stroke(weight: f64) -> Stroke {
    Stroke { paint: if weight > 0.0 { black() } else { Paint::None }, weight, ..Stroke::default() }
}

pub fn text_para(style: &str, text: &str) -> Para {
    Para::from_text(style, text)
}

pub fn ref_point(b: Rect, name: &str) -> Point {
    let (x, y) = match name {
        "topLeft" | "tl" => (b.x0, b.y0),
        "top" | "tc" => (b.center().x, b.y0),
        "topRight" | "tr" => (b.x1, b.y0),
        "left" | "ml" => (b.x0, b.center().y),
        "right" | "mr" => (b.x1, b.center().y),
        "bottomLeft" | "bl" => (b.x0, b.y1),
        "bottom" | "bc" => (b.center().x, b.y1),
        "bottomRight" | "br" => (b.x1, b.y1),
        _ => (b.center().x, b.center().y),
    };
    Point::new(x, y)
}

pub fn union_bounds(doc: &Doc, ids: &[ItemId]) -> Option<Rect> {
    ids.iter().filter_map(|i| doc.bounds(*i)).reduce(|a, b| a.union(b))
}

pub fn visual_bounds(doc: &Doc, ids: &[ItemId]) -> Option<Rect> {
    let framed = |i: ItemId| doc.item(i).and_then(|it| it.group).is_some_and(|mut g| loop {
        let Some(it) = doc.item(g) else { break false };
        if it.artwork().is_some() {
            break !ids.contains(&i);
        }
        let Some(up) = it.group else { break false };
        g = up;
    });
    let reach = |i: ItemId| {
        let s = &doc.item(i)?.stroke;
        let out = match s.align {
            _ if matches!(s.paint, Paint::None) => 0.0,
            StrokeAlign::Center => s.weight / 2.0,
            StrokeAlign::Outside => s.weight,
            StrokeAlign::Inside => 0.0,
        };
        Some(doc.bounds(i)?.inflate(out, out))
    };
    doc.walk(ids).into_iter().filter(|i| doc.item(*i).is_some_and(|it| it.artwork().is_some() || it.all_children().is_empty()) && !framed(*i)).filter_map(reach).reduce(|a, b| a.union(b))
}

pub fn transform_items(doc: &mut Doc, ids: &[ItemId], m: Affine) {
    for id in ids {
        let parent = doc.item(*id).and_then(|i| i.group).map(|g| doc.world_xf(g)).unwrap_or(Affine::IDENTITY);
        let local_m = parent.inverse() * m * parent;
        if let Some(it) = doc.item_mut(*id) {
            it.xf = local_m * it.xf;
        }
    }
}

pub fn move_items(doc: &mut Doc, ids: &[ItemId], d: Vec2) {
    transform_items(doc, ids, Affine::translate(d));
}

/// Where the text link at `start..end` of `old` sits in `new`, or None when its text was deleted.
fn follow_range(old: &[char], new: &[char], start: usize, end: usize) -> Option<(usize, usize)> {
    let start = start.min(old.len());
    let end = end.clamp(start, old.len());
    let short = old.len().min(new.len());
    let head = old.iter().zip(new).take_while(|(a, b)| a == b).count();
    let tail = old.iter().rev().zip(new.iter().rev()).take_while(|(a, b)| a == b).count();
    let shifted = |i: usize| i + new.len() - old.len();
    for (p, s) in [(head, tail.min(short - head)), (head.min(short - tail), tail)] {
        if end <= p {
            return Some((start, end));
        }
        if start >= old.len() - s {
            return Some((shifted(start), shifted(end)));
        }
    }
    let edits = story_edits(old, new);
    let text = &old[start..end];
    if let Some(e) = edits.iter().find(|e| e.old.start <= start && end <= e.old.end)
        && !text.is_empty()
        && let Some(at) = (e.new.start..e.new.end).filter(|i| new.get(*i..*i + text.len()) == Some(text)).min_by_key(|i| i.abs_diff(start))
    {
        return Some((at, at + text.len()));
    }
    let (mut from, mut to) = (start, end);
    for e in &edits {
        if e.old.end <= start {
            from = e.new.end + (start - e.old.end);
        } else if e.old.start <= start {
            from = e.new.start;
        }
        if e.old.end < end || (e.old.end == end && !e.old.is_empty()) {
            to = e.new.end + (end - e.old.end);
        } else if e.old.start < end {
            to = e.new.end;
        }
    }
    (to > from).then_some((from, to))
}

/// One replaced stretch: what `old` held there and what `new` holds instead.
struct TextEdit {
    old: std::ops::Range<usize>,
    new: std::ops::Range<usize>,
}

/// The separate stretches that changed between two story texts, in order, so a link between two replacements stays
/// where it is. Paragraphs are compared one by one while their number is unchanged.
fn story_edits(old: &[char], new: &[char]) -> Vec<TextEdit> {
    let mut out = Vec::new();
    let breaks = |t: &[char]| t.iter().filter(|c| **c == '\n').count();
    if breaks(old) == breaks(new) {
        let (mut a, mut b) = (0, 0);
        for (x, y) in old.split(|c| *c == '\n').zip(new.split(|c| *c == '\n')) {
            if x != y {
                stretch_edits(x, y, a, b, &mut out);
            }
            a += x.len() + 1;
            b += y.len() + 1;
        }
    } else {
        stretch_edits(old, new, 0, 0, &mut out);
    }
    out
}

/// Words are compared whole; spaces, punctuation and ideographs one by one.
fn words(t: &[char]) -> Vec<&[char]> {
    let word = |c: char| c.is_alphanumeric() && c < '\u{2e80}';
    let mut out = Vec::new();
    let mut from = 0;
    for i in 1..=t.len() {
        if i == t.len() || !(word(t[i - 1]) && word(t[i])) {
            out.push(&t[from..i]);
            from = i;
        }
    }
    out
}

fn push_edit(old: &[char], new: &[char], a: usize, b: usize, out: &mut Vec<TextEdit>) {
    let head = old.iter().zip(new).take_while(|(x, y)| x == y).count();
    let tail = old[head..].iter().rev().zip(new[head..].iter().rev()).take_while(|(x, y)| x == y).count();
    if old.len() + new.len() > 2 * (head + tail) {
        out.push(TextEdit { old: a + head..a + old.len() - tail, new: b + head..b + new.len() - tail });
    }
}

fn stretch_edits(old: &[char], new: &[char], a: usize, b: usize, out: &mut Vec<TextEdit>) {
    let (x, y) = (words(old), words(new));
    let head = x.iter().zip(&y).take_while(|(p, q)| p == q).count();
    let tail = x[head..].iter().rev().zip(y[head..].iter().rev()).take_while(|(p, q)| p == q).count();
    let chars = |w: &[&[char]]| w.iter().map(|t| t.len()).sum::<usize>();
    let (mut i, mut j) = (chars(&x[..head]), chars(&y[..head]));
    let (x, y) = (&x[head..x.len() - tail], &y[head..y.len() - tail]);
    let (mut p, mut q) = (0, 0);
    for (u, v) in matches(x, y).into_iter().chain([(x.len(), y.len())]) {
        let (gone, came) = (chars(&x[p..u]), chars(&y[q..v]));
        push_edit(&old[i..i + gone], &new[j..j + came], a + i, b + j, out);
        let same = x.get(u).map_or(0, |t| t.len());
        i += gone + same;
        j += came + same;
        (p, q) = (u + 1, v + 1);
    }
}

/// The words both sides keep, as index pairs (Myers). Past `LIMIT` changes it gives none, and the whole stretch is
/// then one edit, which keeps memory bounded.
fn matches(x: &[&[char]], y: &[&[char]]) -> Vec<(usize, usize)> {
    const LIMIT: isize = 3000;
    let (n, m) = (x.len() as isize, y.len() as isize);
    let max = (n + m).min(LIMIT);
    let mut v = vec![0isize; 2 * max as usize + 2];
    let mut trace: Vec<Vec<isize>> = Vec::new();
    for d in 0..=max {
        for k in (-d..=d).step_by(2) {
            let at = |k: isize| (k + max) as usize;
            let mut i = if k == -d || (k != d && v[at(k - 1)] < v[at(k + 1)]) { v[at(k + 1)] } else { v[at(k - 1)] + 1 };
            while i < n && i - k < m && x[i as usize] == y[(i - k) as usize] {
                i += 1;
            }
            v[at(k)] = i;
            if i >= n && i - k >= m {
                return walk_back(&trace, n, m);
            }
        }
        trace.push((-d..=d).map(|k| v[(k + max) as usize]).collect());
    }
    Vec::new()
}

fn walk_back(trace: &[Vec<isize>], mut i: isize, mut j: isize) -> Vec<(usize, usize)> {
    let mut out = Vec::new();
    for d in (1..=trace.len() as isize).rev() {
        let prev = &trace[d as usize - 1];
        let at = |k: isize| prev[(k + d - 1) as usize];
        let k = i - j;
        let down = k == -d || (k != d && at(k - 1) < at(k + 1));
        let from = if down { k + 1 } else { k - 1 };
        let (pi, pj) = (at(from), at(from) - from);
        let start = if down { pi } else { pi + 1 };
        while i > start {
            i -= 1;
            j -= 1;
            out.push((i as usize, j as usize));
        }
        (i, j) = (pi, pj);
    }
    while i > 0 && j > 0 {
        i -= 1;
        j -= 1;
        out.push((i as usize, j as usize));
    }
    out.reverse();
    out
}

/// Keeps text hyperlinks on their words after a command has edited stories.
pub fn follow_text_links(before: &Doc, doc: &mut Arc<Doc>) {
    let mut moves: Vec<(u64, Option<(usize, usize)>)> = Vec::new();
    for h in &before.hyperlinks {
        let LinkSource::Text { story, start, end } = h.source else { continue };
        let (Some(old), Some(new)) = (before.stories.get(&story), doc.stories.get(&story)) else { continue };
        if Arc::ptr_eq(old, new) || !doc.hyperlinks.iter().any(|n| n.id == h.id && n.source == h.source) {
            continue;
        }
        let (old, new): (Vec<char>, Vec<char>) = (old.text().chars().collect(), new.text().chars().collect());
        if old != new {
            let to = follow_range(&old, &new, start, end);
            if to != Some((start, end)) {
                moves.push((h.id, to));
            }
        }
    }
    if moves.is_empty() {
        return;
    }
    let doc = Arc::make_mut(doc);
    for (id, to) in moves {
        match to {
            Some((a, b)) => {
                if let Some(LinkSource::Text { start, end, .. }) = doc.hyperlinks.iter_mut().find(|h| h.id == id).map(|h| &mut h.source) {
                    (*start, *end) = (a, b);
                }
            }
            None => doc.hyperlinks.retain(|h| h.id != id),
        }
    }
}

pub fn duplicate(doc: &mut Doc, id: ItemId, offset: Vec2, home: Option<Home>) -> Option<ItemId> {
    copy_item(doc, id, offset, home, &mut Vec::new())
}

/// Copies several objects at once, so frames threaded to each other give one copied thread.
pub fn duplicate_all(doc: &mut Doc, ids: &[ItemId], offset: Vec2, home: Option<Home>) -> Vec<ItemId> {
    let mut frames = Vec::new();
    let out = ids.iter().filter_map(|id| copy_item(doc, *id, offset, home, &mut frames)).collect();
    rethread(doc, &frames);
    out
}

pub(crate) fn rethread(doc: &mut Doc, frames: &[(ItemId, ItemId)]) {
    let mut by_story: BTreeMap<StoryId, Vec<(usize, ItemId)>> = BTreeMap::new();
    for (from, to) in frames {
        if let Some(sid) = doc.item(*from).and_then(|i| i.story()) {
            let ord = doc.story(sid).and_then(|s| s.frames.iter().position(|f| f == from)).unwrap_or(usize::MAX);
            by_story.entry(sid).or_default().push((ord, *to));
        }
    }
    for mut fs in by_story.into_values() {
        fs.sort();
        fs.dedup();
        if fs.len() < 2 {
            continue;
        }
        let Some(keep) = doc.item(fs[0].1).and_then(|i| i.story()) else { continue };
        for (_, f) in &fs[1..] {
            let old = doc.item(*f).and_then(|i| i.story());
            if let Some(it) = doc.item_mut(*f)
                && let ItemKind::Text(tf) = &mut it.kind
            {
                tf.story = keep;
            }
            if let Some(o) = old.filter(|o| *o != keep) {
                let orphans: Vec<ItemId> = doc.items.values().filter(|i| i.anchored_in == Some(o)).map(|i| i.id).collect();
                for x in orphans {
                    doc.remove_item(x);
                }
                doc.stories.remove(&o);
            }
        }
        if let Some(st) = doc.story_mut(keep) {
            st.frames = fs.iter().map(|f| f.1).collect();
        }
    }
}

fn copy_anchored(doc: &mut Doc, paras: &mut [Para], story: StoryId, frames: &mut Vec<(ItemId, ItemId)>) {
    for p in paras {
        for seg in p.segs.iter_mut() {
            let Seg::Inline { inline, .. } = seg else { continue };
            match inline {
                Inline::Anchored { item, .. } => {
                    if let Some(n) = copy_item(doc, *item, Vec2::ZERO, Some(Home::Anchored(story)), frames) {
                        *item = n;
                    }
                }
                Inline::Footnote { paras } => copy_anchored(doc, paras, story, frames),
                Inline::Table { table } => table.cells.iter_mut().for_each(|c| copy_anchored(doc, &mut c.paras, story, frames)),
                _ => {}
            }
        }
    }
}

fn copy_item(doc: &mut Doc, id: ItemId, offset: Vec2, home: Option<Home>, frames: &mut Vec<(ItemId, ItemId)>) -> Option<ItemId> {
    let src = doc.item(id)?.clone();
    let home = home.or_else(|| doc.home(id))?;
    let mut copy = src.clone();
    copy.id = ItemId(0);
    copy.group = None;
    copy.anchored_in = None;
    if matches!(home, Home::Spread(_) | Home::Parent(_)) {
        copy.xf = Affine::translate(offset) * copy.xf;
    }
    match &mut copy.kind {
        ItemKind::Group { children } => children.clear(),
        ItemKind::States { states, .. } => {
            for s in states.iter_mut() {
                s.items.clear();
            }
        }
        ItemKind::Text(tf) => {
            let old = tf.story;
            let new = doc.new_story("Basic Paragraph");
            let mut paras = doc.story(old).map(|s| s.paras.clone()).unwrap_or_default();
            copy_anchored(doc, &mut paras, new, frames);
            if let Some(st) = doc.story_mut(new) {
                st.paras = paras;
            }
            tf.story = new;
        }
        _ => {}
    }
    let story = copy.story();
    let nid = doc.insert_item(copy, home);
    if let Some(sid) = story
        && let Some(st) = doc.story_mut(sid)
    {
        st.frames = vec![nid];
        frames.push((id, nid));
    }
    match &src.kind {
        ItemKind::Group { children } => {
            for c in children {
                copy_item(doc, *c, offset, Some(Home::Group(nid)), frames);
            }
            doc.follow_masks(children, nid);
        }
        ItemKind::States { states, .. } => {
            for (si, s) in states.iter().enumerate() {
                for c in &s.items {
                    if let Some(cid) = copy_item(doc, *c, offset, Some(Home::Group(nid)), frames)
                        && let Some(ItemKind::States { states, .. }) = doc.item_mut(nid).map(|i| &mut i.kind)
                        && let Some(st) = states.get_mut(si)
                    {
                        st.items.push(cid);
                    }
                }
            }
        }
        _ => {}
    }
    Some(nid)
}

pub fn home_list<'a>(doc: &'a mut Doc, home: &Home) -> Option<&'a mut Vec<ItemId>> {
    match home {
        Home::Spread(si) => doc.spreads.get_mut(*si).map(|s| &mut s.items),
        Home::Parent(pi) => doc.parents.get_mut(*pi).map(|p| &mut p.items),
        Home::Group(g) => match doc.items.get_mut(g).map(Arc::make_mut).map(|i| &mut i.kind) {
            Some(ItemKind::Group { children }) => Some(children),
            _ => None,
        },
        Home::Anchored(_) => None,
    }
}

pub fn arrange(doc: &mut Doc, ids: &[ItemId], op: &str) {
    let up = matches!(op, "front" | "bringToFront" | "forward" | "bringForward");
    let step = matches!(op, "forward" | "bringForward" | "backward" | "sendBackward");
    let mut order: Vec<(usize, ItemId)> = ids
        .iter()
        .filter_map(|id| {
            let home = doc.home(*id)?;
            let list = home_list(doc, &home)?;
            Some((list.iter().position(|x| x == id)?, *id))
        })
        .collect();
    order.sort_by_key(|(i, _)| *i);
    if up == step {
        order.reverse();
    }
    let mut bounds: Vec<(Home, isize)> = Vec::new();
    for (_, id) in order {
        let Some(home) = doc.home(id) else { continue };
        let Some(list) = home_list(doc, &home) else { continue };
        let Some(i) = list.iter().position(|x| *x == id) else { continue };
        let n = list.len();
        let bound = bounds.iter().rev().find(|(h, _)| *h == home).map(|(_, b)| *b);
        let j = match (up, step) {
            (true, false) => n - 1,
            (false, false) => 0,
            (true, true) => {
                let j = if (i as isize) < bound.unwrap_or(n as isize - 1) { i + 1 } else { i };
                bounds.push((home, j as isize - 1));
                j
            }
            (false, true) => {
                let j = if (i as isize) > bound.unwrap_or(0) { i - 1 } else { i };
                bounds.push((home, j as isize + 1));
                j
            }
        };
        let it = list.remove(i);
        list.insert(j, it);
    }
}

pub fn group(doc: &mut Doc, ids: &[ItemId]) -> Result<ItemId> {
    if ids.len() < 2 {
        return Err(EngineError::new("select two or more items to group"));
    }
    let home = doc.home(ids[0]).ok_or_else(|| EngineError::new("no such item"))?;
    let layer = doc.item(ids[0]).map(|i| i.layer).unwrap_or(active_layer(doc));
    let list = home_list(doc, &home).cloned().unwrap_or_default();
    let mut ordered: Vec<ItemId> = list.iter().copied().filter(|x| ids.contains(x)).collect();
    if ordered.len() != ids.len() {
        ordered = ids.to_vec();
    }
    let top_pos = list.iter().rposition(|x| ids.contains(x)).unwrap_or(list.len());
    let gxf = Affine::IDENTITY;
    let mut g = Item::new(ItemId(0), ItemKind::Group { children: Vec::new() }, Shape::Rect { rect: Rect::ZERO }, layer);
    g.xf = gxf;
    let gid = ItemId(doc.alloc());
    g.id = gid;
    for id in &ordered {
        doc.detach_from_home(*id);
    }
    doc.items.insert(gid, Arc::new(g));
    if let Some(l) = home_list(doc, &home) {
        let at = top_pos.saturating_sub(ordered.len() - 1).min(l.len());
        l.insert(at, gid);
    }
    for id in &ordered {
        if let Some(it) = doc.item_mut(*id) {
            it.group = Some(gid);
        }
    }
    if let Some(ItemKind::Group { children }) = doc.item_mut(gid).map(|i| &mut i.kind) {
        *children = ordered;
    }
    Ok(gid)
}

pub fn ungroup(doc: &mut Doc, gid: ItemId) -> Result<Vec<ItemId>> {
    if doc.item(gid).is_some_and(|g| g.artwork().is_some()) {
        crate::artwork::release(doc, gid);
    }
    let g = doc.item(gid).cloned().ok_or_else(|| EngineError::new("no such group"))?;
    let ItemKind::Group { children } = &g.kind else { return Err(EngineError::new("the selection is not a group")) };
    let home = doc.home(gid).ok_or_else(|| EngineError::new("no such group"))?;
    let pos = home_list(doc, &home).and_then(|l| l.iter().position(|x| *x == gid)).unwrap_or(0);
    for c in children {
        if let Some(it) = doc.item_mut(*c) {
            it.xf = g.xf * it.xf;
            it.group = None;
        }
    }
    if let Some(l) = home_list(doc, &home) {
        l.retain(|x| *x != gid);
        for (k, c) in children.iter().enumerate() {
            l.insert((pos + k).min(l.len()), *c);
        }
    }
    if let Home::Group(pg) = home {
        for c in children {
            if let Some(it) = doc.item_mut(*c) {
                it.group = Some(pg);
            }
        }
    }
    doc.items.remove(&gid);
    Ok(children.clone())
}

pub fn thread(doc: &mut Doc, from: ItemId, to: ItemId) -> Result<()> {
    let a = doc.item(from).and_then(|i| i.story()).ok_or_else(|| EngineError::new("the first frame is not a text frame"))?;
    let to_item = doc.item(to).cloned().ok_or_else(|| EngineError::new("no such frame"))?;
    if let Some(b) = to_item.story() {
        if a == b {
            return Err(EngineError::new("those frames are already in the same story"));
        }
        let (bframes, bparas) = doc.story(b).map(|s| (s.frames.clone(), s.paras.clone())).unwrap_or_default();
        if bframes.first() != Some(&to) {
            return Err(EngineError::new("the second frame is in the middle of another thread"));
        }
        let nonempty = bparas.iter().any(|p| !p.plain().is_empty());
        if let Some(sa) = doc.story_mut(a) {
            let pos = sa.frames.iter().position(|f| *f == from).map(|i| i + 1).unwrap_or(sa.frames.len());
            for (k, f) in bframes.iter().enumerate() {
                sa.frames.insert(pos + k, *f);
            }
            if nonempty {
                sa.paras.extend(bparas);
            }
        }
        for f in bframes {
            if let Some(ItemKind::Text(tf)) = doc.item_mut(f).map(|i| &mut i.kind) {
                tf.story = a;
            }
        }
        doc.stories.remove(&b);
    } else {
        match &to_item.kind {
            ItemKind::Plain if to_item.shape.closed() => {}
            ItemKind::Graphic(g) if g.asset.is_none() && to_item.shape.closed() => {}
            _ => return Err(EngineError::new("the second object must be a text frame or an empty frame, not a group, a line or a frame holding a picture")),
        }
        if let Some(it) = doc.item_mut(to) {
            it.kind = ItemKind::Text(TextFrame::new(a));
        }
        if let Some(sa) = doc.story_mut(a) {
            let pos = sa.frames.iter().position(|f| *f == from).map(|i| i + 1).unwrap_or(sa.frames.len());
            sa.frames.insert(pos, to);
        }
    }
    Ok(())
}

pub fn unthread_after(doc: &mut Doc, id: ItemId) -> Result<()> {
    let sid = doc.item(id).and_then(|i| i.story()).ok_or_else(|| EngineError::new("not a text frame"))?;
    let frames = doc.story(sid).map(|s| s.frames.clone()).unwrap_or_default();
    let pos = frames.iter().position(|f| *f == id).ok_or_else(|| EngineError::new("frame not in its story"))?;
    if pos + 1 >= frames.len() {
        return Err(EngineError::new("there is no thread after this frame"));
    }
    if let Some(st) = doc.story_mut(sid) {
        st.frames.truncate(pos + 1);
    }
    for f in &frames[pos + 1..] {
        let nsid = doc.new_story("Basic Paragraph");
        if let Some(ItemKind::Text(tf)) = doc.item_mut(*f).map(|i| &mut i.kind) {
            tf.story = nsid;
        }
        if let Some(st) = doc.story_mut(nsid) {
            st.frames = vec![*f];
        }
    }
    Ok(())
}
