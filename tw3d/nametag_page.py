"""Builds designs/nametag/preview.html: a single file anyone can open in a browser to try a name on the tag.

The page draws from the same numbers as the 3D model (tag.py, font.py, logo.py), which are embedded when
this runs. Regenerate it after changing any of them:  python -m tw3d nametag-page
"""
import importlib
import json

from . import brand, font, logo


def _polys(section):
    return [[[round(x, 3), round(y, 3)] for x, y in poly] for poly in section.to_polygons()]


def data():
    tag = importlib.import_module("designs.nametag.tag")
    mark = logo.layers(width=tag.LOGO_W, style="chunky", offset_px=tag.LOGO_OFFSET_PX)
    mark = mark.at(tag.SIDE_MARGIN, tag.TAG_H - tag.BAND_H / 2 - mark.height / 2)
    return {
        "tag": {"w": tag.TAG_W, "h": tag.TAG_H, "band": tag.BAND_H, "notch": brand.NOTCH, "boxW": tag.BOX_W, "cap": tag.LETTER_CAP,
                "readable": tag.READABLE_MM, "atCap": tag.MAX_LETTERS_AT_CAP},
        "colors": {k: brand.FILAMENTS[k] for k in ("black", "green", "white")},
        "logo": {"w": _polys(mark.w), "haze": _polys(mark.haze)},
        "font": {"height": font.SLAB_HEIGHT_PX, "spacing": font.SLAB_SPACING_PX,
                 "glyphs": {ch: {"w": w, "blocks": [list(b) for b in blocks]} for ch, (w, blocks) in font.SLAB_GLYPHS.items()},
                 "W": {"w": logo.W_WIDTH_PX, "polys": _polys(logo.w_only(scale=1.0))}},
    }


_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tech Wednesdays name tag</title>
<style>
:root { color-scheme: light; --paper: #f4f5f0; --ink: #0a0b09; --muted: #565a52; --line: #cfd2c7; --green: #34e56b; --warn: #8a4b00; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--paper); color: var(--ink); font: 16px/1.45 system-ui, -apple-system, "Segoe UI", sans-serif; }
main { max-width: 760px; margin: 0 auto; padding: 28px 18px 48px; display: flex; flex-direction: column; gap: 18px; }
h1 { font-size: 22px; margin: 0; }
h1 span { background: var(--green); padding: 0 6px; }
p { margin: 0; max-width: 62ch; }
label { font-weight: 600; display: block; margin-bottom: 6px; }
input[type=text] { width: 100%; font: inherit; font-size: 20px; padding: 10px 12px; border: 2px solid var(--ink); background: #fff; text-transform: uppercase; }
input:focus-visible, button:focus-visible { outline: 3px solid #2f5fe0; outline-offset: 2px; }
.stage { background: #9a9ea4; padding: 22px; border: 1.5px solid var(--line); }
canvas { display: block; width: 100%; height: auto; }
.facts { display: flex; flex-wrap: wrap; gap: 6px 22px; font-variant-numeric: tabular-nums; }
.facts b { font-weight: 600; }
#note { color: var(--warn); min-height: 1.45em; }
.row { display: flex; flex-wrap: wrap; gap: 10px; }
button { font: inherit; font-weight: 600; padding: 9px 14px; border: 2px solid var(--ink); background: var(--ink); color: var(--paper); cursor: pointer; }
button.quiet { background: transparent; color: var(--ink); }
code { background: #e6e8df; padding: 2px 6px; font-size: 14px; }
.small { color: var(--muted); font-size: 14px; }
</style>
</head>
<body>
<main>
  <h1><span>W</span> Name tag preview</h1>
  <p>Type a first name to see it on the Tech Wednesdays name tag. The tag is always the same size; the letters shrink to fit longer names.</p>
  <div>
    <label for="name">Name</label>
    <input id="name" type="text" value="MATT" maxlength="16" autocomplete="off" spellcheck="false">
  </div>
  <div class="stage"><canvas id="tag" width="1800" height="840" aria-label="Preview of the name tag"></canvas></div>
  <div class="facts"><span>Tag <b id="size"></b></span><span>Letters <b id="letters"></b> tall</span><span>Name <b id="width"></b> wide</span></div>
  <div id="note" role="status"></div>
  <div class="row">
    <button id="copy" type="button">Copy request</button>
    <button id="save" type="button" class="quiet">Save picture</button>
  </div>
  <p class="small">Copy request puts a line like <code>Tech Wednesdays name tag: MATT</code> on your clipboard to send to whoever is printing. To make the print file yourself, run <code id="cmd">python -m tw3d nametag MATT</code> in the repository.</p>
</main>
<script>
var D = /*DATA*/;
var canvas = document.getElementById('tag'), ctx = canvas.getContext('2d');
var input = document.getElementById('name');
var PAD = 3;                                   // mm of empty space round the tag in the picture
var S = canvas.width / (D.tag.w + 2 * PAD);    // pixels per mm
canvas.height = Math.round((D.tag.h + 2 * PAD) * S);
function X(x) { return (x + PAD) * S; }
function Y(y) { return (D.tag.h - y + PAD) * S; }           // model y runs up, canvas y runs down

function clean(raw) { return raw.toUpperCase().replace(/\s+/g, ' ').trim(); }
function glyph(ch) { return ch === 'W' ? D.font.W : D.font.glyphs[ch]; }
function fit(name) {
  var widthPx = 0;
  for (var i = 0; i < name.length; i++) widthPx += glyph(name[i]).w;
  widthPx += D.font.spacing * (name.length - 1);
  var h = Math.min(D.tag.cap, D.tag.boxW / widthPx * D.font.height);
  h = Math.floor(h * 20 + 1e-9) / 20;
  return { height: h, width: widthPx * h / D.font.height, scale: h / D.font.height };
}
function tagPath() {
  var w = D.tag.w, h = D.tag.h, n = D.tag.notch;
  var p = [[n,0],[w-n,0],[w-n,n],[w,n],[w,h-n],[w-n,h-n],[w-n,h],[n,h],[n,h-n],[0,h-n],[0,n],[n,n]];
  ctx.beginPath(); p.forEach(function (q, i) { if (i) ctx.lineTo(X(q[0]), Y(q[1])); else ctx.moveTo(X(q[0]), Y(q[1])); }); ctx.closePath();
}
function polys(list, dx, dy, s) {
  ctx.beginPath();
  list.forEach(function (poly) { poly.forEach(function (q, i) { var x = X(dx + q[0] * s), y = Y(dy + q[1] * s); if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y); }); ctx.closePath(); });
}
function raised(draw, color, lift) {            // a soft drop shadow stands in for the relief
  ctx.save(); ctx.translate(lift * S * 0.35, lift * S * 0.35); ctx.fillStyle = 'rgba(0,0,0,0.38)'; draw(); ctx.fill('evenodd'); ctx.restore();
  ctx.fillStyle = color; draw(); ctx.fill('evenodd');
}
function draw() {
  var name = clean(input.value), note = document.getElementById('note');
  var bad = name.split('').filter(function (ch) { return ch !== ' ' && !glyph(ch); });
  var missing = Array.from(new Set(bad));
  var usable = name.split('').filter(function (ch) { return ch === ' ' || glyph(ch); }).join('').replace(/\s+/g, ' ').trim();
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.save(); ctx.translate(S * 0.5, S * 0.5); ctx.fillStyle = 'rgba(0,0,0,0.25)'; tagPath(); ctx.fill(); ctx.restore();
  ctx.fillStyle = D.colors.black; tagPath(); ctx.fill();
  ctx.save(); tagPath(); ctx.clip();
  raised(function () { ctx.beginPath(); ctx.rect(X(-1), Y(D.tag.h + 1), (D.tag.w + 2) * S, (D.tag.band + 1) * S); }, D.colors.green, 0.6);
  ctx.restore();
  raised(function () { polys(D.logo.haze, 0, 0, 1); }, D.colors.white, 0.4);
  raised(function () { polys(D.logo.w, 0, 0, 1); }, D.colors.black, 0.8);
  var f = { height: 0, width: 0 };
  if (usable) {
    f = fit(usable);
    var x0 = (D.tag.w - f.width) / 2, y0 = (D.tag.h - D.tag.band - f.height) / 2, x = 0;
    raised(function () {
      ctx.beginPath(); x = 0;
      for (var i = 0; i < usable.length; i++) {
        var g = glyph(usable[i]);
        if (g.polys) {
          g.polys.forEach(function (poly) { poly.forEach(function (q, k) { var px = X(x0 + (x + q[0]) * f.scale), py = Y(y0 + q[1] * f.scale); if (k) ctx.lineTo(px, py); else ctx.moveTo(px, py); }); ctx.closePath(); });
        } else {
          g.blocks.forEach(function (b) { ctx.rect(X(x0 + (x + b[0]) * f.scale), Y(y0 + (D.font.height - b[2]) * f.scale), (b[1] - b[0]) * f.scale * S, (b[3] - b[2]) * f.scale * S); });
        }
        x += g.w + D.font.spacing;
      }
    }, D.colors.white, 1.0);
  }
  document.getElementById('size').textContent = D.tag.w + ' × ' + D.tag.h + ' mm';
  document.getElementById('letters').textContent = usable ? f.height.toFixed(2).replace(/0$/, '').replace(/\.0$/, '') + ' mm' : '–';
  document.getElementById('width').textContent = usable ? f.width.toFixed(1) + ' mm' : '–';
  document.getElementById('cmd').textContent = 'python -m tw3d nametag ' + (usable.indexOf(' ') >= 0 ? '"' + usable + '"' : (usable || 'NAME'));
  if (missing.length) note.textContent = 'No letter drawn yet for ' + missing.join(' ') + '. Use plain A to Z, a space or a hyphen.';
  else if (usable && f.height < D.tag.readable) note.textContent = 'Letters under ' + D.tag.readable + ' mm are hard to read across a room. A shorter form of the name will look better.';
  else note.textContent = '';
  return usable;
}
input.addEventListener('input', draw);
document.getElementById('copy').addEventListener('click', function () {
  var name = draw(), btn = this, text = 'Tech Wednesdays name tag: ' + name;
  if (!name) return;
  function done(ok) { btn.textContent = ok ? 'Copied' : text; setTimeout(function () { btn.textContent = 'Copy request'; }, 2200); }
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(false); }); else done(false);
});
document.getElementById('save').addEventListener('click', function () {
  var name = draw() || 'name'; var a = document.createElement('a');
  a.download = 'name-tag_' + name.toLowerCase().replace(/[^a-z0-9]+/g, '-') + '.png'; a.href = canvas.toDataURL('image/png'); a.click();
});
draw();
</script>
</body>
</html>
"""


def html():
    return _PAGE.replace("/*DATA*/", json.dumps(data(), separators=(",", ":")))
