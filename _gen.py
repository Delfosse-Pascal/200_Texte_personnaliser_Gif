#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static site generator. Idempotent. Offline-first. French.

Outputs:
- /index.html (root hub)
- /<dir>/index.html + page-N.html for each media folder
"""
import os
import sys
import html
import json
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent

CATEGORIES = {
    'image':   {'.gif', '.jpg', '.jpeg', '.png', '.webp', '.svg', '.bmp'},
    'audio':   {'.mp3', '.ogg', '.wav', '.m4a', '.flac', '.opus'},
    'video':   {'.mp4', '.webm', '.mkv', '.mov', '.avi'},
    'model3d': {'.obj', '.fbx', '.glb', '.gltf', '.stl', '.dae'},
    'cursor':  {'.cur', '.ani'},
    'texture': {'.ktx', '.dds', '.tga'},
}
PER_PAGE = 50

# ---------- helpers ----------

def categorize(name):
    ext = os.path.splitext(name)[1].lower()
    for cat, exts in CATEGORIES.items():
        if ext in exts:
            return cat
    return None

def human_size(n):
    if n < 1024:
        return "%d o" % n
    if n < 1024 * 1024:
        return "%.1f Ko" % (n / 1024.0)
    return "%.2f Mo" % (n / (1024.0 * 1024.0))

def q(s):
    return urllib.parse.quote(s, safe='')

def esc(s):
    return html.escape(s, quote=True)

# ---------- shared HTML pieces ----------

MAIN_MENU_LINKS = [
    ("Accueil",         "https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/index.html", True),
    ("Menu Rapide",     "https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/proget/index.html", False),
    ("Aleatoire",       "https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/aliatoires/index.html", False),
    ("Mes Bannieres",   "https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Les_Bannieres_De_Pascal/index.html", False),
    ("Musique Pascal",  "https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Musique_Finale_Pascal/index.html", False),
    ("Menu Sociaux",    "https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/menusociaux/index.html", False),
    ("Mon Arts",        "https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Mes-videos-Arts/index.html", False),
    ("Video en ligne",  "https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Video_En_Ligne/index.html", False),
    ("Clips Video",     "https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/clipenligne/index.html", False),
    ("Folie De Pascal", "https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Index_De_Folie_De_Pascal/index.html", False),
    ("Illution Optique","https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Optical_Full_Life/index.htm", False),
]

SOCIAL_LINKS = [
    ("Pinterest", "https://fr.pinterest.com/pascal509/mes-tableaux-tous-genre/"),
    ("Flickr",    "https://www.flickr.com/photos/delfossepascal"),
    ("Tumblr",    "https://www.tumblr.com/lestoilesdepascal"),
    ("X",         "https://x.com/PascalDelfossee"),
    ("YouTube",   "https://www.youtube.com/c/DelfossePascal"),
]

EXTERNAL_HEAD = '''<link rel="canonical" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.png" type="image/png" onerror="this.remove()">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.ico" type="image/x-icon" onerror="this.remove()">
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/style.css" onerror="this.remove()">
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/basedusite.css" onerror="this.remove()">
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/script.js" defer onerror="this.remove()"></script>'''

# Tile shape palette varied per page
TILE_SHAPES = {
    'rounded':  'border-radius:18px;',
    'circle':   'border-radius:50%;aspect-ratio:1/1;',
    'hexagon':  'clip-path:polygon(25% 0%,75% 0%,100% 50%,75% 100%,25% 100%,0% 50%);',
    'diamond':  'clip-path:polygon(50% 0%,100% 50%,50% 100%,0% 50%);',
    'trapeze':  'clip-path:polygon(10% 0%,90% 0%,100% 100%,0% 100%);',
    'square':   'border-radius:4px;',
}

HEADER_GRADIENTS = [
    'linear-gradient(135deg,#f8d7da 0%,#c1d8c3 100%)',
    'linear-gradient(135deg,#f5e6c5 0%,#f8d7da 60%,#c1d8c3 100%)',
    'linear-gradient(120deg,#c1d8c3 0%,#fff5e6 50%,#f8d7da 100%)',
    'linear-gradient(135deg,#fff0f3 0%,#d4af37 100%)',
    'linear-gradient(135deg,#c1d8c3 0%,#f8d7da 100%)',
]

BG_MOTIFS = [
    "background-image:radial-gradient(circle at 20% 30%,rgba(248,215,218,.25) 0,transparent 40%),radial-gradient(circle at 80% 70%,rgba(193,216,195,.25) 0,transparent 40%);",
    "background-image:repeating-linear-gradient(45deg,transparent 0 28px,rgba(212,175,55,.05) 28px 30px);",
    "background-image:radial-gradient(ellipse at top,rgba(248,215,218,.18),transparent 60%),radial-gradient(ellipse at bottom,rgba(193,216,195,.18),transparent 60%);",
    "background-image:repeating-radial-gradient(circle at 10% 20%,rgba(193,216,195,.08) 0 18px,transparent 18px 40px);",
    "background-image:linear-gradient(180deg,rgba(255,245,230,.5),rgba(255,255,255,0));",
]

# ---------- CSS ----------

def common_css(page_seed=0):
    grad = HEADER_GRADIENTS[page_seed % len(HEADER_GRADIENTS)]
    bg = BG_MOTIFS[page_seed % len(BG_MOTIFS)]
    return r"""
:root{
  --bg:#fffaf7; --fg:#3a2a2a;
  --rose:#f8d7da; --sauge:#c1d8c3; --or:#d4af37; --white:#fff;
  --card-bg:#ffffff; --card-shadow:0 2px 10px rgba(0,0,0,.06);
  --link:#7a4a55;
}
html[data-theme="dark"]{
  --bg:#1c1a1c; --fg:#ece6e6;
  --rose:#7a3a44; --sauge:#3f5a45; --or:#b8932f; --white:#2a2628;
  --card-bg:#26222a; --card-shadow:0 2px 10px rgba(0,0,0,.5);
  --link:#f5c1cd;
}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{
  font-family:'Special Elite',Georgia,serif;
  background:var(--bg);color:var(--fg);
  min-height:100vh;
  """ + bg + r"""
}
a{color:var(--link)}
.page-header{
  background:""" + grad + r""";
  padding:28px 16px;text-align:center;
  border-bottom:2px solid var(--or);
  box-shadow:0 2px 6px rgba(0,0,0,.08);
}
.page-header h1{margin:0 0 6px 0;font-size:32px;color:#3a2a2a;text-shadow:0 1px 0 #fff8}
.page-header p{margin:4px 0;font-size:14px;color:#3a2a2a;opacity:.85}
html[data-theme="dark"] .page-header h1,html[data-theme="dark"] .page-header p{color:#fff}
.intro{max-width:900px;margin:18px auto;padding:14px 18px;background:var(--card-bg);border-radius:12px;box-shadow:var(--card-shadow);line-height:1.5}
.breadcrumb{max-width:900px;margin:10px auto 0;padding:0 18px;font-size:13px;opacity:.75}
.breadcrumb a{color:var(--link);text-decoration:none}
.breadcrumb a:hover{text-decoration:underline}

/* Centering triple-lock CSS layer */
body > nav.main-menu,
body > nav.social-menu,
body > header.toolbar{
  display:flex !important;
  justify-content:center !important;
  align-items:center !important;
  margin:0 auto !important;
  width:100% !important;
  float:none !important;
  position:static !important;
  box-sizing:border-box !important;
  padding:8px 12px !important;
}
body > nav.main-menu ul,
body > nav.social-menu ul{
  display:flex !important;
  justify-content:center !important;
  align-items:center !important;
  list-style:none !important;
  margin:0 auto !important;
  padding:0 !important;
  flex-wrap:wrap !important;
  gap:6px !important;
}
nav.main-menu{background:linear-gradient(90deg,var(--rose),var(--sauge));border-bottom:1px solid var(--or)}
nav.main-menu ul li a{
  display:block;padding:8px 14px;text-decoration:none;color:#2a1a1a;
  font-weight:600;font-size:14px;border-radius:8px;background:rgba(255,255,255,.55);
  transition:background .25s,transform .25s;
}
nav.main-menu ul li a:hover{background:#fff;transform:translateY(-1px)}
nav.main-menu ul li a.active{background:var(--or);color:#fff}
nav.social-menu{background:linear-gradient(90deg,var(--sauge),var(--rose));border-bottom:1px solid var(--or)}
nav.social-menu ul{gap:10px !important}
nav.social-menu ul li a{
  display:inline-flex;align-items:center;gap:6px;
  padding:6px 12px;text-decoration:none;color:#2a1a1a;
  background:rgba(255,255,255,.7);border-radius:18px;font-size:13px;
  transition:background .25s,transform .25s;
}
nav.social-menu ul li a:hover{background:#fff;transform:translateY(-1px)}
header.toolbar{background:var(--white);border-bottom:1px solid var(--or);flex-wrap:wrap !important;gap:10px !important}
header.toolbar .btn{
  font-family:inherit;font-size:14px;padding:8px 14px;border:1px solid var(--or);
  border-radius:8px;background:var(--card-bg);color:var(--fg);cursor:pointer;
  text-decoration:none;transition:transform .2s,box-shadow .2s;
}
header.toolbar .btn:hover{transform:translateY(-1px);box-shadow:0 3px 8px rgba(0,0,0,.1)}
header.toolbar #btn-music{
  background:linear-gradient(90deg,#f8d7da,#c1d8c3,#f5e6c5,#d4af37,#f8d7da);
  background-size:300% 100%;animation:musicGrad 8s linear infinite;
  color:#2a1a1a;font-weight:700;border-color:#fff;
}
@keyframes musicGrad{0%{background-position:0% 50%}100%{background-position:300% 50%}}

/* media grid */
.grid{
  display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));
  gap:14px;padding:18px;max-width:1280px;margin:0 auto;
}
.tile{
  background:var(--card-bg);box-shadow:var(--card-shadow);
  padding:8px;text-align:center;overflow:hidden;
  transition:transform .25s,box-shadow .25s;
  animation:fadeIn .3s ease both;
}
.tile:hover{transform:translateY(-3px);box-shadow:0 6px 16px rgba(0,0,0,.12)}
@keyframes fadeIn{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.tile .media-wrap{width:100%;aspect-ratio:1/1;display:flex;align-items:center;justify-content:center;overflow:hidden;background:#f7f3f0}
html[data-theme="dark"] .tile .media-wrap{background:#1f1c20}
.tile img.media-img{width:100%;height:100%;object-fit:cover;cursor:zoom-in;display:block}
.tile .meta{font-size:11px;word-break:break-all;margin-top:6px;opacity:.8;line-height:1.3}
.tile audio,.tile video{width:100%;display:block;margin-top:6px}

/* hub tiles */
.hub-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:20px;padding:24px;max-width:1100px;margin:0 auto}
.hub-tile{
  display:block;text-decoration:none;color:inherit;
  background:var(--card-bg);box-shadow:var(--card-shadow);
  padding:18px;text-align:center;overflow:hidden;
  transition:transform .25s,box-shadow .25s;position:relative;
}
.hub-tile:hover{transform:translateY(-4px);box-shadow:0 8px 20px rgba(0,0,0,.15)}
.hub-tile .thumb{width:100%;aspect-ratio:1/1;display:flex;align-items:center;justify-content:center;overflow:hidden;background:linear-gradient(135deg,var(--rose),var(--sauge));margin-bottom:10px}
.hub-tile .thumb img{width:100%;height:100%;object-fit:cover}
.hub-tile .thumb.no-img{font-family:'Special Elite',Georgia,serif;font-size:22px;color:#fff;text-shadow:0 1px 2px rgba(0,0,0,.3)}
.hub-tile h3{margin:6px 0 4px;font-size:18px}
.hub-tile p{margin:0;font-size:12px;opacity:.75}

/* pagination */
.pagination{display:flex;justify-content:center;align-items:center;gap:6px;padding:18px;flex-wrap:wrap}
.pagination a,.pagination span{
  display:inline-block;padding:6px 12px;border:1px solid var(--or);border-radius:6px;
  text-decoration:none;color:var(--fg);background:var(--card-bg);font-size:14px;
}
.pagination a:hover{background:var(--rose)}
.pagination .current{background:var(--or);color:#fff;font-weight:700;cursor:default}

/* lightbox */
#lightbox{
  position:fixed;inset:0;background:rgba(0,0,0,.92);z-index:9999;
  align-items:center;justify-content:center;flex-direction:column;
}
#lightbox img{max-width:92vw;max-height:80vh;object-fit:contain;box-shadow:0 0 30px rgba(255,255,255,.1)}
#lightbox .lb-close,#lightbox .lb-prev,#lightbox .lb-next{
  position:absolute;background:rgba(255,255,255,.1);border:1px solid #fff;
  color:#fff;font-size:32px;width:48px;height:48px;border-radius:50%;cursor:pointer;
  display:flex;align-items:center;justify-content:center;font-family:inherit;
}
#lightbox .lb-close{top:16px;right:16px}
#lightbox .lb-prev{left:16px;top:50%;transform:translateY(-50%)}
#lightbox .lb-next{right:16px;top:50%;transform:translateY(-50%)}
#lightbox #lb-caption{color:#fff;margin-top:12px;font-size:14px;padding:0 16px;text-align:center;word-break:break-all}

footer.page-footer{text-align:center;padding:24px;font-size:12px;opacity:.7}
"""

# ---------- JS ----------

def common_js(music_rel_url, images_list=None):
    images_json = json.dumps(images_list or [], ensure_ascii=False)
    return r"""
(function(){
  function setStyle(el, styles){
    if(!el) return;
    for(var k in styles) el.style.setProperty(k, styles[k], 'important');
  }

  var MUSIC_URL = """ + json.dumps(music_rel_url) + r""";
  var IMAGES = """ + images_json + r""";
  var FONTS = [
    "'Special Elite',Georgia,serif",
    "'Courier New',Courier,monospace",
    "Georgia,serif",
    "'Trebuchet MS',sans-serif",
    "Verdana,sans-serif"
  ];
  var FONT_NAMES = ['Special Elite','Courier','Georgia','Trebuchet','Verdana'];

  function applyFont(idx){
    document.body.style.setProperty('font-family', FONTS[idx], 'important');
    var btn = document.getElementById('btn-font');
    if(btn) btn.textContent = 'Police : ' + FONT_NAMES[idx];
  }
  function cycleFont(){
    var cur = 0;
    try{ cur = parseInt(localStorage.getItem('font-idx')||'0',10)||0; }catch(e){}
    cur = (cur + 1) % FONTS.length;
    try{ localStorage.setItem('font-idx', String(cur)); }catch(e){}
    applyFont(cur);
  }
  function initFont(){
    var cur = 0;
    try{ cur = parseInt(localStorage.getItem('font-idx')||'0',10)||0; }catch(e){}
    applyFont(cur);
  }

  function applyTheme(t){
    document.documentElement.setAttribute('data-theme', t);
    var btn = document.getElementById('btn-theme');
    if(btn) btn.textContent = (t === 'dark' ? 'Mode clair' : 'Mode sombre');
  }
  function toggleTheme(){
    var cur = 'light';
    try{ cur = localStorage.getItem('theme') || 'light'; }catch(e){}
    cur = (cur === 'light' ? 'dark' : 'light');
    try{ localStorage.setItem('theme', cur); }catch(e){}
    applyTheme(cur);
  }
  function initTheme(){
    var cur = 'light';
    try{ cur = localStorage.getItem('theme') || 'light'; }catch(e){}
    applyTheme(cur);
  }

  function openMusic(){
    try{
      window.open(MUSIC_URL, 'lecteurMusique', 'width=480,height=380,scrollbars=yes,resizable=yes');
    }catch(e){}
  }

  // Lightbox
  var curIdx = 0;
  function openLB(i){
    if(!IMAGES.length) return;
    curIdx = ((i % IMAGES.length) + IMAGES.length) % IMAGES.length;
    var lb = document.getElementById('lightbox');
    var img = document.getElementById('lb-img');
    var cap = document.getElementById('lb-caption');
    if(!lb||!img||!cap) return;
    img.src = IMAGES[curIdx].src;
    img.alt = IMAGES[curIdx].name;
    cap.textContent = IMAGES[curIdx].name;
    lb.style.setProperty('display','flex','important');
  }
  function closeLB(){
    var lb = document.getElementById('lightbox');
    if(lb) lb.style.setProperty('display','none','important');
  }
  function navLB(d){ openLB(curIdx + d); }

  // Single delegated click handler
  document.addEventListener('click', function(e){
    var t = e.target;
    if(!t) return;

    // toolbar buttons (id-based, robust to any parent re-render)
    var node = t;
    while(node && node !== document){
      if(node.id === 'btn-music'){ e.preventDefault(); openMusic(); return; }
      if(node.id === 'btn-font'){ e.preventDefault(); cycleFont(); return; }
      if(node.id === 'btn-theme'){ e.preventDefault(); toggleTheme(); return; }
      if(node.classList && node.classList.contains('lb-close')){ closeLB(); return; }
      if(node.classList && node.classList.contains('lb-prev')){ navLB(-1); return; }
      if(node.classList && node.classList.contains('lb-next')){ navLB(1); return; }
      if(node.classList && node.classList.contains('media-img')){
        var idx = parseInt(node.getAttribute('data-idx'),10);
        if(!isNaN(idx)) openLB(idx);
        return;
      }
      node = node.parentNode;
    }

    // close lightbox on backdrop click
    var lb = document.getElementById('lightbox');
    if(lb && e.target === lb){ closeLB(); }
  });

  document.addEventListener('keydown', function(e){
    var lb = document.getElementById('lightbox');
    if(!lb) return;
    var disp = lb.style.display;
    if(disp !== 'flex') return;
    if(e.key === 'Escape'){ closeLB(); }
    else if(e.key === 'ArrowLeft'){ navLB(-1); }
    else if(e.key === 'ArrowRight'){ navLB(1); }
  });

  function centerMenus(){
    var common = {
      'display':'flex','justify-content':'center','align-items':'center',
      'margin':'0 auto','width':'100%','float':'none','position':'static'
    };
    setStyle(document.querySelector('body > nav.main-menu'), common);
    setStyle(document.querySelector('body > nav.social-menu'), common);
    setStyle(document.querySelector('body > header.toolbar'), common);
  }

  function init(){
    initTheme();
    initFont();
    centerMenus();
  }

  if(document.readyState === 'loading'){
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
"""

# ---------- HTML building blocks ----------

def main_menu_html():
    out = ['<nav class="main-menu" style="display:flex !important;justify-content:center !important;align-items:center !important;margin:0 auto !important;width:100% !important;float:none !important;position:static !important;">']
    out.append('<ul style="display:flex !important;justify-content:center !important;align-items:center !important;margin:0 auto !important;padding:0 !important;list-style:none !important;flex-wrap:wrap !important;">')
    for label, url, active in MAIN_MENU_LINKS:
        cls = ' class="active"' if active else ''
        out.append('<li><a href="%s" target="_blank" rel="noopener"%s>%s</a></li>' % (esc(url), cls, esc(label)))
    out.append('</ul></nav>')
    return ''.join(out)

def social_menu_html():
    out = ['<nav class="social-menu" style="display:flex !important;justify-content:center !important;align-items:center !important;margin:0 auto !important;width:100% !important;float:none !important;position:static !important;">']
    out.append('<ul style="display:flex !important;justify-content:center !important;align-items:center !important;margin:0 auto !important;padding:0 !important;list-style:none !important;flex-wrap:wrap !important;">')
    for label, url in SOCIAL_LINKS:
        out.append('<li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (esc(url), esc(label)))
    out.append('</ul></nav>')
    return ''.join(out)

def toolbar_html(home_rel):
    return (
        '<header class="toolbar" style="display:flex !important;justify-content:center !important;align-items:center !important;margin:0 auto !important;width:100% !important;float:none !important;position:static !important;">'
        '<button id="btn-music" class="btn" type="button">Musique</button>'
        '<button id="btn-font" class="btn" type="button">Police : Special Elite</button>'
        '<a id="btn-home" class="btn" href="' + esc(home_rel) + '">Accueil</a>'
        '<button id="btn-theme" class="btn" type="button">Mode sombre</button>'
        '</header>'
    )

def lightbox_html():
    return (
        '<div id="lightbox" role="dialog" aria-modal="true" aria-label="Visionneuse d\'image" style="display:none">'
        '<button type="button" class="lb-close" aria-label="Fermer">&times;</button>'
        '<button type="button" class="lb-prev" aria-label="Image précédente">&lsaquo;</button>'
        '<img id="lb-img" alt="">'
        '<button type="button" class="lb-next" aria-label="Image suivante">&rsaquo;</button>'
        '<div id="lb-caption"></div>'
        '</div>'
    )

def page_head(title, css_extra=''):
    return (
        '<!DOCTYPE html>\n'
        '<html lang="fr">\n<head>\n'
        '<meta charset="UTF-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        '<title>' + esc(title) + '</title>\n'
        + EXTERNAL_HEAD + '\n'
        '<style>' + css_extra + '</style>\n'
        '</head>\n'
    )

def breadcrumb_html(items):
    """items: list of (label, href|None)"""
    parts = []
    for i, (label, href) in enumerate(items):
        if href and i < len(items) - 1:
            parts.append('<a href="%s">%s</a>' % (esc(href), esc(label)))
        else:
            parts.append('<span>%s</span>' % esc(label))
    return '<nav class="breadcrumb">' + ' &raquo; '.join(parts) + '</nav>'

def footer_html():
    return '<footer class="page-footer">Site personnel de Pascal Delfosse &mdash; généré automatiquement.</footer>'

# ---------- page renderers ----------

def render_root(collections):
    """collections: list of dicts {name, label, count, thumb_rel, page_count}"""
    css = common_css(page_seed=0)
    js = common_js(music_rel_url='./musique/index.html', images_list=[])
    head = page_head("Accueil — Site de Pascal Delfosse", css)
    body = ['<body>']
    body.append(main_menu_html())
    body.append(social_menu_html())
    body.append(toolbar_html('./index.html'))
    body.append('<div class="page-header"><h1>Bienvenue sur le site de Pascal Delfosse</h1>'
                '<p>Collections personnelles — accessibles hors ligne</p></div>')
    body.append('<section class="intro">'
                "<p>Ce site rassemble les collections personnelles de Pascal Delfosse : images animées, musiques et autres médias. "
                "Tout le contenu est consultable hors ligne directement depuis votre navigateur. "
                "Naviguez librement entre les collections grâce aux tuiles ci-dessous, ou utilisez le menu social pour découvrir les profils en ligne.</p>"
                '</section>')

    body.append('<div class="hub-grid">')
    shapes = ['rounded','hexagon','diamond','circle','trapeze','square']
    for i, c in enumerate(collections):
        shape_css = TILE_SHAPES[shapes[i % len(shapes)]]
        thumb = c.get('thumb_rel')
        if thumb:
            thumb_html = '<div class="thumb" style="%s"><img src="%s" alt="" loading="lazy"></div>' % (shape_css, esc(thumb))
        else:
            thumb_html = '<div class="thumb no-img" style="%s">%s</div>' % (shape_css, esc(c['label']))
        body.append(
            '<a class="hub-tile" href="%s">%s'
            '<h3>%s</h3><p>%d élément%s — %d page%s</p>'
            '</a>' % (
                esc(c['index_rel']), thumb_html,
                esc(c['label']),
                c['count'], 's' if c['count'] > 1 else '',
                c['page_count'], 's' if c['page_count'] > 1 else ''
            )
        )
    body.append('</div>')
    body.append(footer_html())
    body.append('<script>' + js + '</script>')
    body.append('</body></html>')
    return head + '\n'.join(body)


def render_image_page(folder_name, files_chunk, all_files_for_lb_chunk, page_num, total_pages, total_count):
    """folder_name: 'image'. files_chunk: list of {name, size, rel}.
       all_files_for_lb_chunk: same as files_chunk (lightbox limited to current page)."""
    title = "%s — page %d/%d" % (folder_name.capitalize(), page_num, total_pages)
    css = common_css(page_seed=page_num)
    images_list = [{'src': f['rel'], 'name': f['name']} for f in all_files_for_lb_chunk]
    js = common_js(music_rel_url='../musique/index.html', images_list=images_list)
    head = page_head(title, css)

    body = ['<body>']
    body.append(main_menu_html())
    body.append(social_menu_html())
    body.append(toolbar_html('../index.html'))

    body.append('<div class="page-header"><h1>Collection : %s</h1>'
                '<p>%d élément%s au total — page %d sur %d</p></div>' % (
                    esc(folder_name.capitalize()),
                    total_count, 's' if total_count > 1 else '',
                    page_num, total_pages
                ))
    body.append(breadcrumb_html([('Accueil','../index.html'), (folder_name.capitalize(), None)]))

    body.append('<section class="intro"><p>'
                "Galerie d'images animées. Cliquez sur une vignette pour ouvrir l'aperçu plein écran. "
                "Utilisez les flèches du clavier pour naviguer, et la touche Échap pour fermer."
                '</p></section>')

    # grid
    body.append('<div class="grid">')
    for idx, f in enumerate(files_chunk):
        body.append(
            '<div class="tile">'
            '<div class="media-wrap">'
            '<img class="media-img" data-idx="%d" src="%s" alt="%s" loading="lazy">'
            '</div>'
            '<div class="meta">%s<br>%s</div>'
            '</div>' % (
                idx, esc(f['rel']), esc(f['name']),
                esc(f['name']), human_size(f['size'])
            )
        )
    body.append('</div>')

    # pagination
    if total_pages > 1:
        body.append('<nav class="pagination" aria-label="Pagination">')
        # prev
        if page_num > 1:
            prev_href = 'index.html' if page_num - 1 == 1 else 'page-%d.html' % (page_num - 1)
            body.append('<a href="%s">&laquo; Précédent</a>' % esc(prev_href))
        else:
            body.append('<span class="disabled">&laquo; Précédent</span>')
        # numbers
        for p in range(1, total_pages + 1):
            if p == page_num:
                body.append('<span class="current" aria-current="page">%d</span>' % p)
            else:
                href = 'index.html' if p == 1 else 'page-%d.html' % p
                body.append('<a href="%s">%d</a>' % (esc(href), p))
        # next
        if page_num < total_pages:
            next_href = 'page-%d.html' % (page_num + 1)
            body.append('<a href="%s">Suivant &raquo;</a>' % esc(next_href))
        else:
            body.append('<span class="disabled">Suivant &raquo;</span>')
        body.append('</nav>')

    body.append(lightbox_html())
    body.append(footer_html())
    body.append('<script>' + js + '</script>')
    body.append('</body></html>')
    return head + '\n'.join(body)


def render_audio_page(folder_name, files):
    """Single page for audio. Acts as the music popup target."""
    title = "Musique"
    css = common_css(page_seed=2)
    js = common_js(music_rel_url='./index.html', images_list=[])
    head = page_head(title, css)

    body = ['<body>']
    body.append(main_menu_html())
    body.append(social_menu_html())
    body.append(toolbar_html('../index.html'))

    body.append('<div class="page-header"><h1>Lecteur Musique</h1>'
                '<p>%d piste%s disponible%s</p></div>' % (
                    len(files), 's' if len(files) > 1 else '', 's' if len(files) > 1 else ''
                ))
    body.append(breadcrumb_html([('Accueil','../index.html'), ('Musique', None)]))

    body.append('<section class="intro"><p>'
                "Lecteur musical. Chaque piste se lance individuellement et la fenêtre reste ouverte pendant que vous naviguez sur le site."
                '</p></section>')

    body.append('<div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(260px,1fr))">')
    for f in files:
        body.append(
            '<div class="tile">'
            '<div class="meta" style="font-size:13px;font-weight:600;margin-bottom:6px">%s</div>'
            '<div class="meta">%s</div>'
            '<audio controls preload="none" src="%s"></audio>'
            '</div>' % (
                esc(f['name']),
                human_size(f['size']),
                esc(f['rel'])
            )
        )
    body.append('</div>')

    body.append(footer_html())
    body.append('<script>' + js + '</script>')
    body.append('</body></html>')
    return head + '\n'.join(body)


# ---------- main ----------

def scan():
    """Return list of (subdir, [{name,size,category}, ...]) sorted by name."""
    collections = []
    for entry in sorted(os.listdir(ROOT)):
        full = ROOT / entry
        if not full.is_dir():
            continue
        if entry.startswith('.') or entry.startswith('_'):
            continue
        files = []
        for fname in sorted(os.listdir(full)):
            fp = full / fname
            if not fp.is_file():
                continue
            if fname.startswith('.'):
                continue
            cat = categorize(fname)
            if not cat:
                continue
            files.append({
                'name': fname,
                'size': fp.stat().st_size,
                'category': cat,
            })
        if files:
            cats = set(f['category'] for f in files)
            collections.append({
                'name': entry,
                'files': files,
                'categories': cats,
            })
    return collections


def write_file(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    # Idempotence: only write if content differs (preserves mtime for true no-op).
    if path.exists():
        try:
            old = path.read_text(encoding='utf-8')
            if old == content:
                return False
        except Exception:
            pass
    path.write_text(content, encoding='utf-8', newline='\n')
    return True


def main():
    cols = scan()
    print("Scanned %d collection(s)" % len(cols))

    # render root + collections
    root_collections = []
    total_pages_written = 0
    total_media = 0

    for c in cols:
        sub = ROOT / c['name']
        # dominant category
        cats = c['categories']
        if 'image' in cats:
            kind = 'image'
        elif 'audio' in cats:
            kind = 'audio'
        elif 'video' in cats:
            kind = 'video'
        elif 'cursor' in cats:
            kind = 'cursor'
        elif 'model3d' in cats:
            kind = 'model3d'
        else:
            kind = 'other'

        files = c['files']
        total_media += len(files)

        # build file entries (with relative URL for the sub-page perspective)
        # files are alongside index.html in same dir → just quote the filename
        full_files = [{
            'name': f['name'],
            'size': f['size'],
            'rel': q(f['name']),
        } for f in files]

        # find a thumb image relative to root for the root hub
        thumb_rel = None
        for f in files:
            if categorize(f['name']) == 'image':
                thumb_rel = './' + q(c['name']) + '/' + q(f['name'])
                break

        if kind == 'image':
            chunks = [full_files[i:i+PER_PAGE] for i in range(0, len(full_files), PER_PAGE)]
            page_count = len(chunks)
            for i, chunk in enumerate(chunks, start=1):
                fname = 'index.html' if i == 1 else 'page-%d.html' % i
                html_out = render_image_page(c['name'], chunk, chunk, i, page_count, len(full_files))
                write_file(sub / fname, html_out)
                total_pages_written += 1
        elif kind == 'audio':
            html_out = render_audio_page(c['name'], full_files)
            write_file(sub / 'index.html', html_out)
            page_count = 1
            total_pages_written += 1
        else:
            # generic single page (treat as image grid)
            html_out = render_image_page(c['name'], full_files, full_files, 1, 1, len(full_files))
            write_file(sub / 'index.html', html_out)
            page_count = 1
            total_pages_written += 1

        root_collections.append({
            'name': c['name'],
            'label': c['name'].capitalize(),
            'count': len(files),
            'thumb_rel': thumb_rel,
            'page_count': page_count,
            'index_rel': './' + q(c['name']) + '/index.html',
            'kind': kind,
        })

    # render root
    html_out = render_root(root_collections)
    write_file(ROOT / 'index.html', html_out)
    total_pages_written += 1

    print("Wrote %d HTML page(s), indexed %d media file(s)" % (total_pages_written, total_media))
    print("Collections: %s" % ', '.join('%s(%d)' % (c['name'], c['count']) for c in root_collections))


if __name__ == '__main__':
    main()
