use std::borrow::Cow;
use std::sync::Arc;

use formdesign_model::color::{Color, Gradient, Paint, Stop};
use formdesign_model::doc::{Doc, Home};
use formdesign_model::geom::{Affine, Point, Rect};
use formdesign_model::ids::{AssetId, ItemId, LayerId};
use formdesign_model::item::{Asset, Graphic, Item, ItemKind, Shape, Stroke, map_rect};
use formdesign_render::images::is_svg;
use formdesign_render::svg::PT_PER_PX;
use formdesign_render::{Op, PageScene, Renderer, SceneOpts};
use i_overlay::core::fill_rule::FillRule;
use kurbo::{BezPath, Shape as _};
use resvg::{tiny_skia, usvg};
use serde_json::{Value, json};

use crate::{EngineError, Result};

const DOC_MIME: &str = "application/vnd.formvector+json";
const SOURCE_MIME: &str = "application/vnd.formvector+svg";
const SVG_MIME: &str = "image/svg+xml";
const SLACK: f64 = 0.05;
const MAX_SHAPES: usize = 40_000;
const MAX_TILED: usize = 4_000;
const MAX_REPEATS: f64 = 200.0;
const RASTER_PPI: f64 = 300.0;
const RASTER_SIDE: f64 = 4_000.0;

enum Part {
    Group(Box<Layer>),
    Shape { path: BezPath, closed: bool, fill: Option<Paint>, even_odd: bool, stroke: Option<Stroke>, opacity: f64 },
    Picture { data: Vec<u8>, name: String, width: f64, height: f64, xf: Affine, opacity: f64, blend: String },
}

struct Layer {
    parts: Vec<Part>,
    opacity: f64,
    blend: String,
    isolate: bool,
    clip: Option<BezPath>,
    mask: Option<Vec<Part>>,
}

impl Layer {
    fn plain(parts: Vec<Part>) -> Layer {
        Layer { parts, opacity: 1.0, blend: "normal".into(), isolate: false, clip: None, mask: None }
    }

    fn clipped(parts: Vec<Part>, clip: BezPath) -> Part {
        Part::Group(Box::new(Layer { clip: Some(clip), ..Layer::plain(parts) }))
    }
}

pub struct Drawing {
    parts: Vec<Part>,
    pub width: f64,
    pub height: f64,
    pub pictures: usize,
}

fn aff(t: usvg::Transform) -> Affine {
    Affine::new([t.sx as f64, t.ky as f64, t.kx as f64, t.sy as f64, t.tx as f64, t.ty as f64])
}

fn skia(a: Affine) -> tiny_skia::Transform {
    let c = a.as_coeffs();
    tiny_skia::Transform::from_row(c[0] as f32, c[1] as f32, c[2] as f32, c[3] as f32, c[4] as f32, c[5] as f32)
}

fn bez(p: &tiny_skia::Path) -> BezPath {
    let pt = |q: tiny_skia::Point| Point::new(q.x as f64, q.y as f64);
    let mut out = BezPath::new();
    for s in p.segments() {
        match s {
            tiny_skia::PathSegment::MoveTo(a) => out.move_to(pt(a)),
            tiny_skia::PathSegment::LineTo(a) => out.line_to(pt(a)),
            tiny_skia::PathSegment::QuadTo(a, b) => out.quad_to(pt(a), pt(b)),
            tiny_skia::PathSegment::CubicTo(a, b, c) => out.curve_to(pt(a), pt(b), pt(c)),
            tiny_skia::PathSegment::Close => out.close_path(),
        }
    }
    out
}

/// The one scale of a transform that only moves, turns, mirrors and scales evenly; None when it stretches or slants.
fn even_scale(m: Affine) -> Option<f64> {
    let [a, b, c, d, _, _] = m.as_coeffs();
    let (x, y) = (a.hypot(b), c.hypot(d));
    (x > 1e-9 && (x - y).abs() <= x * 0.002 && (a * c + b * d).abs() <= x * y * 0.002).then_some((x + y) / 2.0)
}

/// The scale of a radial gradient that is still a circle about its own focus after `m`; None for any other.
fn round_scale(paint: &usvg::Paint, m: Affine) -> Option<f64> {
    let usvg::Paint::RadialGradient(g) = paint else { return None };
    let small = g.r().get() * 0.002;
    even_scale(m * aff(g.transform())).filter(|_| (g.fx() - g.cx()).hypot(g.fy() - g.cy()) <= small && g.fr().get() <= small)
}

fn color(c: usvg::Color) -> Color {
    Color::Rgb([c.red as f64 / 255.0, c.green as f64 / 255.0, c.blue as f64 / 255.0])
}

fn even_odd_as_nonzero(path: &BezPath, even_odd: bool) -> BezPath {
    if even_odd { crate::cmd::art::simplified(path, FillRule::EvenOdd) } else { path.clone() }
}

/// The stops of a gradient seen between `t0` and `t1` of its own run, restated from 0 to 1, with the pad, mirror or
/// repeat beyond its ends written out as stops.
fn window(g: &usvg::BaseGradient, t0: f64, t1: f64, opacity: f64) -> Vec<Stop> {
    let own: Vec<Stop> = g.stops().iter().map(|s| Stop { at: s.offset().get() as f64, color: color(s.color()), opacity: s.opacity().get() as f64 * opacity }).collect();
    let mut seq: Vec<Stop> = Vec::new();
    if g.spread_method() == usvg::SpreadMethod::Pad {
        seq = own;
    } else {
        let first = t0.floor().max(t1 - MAX_REPEATS);
        let mut k = first;
        while k <= t1 {
            let turned = g.spread_method() == usvg::SpreadMethod::Reflect && k.rem_euclid(2.0) >= 1.0;
            let mut run: Vec<Stop> = own.iter().map(|s| Stop { at: k + if turned { 1.0 - s.at } else { s.at }, ..s.clone() }).collect();
            if turned {
                run.reverse();
            }
            if let (Some(a), Some(b)) = (run.first().cloned(), run.last().cloned()) {
                seq.push(Stop { at: k, ..a });
                seq.extend(run);
                seq.push(Stop { at: k + 1.0, ..b });
            }
            k += 1.0;
        }
    }
    let full = Gradient { radial: false, stops: seq, angle: 0.0 };
    let span = (t1 - t0).max(1e-9);
    let at = |t: f64| full.at(t).map(|(color, opacity)| Stop { at: ((t - t0) / span).clamp(0.0, 1.0), color, opacity });
    let mut out: Vec<Stop> = Vec::new();
    out.extend(at(t0));
    out.extend(full.stops.iter().filter(|s| s.at > t0 && s.at < t1).map(|s| Stop { at: (s.at - t0) / span, ..s.clone() }));
    out.extend(at(t1));
    out
}

fn linear(g: &usvg::LinearGradient, m: Affine, b: Rect, opacity: f64) -> Paint {
    let m = m * aff(g.transform());
    let (p1, p2) = (Point::new(g.x1() as f64, g.y1() as f64), Point::new(g.x2() as f64, g.y2() as f64));
    let d = p2 - p1;
    let flat = || {
        let s = g.stops().last();
        Paint::Gradient {
            gradient: Gradient {
                radial: false,
                angle: 0.0,
                stops: s.iter().flat_map(|s| [0.0, 1.0].map(|at| Stop { at, color: color(s.color()), opacity: s.opacity().get() as f64 * opacity })).collect(),
            },
        }
    };
    if d.hypot2() < 1e-12 || m.determinant().abs() < 1e-12 {
        return flat();
    }
    let inv = m.inverse();
    let t_at = |p: Point| (inv * p - p1).dot(d) / d.hypot2();
    let o = t_at(Point::ZERO);
    let v = kurbo::Vec2::new(t_at(Point::new(1.0, 0.0)) - o, t_at(Point::new(0.0, 1.0)) - o);
    let u = v.normalize();
    let half = (b.width() * u.x.abs() + b.height() * u.y.abs()) / 2.0;
    if half < 1e-9 || !u.is_finite() {
        return flat();
    }
    let stops = window(g, t_at(b.center() - u * half), t_at(b.center() + u * half), opacity);
    Paint::Gradient { gradient: Gradient { radial: false, angle: (-u.y).atan2(u.x).to_degrees(), stops } }
}

fn blend_name(b: usvg::BlendMode) -> &'static str {
    use usvg::BlendMode as B;
    match b {
        B::Normal => "normal",
        B::Multiply => "multiply",
        B::Screen => "screen",
        B::Overlay => "overlay",
        B::Darken => "darken",
        B::Lighten => "lighten",
        B::ColorDodge => "colorDodge",
        B::ColorBurn => "colorBurn",
        B::HardLight => "hardLight",
        B::SoftLight => "softLight",
        B::Difference => "difference",
        B::Exclusion => "exclusion",
        B::Hue => "hue",
        B::Saturation => "saturation",
        B::Color => "color",
        B::Luminosity => "luminosity",
    }
}

/// Every shape of a clip path in one nonzero outline, or None when the clip holds something a path cannot say.
fn clip_outline(c: &usvg::ClipPath, m: Affine) -> Option<BezPath> {
    fn walk(g: &usvg::Group, m: Affine, out: &mut Vec<(BezPath, bool)>) -> Option<()> {
        for n in g.children() {
            match n {
                usvg::Node::Group(k) => {
                    if k.clip_path().is_some() || k.mask().is_some() || !k.filters().is_empty() {
                        return None;
                    }
                    walk(k, m * aff(k.transform()), out)?;
                }
                usvg::Node::Path(p) => {
                    if p.is_visible() && let Some(f) = p.fill() {
                        out.push((m * bez(p.data()), f.rule() == usvg::FillRule::EvenOdd));
                    }
                }
                usvg::Node::Text(t) => walk(t.flattened(), m * aff(t.flattened().transform()), out)?,
                usvg::Node::Image(_) => {}
            }
        }
        Some(())
    }
    let mut list = Vec::new();
    walk(c.root(), m * aff(c.transform()) * aff(c.root().transform()), &mut list)?;
    Some(match list.len() {
        0 => BezPath::new(),
        1 => even_odd_as_nonzero(&list[0].0, list[0].1),
        _ => crate::cmd::art::united(&list),
    })
}

struct Reader {
    shapes: usize,
    pictures: usize,
}

struct At {
    /// From the units of the node's parent to the artwork's points.
    m: Affine,
    /// From the units `usvg` states absolute boxes in, for this tree or sub-tree, to the artwork's points.
    abs: Affine,
}

impl Reader {
    fn group(&mut self, g: &usvg::Group, at: &At) -> Result<Vec<Part>> {
        let mut out = Vec::new();
        for n in g.children() {
            self.node(n, at, &mut out)?;
        }
        Ok(out)
    }

    fn node(&mut self, n: &usvg::Node, at: &At, out: &mut Vec<Part>) -> Result<()> {
        match n {
            usvg::Node::Group(g) => self.layer(n, g, at, out),
            usvg::Node::Text(t) => {
                let g = t.flattened();
                out.extend(self.group(g, &At { m: at.m * aff(g.transform()), abs: at.abs })?);
                Ok(())
            }
            usvg::Node::Path(p) => self.path(n, p, at, out),
            usvg::Node::Image(i) => self.image(i, at, out),
        }
    }

    fn layer(&mut self, n: &usvg::Node, g: &usvg::Group, at: &At, out: &mut Vec<Part>) -> Result<()> {
        let m = at.m * aff(g.transform());
        let clip = match g.clip_path() {
            None => Some(None),
            Some(c) => clip_outline(c, m).map(|p| Some((p, c.clip_path()))),
        };
        let mask_ok = g.mask().is_none_or(|k| k.kind() == usvg::MaskType::Luminance && k.mask().is_none());
        let Some(clip) = clip.filter(|_| g.filters().is_empty() && mask_ok) else { return self.raster(n, at, blend_name(g.blend_mode()), out) };
        let here = At { m, abs: at.abs };
        let parts = self.group(g, &here)?;
        if parts.is_empty() {
            return Ok(());
        }
        let mask = match g.mask() {
            Some(k) => {
                let r = k.rect();
                let frame = m * Rect::new(r.left() as f64, r.top() as f64, r.right() as f64, r.bottom() as f64).to_path(0.1);
                let inner = self.group(k.root(), &At { m: m * aff(k.root().transform()), abs: m })?;
                Some(vec![Layer::clipped(inner, frame)])
            }
            None => None,
        };
        let mut layer = Layer { parts, opacity: g.opacity().get() as f64, blend: blend_name(g.blend_mode()).into(), isolate: g.isolate() || g.blend_mode() != usvg::BlendMode::Normal, clip: None, mask };
        let mut outer = None;
        if let Some((path, next)) = clip {
            layer.clip = Some(path);
            outer = next;
        }
        if layer.clip.is_none() && layer.mask.is_none() && layer.opacity >= 0.999 && layer.blend == "normal" && !layer.isolate {
            out.extend(layer.parts);
            return Ok(());
        }
        let mut part = Part::Group(Box::new(layer));
        while let Some(c) = outer {
            let Some(path) = clip_outline(c, m) else { return self.raster(n, at, blend_name(g.blend_mode()), out) };
            part = Layer::clipped(vec![part], path);
            outer = c.clip_path();
        }
        out.push(part);
        Ok(())
    }

    fn count(&mut self) -> Result<()> {
        self.shapes += 1;
        if self.shapes > MAX_SHAPES {
            return Err(EngineError::new(format!("the drawing has more than {MAX_SHAPES} shapes: simplify it, or place it as a PDF")));
        }
        Ok(())
    }

    fn path(&mut self, n: &usvg::Node, p: &usvg::Path, at: &At, out: &mut Vec<Part>) -> Result<()> {
        if !p.is_visible() {
            return Ok(());
        }
        if [p.fill().map(|f| f.paint()), p.stroke().map(|s| s.paint())].into_iter().flatten().any(|x| matches!(x, usvg::Paint::RadialGradient(_)) && round_scale(x, at.m).is_none()) {
            return self.raster(n, at, "normal", out);
        }
        let own = bez(p.data());
        let path = at.m * own.clone();
        let ends_closed = matches!(path.elements().last(), Some(kurbo::PathEl::ClosePath));
        let mut fill_part: Vec<Part> = Vec::new();
        let mut stroke_part: Vec<Part> = Vec::new();
        let mut fill = None;
        if let Some(f) = p.fill() {
            fill = self.fill(n, f.paint(), f.opacity().get() as f64, &path, f.rule() == usvg::FillRule::EvenOdd, at, &mut fill_part)?;
        }
        let mut stroke = None;
        if let Some(s) = p.stroke() {
            let scale = even_scale(at.m).filter(|_| s.dashoffset().abs() < 1e-6 && matches!(s.paint(), usvg::Paint::Color(_) | usvg::Paint::LinearGradient(_)));
            match scale {
                Some(k) => {
                    let paint = match s.paint() {
                        usvg::Paint::LinearGradient(g) => linear(g, at.m, path.bounding_box(), 1.0),
                        usvg::Paint::Color(c) => Paint::Color { color: color(*c) },
                        _ => Paint::None,
                    };
                    stroke = Some((
                        Stroke {
                            paint,
                            weight: s.width().get() as f64 * k,
                            dash: s.dasharray().map(|d| d.iter().map(|v| *v as f64 * k).collect()).unwrap_or_default(),
                            cap: match s.linecap() {
                                usvg::LineCap::Butt => "butt",
                                usvg::LineCap::Round => "round",
                                usvg::LineCap::Square => "square",
                            }
                            .into(),
                            join: match s.linejoin() {
                                usvg::LineJoin::Round => "round",
                                usvg::LineJoin::Bevel => "bevel",
                                _ => "miter",
                            }
                            .into(),
                            miter: s.miterlimit().get() as f64,
                            ..Stroke::default()
                        },
                        s.opacity().get() as f64,
                    ));
                }
                None => {
                    let shape = at.m * outline(&own, s);
                    if let Some((paint, o)) = self.fill(n, s.paint(), s.opacity().get() as f64, &shape, false, at, &mut stroke_part)? {
                        self.count()?;
                        stroke_part.push(Part::Shape { path: shape, closed: true, fill: Some(paint), even_odd: false, stroke: None, opacity: o });
                    }
                }
            }
        }
        let even_odd = p.fill().is_some_and(|f| f.rule() == usvg::FillRule::EvenOdd);
        if let (Some((f, fo)), Some((s, so))) = (&fill, &stroke)
            && *fo >= 0.999
            && *so >= 0.999
            && ends_closed
            && p.paint_order() == usvg::PaintOrder::FillAndStroke
        {
            self.count()?;
            out.push(Part::Shape { path, closed: true, fill: Some(f.clone()), even_odd, stroke: Some(s.clone()), opacity: 1.0 });
            return Ok(());
        }
        if let Some((f, o)) = fill {
            self.count()?;
            fill_part.push(Part::Shape { path: path.clone(), closed: true, fill: Some(f), even_odd, stroke: None, opacity: o });
        }
        if let Some((s, o)) = stroke {
            self.count()?;
            stroke_part.push(Part::Shape { path, closed: ends_closed, fill: None, even_odd: false, stroke: Some(s), opacity: o });
        }
        if p.paint_order() == usvg::PaintOrder::StrokeAndFill {
            std::mem::swap(&mut fill_part, &mut stroke_part);
        }
        out.append(&mut fill_part);
        out.append(&mut stroke_part);
        Ok(())
    }

    /// The paint and opacity of `path` when one shape can carry it; otherwise the parts that draw it go to `out`.
    #[allow(clippy::too_many_arguments)]
    fn fill(&mut self, n: &usvg::Node, paint: &usvg::Paint, opacity: f64, path: &BezPath, even_odd: bool, at: &At, out: &mut Vec<Part>) -> Result<Option<(Paint, f64)>> {
        let b = path.bounding_box();
        match paint {
            usvg::Paint::Color(c) => Ok(Some((Paint::Color { color: color(*c) }, opacity))),
            usvg::Paint::LinearGradient(g) => Ok(Some((linear(g, at.m, b, 1.0), opacity))),
            usvg::Paint::RadialGradient(g) => {
                let m = at.m * aff(g.transform());
                let Some(k) = round_scale(paint, at.m) else { return Ok(None) };
                let c = m * Point::new(g.cx() as f64, g.cy() as f64);
                let r = (g.r().get() as f64 * k).max(1e-9);
                let own = b.width().max(b.height()) / 2.0;
                let mut reach = 0.0f64;
                kurbo::flatten(path.iter(), 0.05, |el| {
                    if let kurbo::PathEl::MoveTo(p) | kurbo::PathEl::LineTo(p) = el {
                        reach = reach.max(p.distance(c));
                    }
                });
                let reach = reach.max(1e-6);
                if (c - b.center()).hypot() <= own * 0.002 && (r <= own || reach <= own * 1.002) {
                    let stops = window(g, 0.0, own / r, 1.0);
                    return Ok(Some((Paint::Gradient { gradient: Gradient { radial: true, angle: 0.0, stops } }, opacity)));
                }
                let square = Rect::new(c.x - reach, c.y - reach, c.x + reach, c.y + reach);
                self.count()?;
                let ground = Part::Shape { path: square.to_path(0.1), closed: true, fill: Some(Paint::Gradient { gradient: Gradient { radial: true, angle: 0.0, stops: window(g, 0.0, reach / r, 1.0) } }), even_odd: false, stroke: None, opacity };
                out.push(Layer::clipped(vec![ground], even_odd_as_nonzero(path, even_odd)));
                Ok(None)
            }
            usvg::Paint::Pattern(p) => {
                let m = at.m * aff(p.transform());
                let r = p.rect();
                let (w, h) = (r.width() as f64, r.height() as f64);
                if m.determinant().abs() < 1e-12 {
                    return Ok(None);
                }
                let seen = m.inverse().transform_rect_bbox(b);
                let (i0, i1) = (((seen.x0 - r.x() as f64) / w).floor(), ((seen.x1 - r.x() as f64) / w).ceil());
                let (j0, j1) = (((seen.y0 - r.y() as f64) / h).floor(), ((seen.y1 - r.y() as f64) / h).ceil());
                let tiles = (i1 - i0).max(0.0) * (j1 - j0).max(0.0);
                if tiles * leaves(p.root()) as f64 > MAX_TILED as f64 {
                    self.raster(n, at, "normal", out)?;
                    return Ok(None);
                }
                let mut parts = Vec::new();
                let mut j = j0;
                while j < j1 {
                    let mut i = i0;
                    while i < i1 {
                        let t = m * Affine::translate((r.x() as f64 + i * w, r.y() as f64 + j * h));
                        let inner = self.group(p.root(), &At { m: t * aff(p.root().transform()), abs: t })?;
                        if !inner.is_empty() {
                            parts.push(Layer::clipped(inner, t * Rect::new(0.0, 0.0, w, h).to_path(0.1)));
                        }
                        i += 1.0;
                    }
                    j += 1.0;
                }
                if !parts.is_empty() {
                    out.push(Part::Group(Box::new(Layer { clip: Some(even_odd_as_nonzero(path, even_odd)), opacity, ..Layer::plain(parts) })));
                }
                Ok(None)
            }
        }
    }

    fn image(&mut self, i: &usvg::Image, at: &At, out: &mut Vec<Part>) -> Result<()> {
        if !i.is_visible() {
            return Ok(());
        }
        let (width, height) = (i.size().width() as f64, i.size().height() as f64);
        let (data, name) = match i.kind() {
            usvg::ImageKind::JPEG(d) => (d, "picture.jpg"),
            usvg::ImageKind::PNG(d) => (d, "picture.png"),
            usvg::ImageKind::GIF(d) => (d, "picture.gif"),
            usvg::ImageKind::WEBP(d) => (d, "picture.webp"),
            usvg::ImageKind::SVG(t) => {
                let m = at.m * Affine::scale_non_uniform(width / t.size().width() as f64, height / t.size().height() as f64);
                let parts = self.group(t.root(), &At { m: m * aff(t.root().transform()), abs: m })?;
                if !parts.is_empty() {
                    out.push(Layer::clipped(parts, at.m * Rect::new(0.0, 0.0, width, height).to_path(0.1)));
                }
                return Ok(());
            }
        };
        self.count()?;
        out.push(Part::Picture { data: data.as_ref().clone(), name: name.into(), width, height, xf: at.m, opacity: 1.0, blend: "normal".into() });
        Ok(())
    }

    /// A node drawn as a picture, for what shapes cannot say: filters, alpha masks, off-centre or stretched radial gradients.
    fn raster(&mut self, n: &usvg::Node, at: &At, blend: &str, out: &mut Vec<Part>) -> Result<()> {
        let Some(b) = n.abs_layer_bounding_box() else { return Ok(()) };
        let (bw, bh) = (b.width() as f64, b.height() as f64);
        let k = at.abs.as_coeffs();
        let per_unit = (k[0] * k[3] - k[1] * k[2]).abs().sqrt();
        let s = (per_unit * RASTER_PPI / 72.0).min(RASTER_SIDE / bw.max(bh)).max(1e-3);
        let (pw, ph) = ((bw * s).ceil().max(1.0), (bh * s).ceil().max(1.0));
        let Some(mut map) = tiny_skia::Pixmap::new(pw as u32, ph as u32) else { return Ok(()) };
        let place = Affine::scale_non_uniform(pw / bw, ph / bh) * Affine::translate((-b.x() as f64, -b.y() as f64)) * at.abs.inverse() * at.m;
        resvg::render_node(n, skia(place * Affine::translate((b.x() as f64, b.y() as f64))), &mut map.as_mut());
        let rgba: Vec<u8> = map.pixels().iter().flat_map(|p| { let q = p.demultiply(); [q.red(), q.green(), q.blue(), q.alpha()] }).collect();
        let Some(png) = formdesign_render::encode_png(&formdesign_render::Raster { width: pw as u32, height: ph as u32, rgba }) else { return Ok(()) };
        self.count()?;
        self.pictures += 1;
        out.push(Part::Picture { data: png, name: "effect.png".into(), width: bw, height: bh, xf: at.abs * Affine::translate((b.x() as f64, b.y() as f64)), opacity: 1.0, blend: blend.into() });
        Ok(())
    }
}

fn leaves(g: &usvg::Group) -> usize {
    g.children().iter().map(|n| match n {
        usvg::Node::Group(k) => leaves(k),
        usvg::Node::Text(t) => leaves(t.flattened()),
        _ => 1,
    }).sum::<usize>().max(1)
}

fn outline(path: &BezPath, s: &usvg::Stroke) -> BezPath {
    let style = kurbo::Stroke::new(s.width().get() as f64)
        .with_caps(match s.linecap() {
            usvg::LineCap::Butt => kurbo::Cap::Butt,
            usvg::LineCap::Round => kurbo::Cap::Round,
            usvg::LineCap::Square => kurbo::Cap::Square,
        })
        .with_join(match s.linejoin() {
            usvg::LineJoin::Round => kurbo::Join::Round,
            usvg::LineJoin::Bevel => kurbo::Join::Bevel,
            _ => kurbo::Join::Miter,
        })
        .with_miter_limit(s.miterlimit().get() as f64)
        .with_dashes(s.dashoffset() as f64, s.dasharray().map(|d| d.iter().map(|v| *v as f64).collect::<Vec<_>>()).unwrap_or_default());
    kurbo::stroke(path.iter(), &style, &kurbo::StrokeOpts::default(), 0.02)
}

/// An SVG read into shapes in points. `size` is the frame it fills; without it the drawing keeps its own size, a pixel
/// being 1/96 inch.
pub fn read_svg(renderer: &Renderer, svg: &[u8], size: Option<(f64, f64)>) -> Result<Drawing> {
    let tree = formdesign_render::svg::read(svg, renderer.fonts.shelf().database()).map_err(|e| EngineError::new(format!("cannot read this SVG: {e}")))?;
    let (tw, th) = (tree.size().width() as f64, tree.size().height() as f64);
    let (width, height) = size.unwrap_or((tw * PT_PER_PX, th * PT_PER_PX));
    if !(width.is_finite() && height.is_finite() && width > 0.0 && height > 0.0) {
        return Err(EngineError::new("the drawing needs a width and height above 0"));
    }
    let base = map_rect(Rect::new(0.0, 0.0, tw, th), Rect::new(0.0, 0.0, width, height));
    let mut r = Reader { shapes: 0, pictures: 0 };
    let parts = r.group(tree.root(), &At { m: base * aff(tree.root().transform()), abs: base })?;
    Ok(Drawing { parts, width, height, pictures: r.pictures })
}

/// The same SVG with `w` by `h` as its size, in plain numbers: a drawing editor takes those as points, and a file's own
/// pixels are three quarters of one.
pub fn in_points(svg: String, w: f64, h: f64) -> String {
    let root = fancy_regex::Regex::new(r#"<svg\b(?:[^>"']|"[^"]*"|'[^']*')*>"#).expect("a fixed pattern");
    let size = fancy_regex::Regex::new(r#"\s(?:width|height)\s*=\s*(?:"[^"]*"|'[^']*')"#).expect("a fixed pattern");
    let Some(tag) = root.find(&svg).ok().flatten().map(|m| m.range()) else { return svg };
    let own = size.replace_all(&svg[tag.clone()], "").into_owned();
    let seen = match formdesign_render::svg::size(svg.as_bytes()) {
        Ok((ow, oh)) if !own.contains("viewBox") => format!(" viewBox=\"0 0 {} {}\"", ow / PT_PER_PX, oh / PT_PER_PX),
        _ => String::new(),
    };
    format!("{}<svg width=\"{w}\" height=\"{h}\"{seen}{}{}", &svg[..tag.start], &own["<svg".len()..], &svg[tag.end..])
}

/// A frame that shows all of a placed .svg and paints nothing itself: the file's own text, its size in points and
/// where it stands on the spread. None for a cropped, painted or shaped frame, which only shapes can say.
pub fn whole_svg(doc: &Doc, id: ItemId) -> Option<(String, (f64, f64), Affine)> {
    let it = doc.item(id)?;
    let g = it.graphic()?;
    let a = doc.assets.get(&g.asset?).filter(|a| is_svg(a))?;
    let bare = matches!(it.fill, Paint::None) && (matches!(it.stroke.paint, Paint::None) || it.stroke.weight <= 0.0) && it.effects.is_empty();
    let Shape::Rect { rect } = &it.shape else { return None };
    let (w, h) = a.natural_size();
    let shown = rect.inflate(SLACK, SLACK).contains_rect(g.content.transform_rect_bbox(Rect::new(0.0, 0.0, w, h)));
    if !bare || !shown {
        return None;
    }
    Some((in_points(String::from_utf8(a.data.to_vec()).ok()?, w, h), (w, h), doc.world_xf(id) * g.content))
}

/// The document with every placed .svg among `ids` drawn out as shapes inside its frame.
pub fn drawn_out<'a>(doc: &'a Doc, renderer: &Renderer, ids: &[ItemId]) -> Result<Cow<'a, Doc>> {
    let placed: Vec<(ItemId, Asset)> = doc.walk(ids).into_iter().filter_map(|i| Some((i, doc.assets.get(&doc.item(i)?.graphic()?.asset?).filter(|a| is_svg(a))?.clone()))).collect();
    if placed.is_empty() {
        return Ok(Cow::Borrowed(doc));
    }
    let mut out = doc.clone();
    for (id, asset) in placed {
        let Some(it) = doc.item(id).cloned() else { continue };
        let content = it.graphic().map(|g| g.content).unwrap_or_default();
        let drawing = read_svg(renderer, &asset.data, Some(asset.natural_size()))?;
        let mut plain = Item::new(ItemId(0), ItemKind::Plain, it.shape.clone(), it.layer);
        plain.corner = it.corner.clone();
        plain.stroke.weight = 0.0;
        let ground = Item { fill: it.fill.clone(), ..plain.clone() };
        let edge = Item { stroke: it.stroke.clone(), ..plain.clone() };
        if let Some(x) = out.item_mut(id) {
            x.kind = ItemKind::Group { children: Vec::new() };
            x.shape = Shape::Rect { rect: Rect::ZERO };
        }
        out.insert_item(ground, Home::Group(id));
        let inside = new_group(&mut out, Home::Group(id), it.layer, Affine::IDENTITY, "");
        let mask = out.insert_item(plain, Home::Group(inside));
        if let Some(g) = out.item_mut(inside) {
            g.extra.insert("clipMask".into(), json!(mask.0));
        }
        let art = new_group(&mut out, Home::Group(inside), it.layer, content, "");
        build(&mut out, drawing.parts, art, it.layer)?;
        out.insert_item(edge, Home::Group(id));
    }
    Ok(Cow::Owned(out))
}

fn unpainted(path: Shape, layer: LayerId) -> Item {
    let mut it = Item::new(ItemId(0), ItemKind::Plain, path, layer);
    it.stroke.weight = 0.0;
    it
}

fn build(doc: &mut Doc, parts: Vec<Part>, into: ItemId, layer: LayerId) -> Result<()> {
    for p in parts {
        match p {
            Part::Shape { path, closed, fill, even_odd, stroke, opacity } => {
                let mut it = unpainted(Shape::Path { path, closed }, layer);
                it.fill = fill.unwrap_or(Paint::None);
                if let Some(s) = stroke {
                    it.stroke = s;
                }
                it.opacity = opacity;
                if even_odd {
                    it.extra.insert("fillRule".into(), json!("evenodd"));
                }
                doc.insert_item(it, Home::Group(into));
            }
            Part::Picture { data, name, width, height, xf, opacity, blend } => {
                let asset = crate::assets::make(&name, data, None, 0)?;
                let (nw, nh) = asset.natural_size();
                let id = doc.add_asset(asset);
                let mut it = Item::new(ItemId(0), ItemKind::Graphic(Graphic { asset: Some(id), content: Affine::scale_non_uniform(width / nw, height / nh), fitting: None }), Shape::Rect { rect: Rect::new(0.0, 0.0, width, height) }, layer);
                it.stroke.weight = 0.0;
                it.xf = xf;
                it.opacity = opacity;
                it.blend = blend;
                doc.insert_item(it, Home::Group(into));
            }
            Part::Group(l) => {
                let mut g = Item::new(ItemId(0), ItemKind::Group { children: Vec::new() }, Shape::Rect { rect: Rect::ZERO }, layer);
                g.opacity = l.opacity;
                g.blend = l.blend;
                if l.isolate {
                    g.extra.insert("isolate".into(), json!(true));
                }
                let gid = doc.insert_item(g, Home::Group(into));
                if let Some(path) = l.clip {
                    let m = doc.insert_item(unpainted(Shape::Path { path, closed: true }, layer), Home::Group(gid));
                    if let Some(g) = doc.item_mut(gid) {
                        g.extra.insert("clipMask".into(), json!(m.0));
                    }
                }
                if let Some(parts) = l.mask {
                    let m = doc.insert_item(Item::new(ItemId(0), ItemKind::Group { children: Vec::new() }, Shape::Rect { rect: Rect::ZERO }, layer), Home::Group(gid));
                    build(doc, parts, m, layer)?;
                    if let Some(g) = doc.item_mut(gid) {
                        g.extra.insert("opacityMask".into(), json!(m.0));
                    }
                }
                build(doc, l.parts, gid, layer)?;
            }
        }
    }
    Ok(())
}

fn source_asset(name: &str, mime: &str, text: &str) -> Asset {
    Asset { id: AssetId(0), name: name.into(), mime: mime.into(), link: None, data: Arc::new(text.as_bytes().to_vec()), pixels: None, ppi: None, page: 0, embedded: true, modified: 0 }
}

/// Fills the group `id` with a drawing: a frame child that clips it, the shapes, and what the editor opens again,
/// which is the editor's own document when it gave one and the SVG otherwise.
pub fn fill_group(doc: &mut Doc, id: ItemId, drawing: Drawing, svg: &str, source: Option<&str>) -> Result<()> {
    let it = doc.item(id).cloned().ok_or_else(|| EngineError::new("no such artwork"))?;
    let old: Vec<AssetId> = own_assets(doc, id);
    for c in it.children() {
        doc.remove_item(c);
    }
    let frame = Rect::new(0.0, 0.0, drawing.width, drawing.height);
    let mut edge = unpainted(Shape::Rect { rect: frame }, it.layer);
    edge.name = "Frame".into();
    let edge = doc.insert_item(edge, Home::Group(id));
    build(doc, drawing.parts, id, it.layer)?;
    let kept = match source {
        Some(d) => ("doc", doc.add_asset(source_asset("artwork.json", DOC_MIME, d))),
        None => ("svg", doc.add_asset(source_asset("artwork.svg", SOURCE_MIME, svg))),
    };
    if let Some(g) = doc.item_mut(id) {
        g.shape = Shape::Rect { rect: frame };
        g.extra.insert("clipMask".into(), json!(edge.0));
        g.extra.insert("artwork".into(), json!({kept.0: kept.1.0, "width": drawing.width, "height": drawing.height}));
    }
    drop_unused(doc, &old);
    Ok(())
}

pub fn source_ids(it: &Item) -> Vec<AssetId> {
    let Some(a) = it.artwork() else { return Vec::new() };
    ["doc", "svg"].iter().filter_map(|k| a.get(k).and_then(Value::as_u64)).map(AssetId).collect()
}

pub fn own_assets(doc: &Doc, id: ItemId) -> Vec<AssetId> {
    let mut out = Vec::new();
    for i in doc.walk(&[id]) {
        if let Some(it) = doc.item(i) {
            out.extend(source_ids(it));
            out.extend(it.graphic().and_then(|g| g.asset));
        }
    }
    out
}

fn used_assets(doc: &Doc) -> Vec<AssetId> {
    let mut out = Vec::new();
    for it in doc.items.values() {
        out.extend(source_ids(it));
        out.extend(it.graphic().and_then(|g| g.asset));
    }
    out
}

pub fn new_group(doc: &mut Doc, home: Home, layer: LayerId, at: Affine, name: &str) -> ItemId {
    let mut g = Item::new(ItemId(0), ItemKind::Group { children: Vec::new() }, Shape::Rect { rect: Rect::ZERO }, layer);
    g.xf = at;
    g.name = name.into();
    doc.insert_item(g, home)
}

/// Where a drawing of `w` by `h` sits inside `r`: as large as fits, centred.
pub fn contain(w: f64, h: f64, r: Rect) -> Affine {
    let k = (r.width() / w).min(r.height() / h);
    let k = if k.is_finite() && k > 0.0 { k } else { 1.0 };
    Affine::translate(r.center().to_vec2()) * Affine::scale(k) * Affine::translate((-w / 2.0, -h / 2.0))
}

/// The drawn form of one artwork as a scene the size of its frame.
fn scene_of(doc: &Doc, renderer: &Renderer, lay: &formdesign_text::layout::DocLayout, id: ItemId) -> Option<PageScene> {
    let it = doc.item(id)?;
    let f = it.shape.bbox();
    let base = Affine::translate((-f.x0, -f.y0)) * doc.world_xf(id).inverse();
    let _ = renderer;
    Some(formdesign_render::scene::items_scene(doc, lay, &it.children().into_iter().skip(1).collect::<Vec<_>>(), base, (f.width(), f.height()), &SceneOpts { printing: true, bleed: false, overprint: false }))
}

pub fn svg_of(doc: &Doc, renderer: &Renderer, lay: &formdesign_text::layout::DocLayout, id: ItemId) -> Option<String> {
    let s = scene_of(doc, renderer, lay, id)?;
    Some(crate::cmd::prod::svg_text(doc, renderer, &s.ops, s.width, s.height))
}

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Form {
    Pdf,
    Svg,
}

/// The document with each artwork as one placed vector file, for the formats that have no way to say a group's clip,
/// mask, opacity and gradients. As PDF, a placed .svg becomes one too: IDML has no element for SVG. Ids are given out in the same order each time, so two calls on one document agree.
fn as_placed(doc: &Doc, renderer: &Renderer, form: Form) -> Result<Doc> {
    let mut out = doc.clone();
    let ids: Vec<ItemId> = doc.items.values().filter(|i| i.artwork().is_some()).map(|i| i.id).collect();
    let lay = if ids.is_empty() { Default::default() } else { renderer.layout(doc) };
    if form == Form::Pdf {
        for a in out.assets.values_mut().filter(|a| is_svg(a)) {
            let Some(pdf) = renderer.images.pdf_of(a) else { continue };
            a.data = pdf;
            a.mime = "application/pdf".into();
            a.name = format!("{}.pdf", a.name.trim_end_matches(".svg"));
            a.link = None;
            a.embedded = true;
        }
    }
    for id in ids {
        let Some(scene) = scene_of(doc, renderer, &lay, id) else { continue };
        let Some(it) = doc.item(id).cloned() else { continue };
        let (w, h) = (scene.width, scene.height);
        let asset = match form {
            Form::Svg => {
                let mut a = source_asset("artwork.svg", SVG_MIME, &crate::cmd::prod::svg_text(doc, renderer, &scene.ops, w, h));
                a.pixels = Some((w.ceil().max(1.0) as u32, h.ceil().max(1.0) as u32));
                a
            }
            Form::Pdf => {
                let bytes = formdesign_render::pdf::export(&[scene], doc, &renderer.images, &Default::default()).map_err(|e| EngineError::new(format!("artwork: {e}")))?;
                crate::assets::make("artwork.pdf", bytes, None, 0)?
            }
        };
        let (nw, nh) = asset.natural_size();
        let aid = out.add_asset(asset);
        for c in it.children() {
            out.remove_item(c);
        }
        let f = it.shape.bbox();
        if let Some(x) = out.item_mut(id) {
            x.kind = ItemKind::Graphic(Graphic { asset: Some(aid), content: Affine::translate((f.x0, f.y0)) * Affine::scale_non_uniform(w / nw, h / nh), fitting: None });
            x.extra.remove("artwork");
            x.extra.remove("clipMask");
            x.stroke.weight = 0.0;
        }
        for a in source_ids(&it) {
            out.assets.remove(&a);
        }
    }
    Ok(out)
}

/// What the drawing operations cover, strokes included and clips respected, so a converted object is not cut at its
/// frame and a cropped one is no larger than what shows.
pub fn extent(ops: &[Op]) -> Option<Rect> {
    let mut out: Option<Rect> = None;
    let mut open: Vec<Option<Rect>> = Vec::new();
    for op in ops {
        let r = match op {
            Op::PushClip(path) => {
                let b = path.bounding_box();
                open.push(Some(open.iter().rev().find_map(|x| *x).map_or(b, |a| a.intersect(b))));
                continue;
            }
            Op::PushOpacity(_) | Op::PushMask(_) | Op::PushBlend(_) => {
                open.push(None);
                continue;
            }
            Op::Pop => {
                open.pop();
                continue;
            }
            Op::Fill { path, .. } if !path.elements().is_empty() => path.bounding_box(),
            Op::Stroke { path, style, .. } if !path.elements().is_empty() => path.bounding_box().inflate(style.width / 2.0, style.width / 2.0),
            Op::Image { xf, w, h, .. } => xf.transform_rect_bbox(Rect::new(0.0, 0.0, *w, *h)),
            _ => continue,
        };
        let r = match open.iter().rev().find_map(|x| *x) {
            Some(clip) if clip.is_zero_area() || !clip.overlaps(r) => continue,
            Some(clip) => r.intersect(clip),
            None => r,
        };
        if r.is_finite() {
            out = Some(out.map_or(r, |a| a.union(r)));
        }
    }
    out
}

pub fn placed_copy<'a>(doc: &'a Doc, renderer: &Renderer, form: Form) -> Result<Cow<'a, Doc>> {
    let any = doc.items.values().any(|i| i.artwork().is_some()) || (form == Form::Pdf && doc.assets.values().any(is_svg));
    if any { as_placed(doc, renderer, form).map(Cow::Owned) } else { Ok(Cow::Borrowed(doc)) }
}

pub fn point_source(it: &mut Item, from: AssetId, to: AssetId) {
    let Some(Value::Object(a)) = it.extra.get_mut("artwork") else { return };
    for k in ["doc", "svg"] {
        if a.get(k).and_then(Value::as_u64) == Some(from.0) {
            a.insert(k.into(), json!(to.0));
        }
    }
}

/// Leaves a plain group of the drawn shapes: the frame, the editor's document and the mark go.
pub fn release(doc: &mut Doc, id: ItemId) {
    let Some(it) = doc.item(id).cloned() else { return };
    let edge = it.extra.get("clipMask").and_then(Value::as_u64).map(ItemId);
    if let Some(g) = doc.item_mut(id) {
        g.extra.remove("artwork");
        g.extra.remove("clipMask");
        g.shape = Shape::Rect { rect: Rect::ZERO };
    }
    if let Some(e) = edge {
        doc.remove_item(e);
    }
    drop_unused(doc, &source_ids(&it));
}

/// Turns the frame `id` into an empty group in its own place in the document, standing at `at` in spread coordinates.
pub fn take_over(doc: &mut Doc, id: ItemId, at: Affine) -> Result<()> {
    let it = doc.item(id).cloned().ok_or_else(|| EngineError::new(format!("no object with id {id}")))?;
    if matches!(it.kind, ItemKind::Group { .. } | ItemKind::States { .. }) {
        return Err(EngineError::new("a group has no frame to take over"));
    }
    crate::cmd::art::drop_text(doc, id);
    let parent = it.group.map(|g| doc.world_xf(g)).unwrap_or(Affine::IDENTITY);
    let mut g = Item::new(id, ItemKind::Group { children: Vec::new() }, Shape::Rect { rect: Rect::ZERO }, it.layer);
    g.xf = parent.inverse() * at;
    g.name = it.name;
    g.label = it.label;
    g.alt_text = it.alt_text;
    g.wrap = it.wrap;
    g.group = it.group;
    g.anchored_in = it.anchored_in;
    g.opacity = it.opacity;
    g.blend = it.blend;
    doc.items.insert(id, Arc::new(g));
    Ok(())
}

/// Takes out those of `were` that nothing in the document shows any more.
pub fn drop_unused(doc: &mut Doc, were: &[AssetId]) {
    let used = used_assets(doc);
    for a in were {
        if !used.contains(a) {
            doc.assets.remove(a);
        }
    }
}
