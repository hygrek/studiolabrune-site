import json, os, sys, html, glob, shutil, hashlib
from PIL import Image, ImageOps
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'dist')
shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(os.path.join(ROOT, 'static'), OUT)
os.makedirs(os.path.join(OUT, 'img'), exist_ok=True)

def norm(p): return p.lstrip('/')
# --- Contenus (modifiables depuis Pages CMS)
PROJECTS = []
for f in glob.glob(os.path.join(ROOT, 'content/projets/*.json')):
    d = json.load(open(f, encoding='utf-8'))
    if not d.get('photos'): continue
    slug = os.path.splitext(os.path.basename(f))[0]
    photos = [norm(x) for x in d['photos'] if x]
    cover = norm(d.get('couverture') or photos[0])
    if cover not in photos: photos.insert(0, cover)
    PROJECTS.append(dict(slug=slug, titre=d.get('titre', slug), sous=d.get('sous_titre', ''), marque=d.get('marque', '') or '',
        type=d.get('type', 'Packshot créatif'), univers=d.get('univers', 'Déco & art de vivre'), texte=d.get('texte', ''),
        ordre=d.get('ordre', 999), cover=cover, imgs=photos))
PROJECTS.sort(key=lambda p: (p['ordre'], p['titre']))
ACC = json.load(open(os.path.join(ROOT, 'content/accueil.json'), encoding='utf-8'))
HERO = [(norm(h['image']), h.get('cadrage') or '50% 50%') for h in ACC['hero'] if h.get('image')]
HERO_ALTS = [h.get('description', '') for h in ACC['hero'] if h.get('image')]
SELECTION = [norm(x) for x in ACC.get('selection', []) if x]
A = {k: norm(v) for k, v in ACC.items() if isinstance(v, str) and k != 'portrait'}
STRIP = [norm(x) for x in ACC.get('bande_lucie', []) if x]

# --- Images : 2 tailles en WebP
META, NAME = {}, {}
def prep(key):
    if key in META: return
    src = os.path.join(ROOT, key)
    base = os.path.splitext(key)[0].replace('media/', '').replace('/', '-')
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
    res = {}
    for tag, L, q in (('l', 2000, 80), ('m', 800, 76)):
        c = im.copy(); c.thumbnail((L, L), Image.LANCZOS)
        c.save(os.path.join(OUT, 'img', f'{base}-{tag}.webp'), 'WEBP', quality=q, method=4)
        res[tag] = c.size
    META[key] = (res['l'], res['m']); NAME[key] = base
for p in PROJECTS:
    for k in p['imgs']: prep(k)
for k, _ in HERO: prep(k)
for k in SELECTION + STRIP + list(A.values()): prep(k)
E = html.escape
PORTRAIT_RAW = ACC.get('portrait', '')
def portrait(pre):
    p = PORTRAIT_RAW
    if p.startswith('http'): return p
    prep(norm(p)); return f'{pre}img/{NAME[norm(p)]}-m.webp'
BYIMG = {i: p for p in PROJECTS for i in p['imgs']}
UNIVERS = []
for p in PROJECTS:
    if p['univers'] not in UNIVERS: UNIVERS.append(p['univers'])
def uslug(u): return {'Déco & art de vivre':'deco','Beauté & soin':'beaute','Gourmandise':'gourmandise','Fêtes':'fetes','Papeterie & jeux':'papeterie','Mode & accessoires':'mode'}[u]
def tslug(t): return 'creatif' if 'créatif' in t else 'studio'
BRANDS = []
for p in PROJECTS:
    for m in p['marque'].split(' · '):
        if m and m not in BRANDS: BRANDS.append(m)
WORD = '<span class="wm">studio.<b>La Brune</b></span>'

def img(i, pre, size='m', cls='', alt='', eager=False, sizes='(max-width:620px) 50vw, 33vw'):
    l, m = META[i]
    w, h = (m if size == 'm' else l)
    n = NAME[i]
    return (f'<img src="{pre}img/{n}-{size}.webp" srcset="{pre}img/{n}-m.webp {m[0]}w, {pre}img/{n}-l.webp {l[0]}w" '
            f'sizes="{sizes}" width="{w}" height="{h}" alt="{E(alt)}"{" class=%s" % chr(34)+cls+chr(34) if cls else ""} '
            f'{"fetchpriority=high" if eager else "loading=lazy"} decoding="async">')

NAV = [('projets/', 'Projets'), ('prestations.html', 'Prestations'), ('a-propos.html', 'Lucie')]
def page(path, title, desc, body, active='', over=False, home=False):
    depth = path.count('/')
    pre = '../' * depth
    links = ''.join(f'<li><a href="{pre}{h}"{" aria-current=page" if active==h else ""}>{t}</a></li>' for h, t in NAV)
    doc = f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="https://studiolabrune.com/img/{NAME[HERO[0][0]]}-l.webp">
<link rel="icon" href="{pre}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fira+Sans:ital,wght@0,400;0,500;0,600;0,700;1,500;1,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{pre}assets/site.css">
</head>
<body>
{'<div id="iris" aria-hidden="true"></div>' if home else ''}<div id="flash" aria-hidden="true"></div>
<div id="vf" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
<header class="site{' over' if over else ''}"{' data-over="1"' if over else ''}>
  <div class="wrap bar">
    <a class="brand" href="{pre or './'}" aria-label="studio.La Brune, accueil"><img src="{pre}assets/logo.webp" alt="" width="44" height="44">{WORD}</a>
    <nav class="main" aria-label="Navigation principale"><ul>{links}<li><a class="btn" href="{pre}contact.html">Me contacter</a></li></ul></nav>
    <button class="burger" type="button" aria-expanded="false" aria-label="Menu"><span></span><span></span></button>
  </div>
</header>
<main>
{body}
</main>
<footer class="site">
  <div class="wrap">
    <p class="big"><img src="{pre}assets/logo.webp" alt="" width="120" height="120">{WORD}</p>
    <div class="cols">
      <ul><li><a href="{pre}projets/">Projets</a></li><li><a href="{pre}prestations.html">Prestations</a></li><li><a href="{pre}a-propos.html">Lucie</a></li><li><a href="{pre}contact.html">Contact</a></li></ul>
      <ul><li><a href="mailto:contact@studiolabrune.com">contact@studiolabrune.com</a></li><li><a href="https://www.instagram.com/studio.labrune/" target="_blank" rel="noopener">Instagram</a></li><li>Nice · Côte d'Azur</li></ul>
      <ul><li>Packshot créatif</li><li>Packshot studio</li><li>© studio.La Brune</li></ul>
    </div>
  </div>
</footer>
<script src="{pre}assets/site.js" defer></script>
</body>
</html>'''
    fp = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w').write(doc)

def contact_block(pre):
    return f'''<div class="contact">
  <div>
    <h2>Parlons de votre projet.</h2>
    <p style="opacity:.85;max-width:40ch">Contactez-moi pour donner vie à vos idées et sublimer vos produits !</p>
    <p style="margin-top:28px"><a class="mail" href="mailto:contact@studiolabrune.com">contact@studiolabrune.com</a></p>
    <div class="quick"><button class="btn sun" type="button" id="copy">Copier l'adresse</button><a class="btn line" href="https://www.instagram.com/studio.labrune/" target="_blank" rel="noopener">Instagram</a></div>
    <p class="toast" id="toast" role="status"></p>
    <p class="zone">Basée à Nice. Envoyez vos produits, ou je me déplace dans le Sud-Est.</p>
  </div>
  <form id="form" novalidate>
    <div><p style="margin:0 0 8px;font-size:.85rem">Votre besoin</p>
      <div class="chips"><label><input type="checkbox" name="type" value="Packshot créatif">Packshot créatif</label><label><input type="checkbox" name="type" value="Packshot studio">Packshot studio</label></div></div>
    <label>Nom et marque<input name="nom" autocomplete="name" required></label>
    <label>Email<input name="email" type="email" autocomplete="email" required></label>
    <label>Votre projet<textarea name="msg" placeholder="Produits, nombre de visuels, délais…"></textarea></label>
    <button class="btn sun" type="submit" style="justify-self:start">Envoyer ma demande</button>
  </form>
</div>'''

STEPS = '''<ol class="steps">
  <li><h3>Moodboard</h3><p>On fixe l'intention, les couleurs, les matières et les références.</p></li>
  <li><h3>Set design</h3><p>Stylisme, accessoires et décors construits autour du produit.</p></li>
  <li><h3>Shooting</h3><p>En lumière naturelle ou en studio, selon le produit et le récit.</p></li>
  <li><h3>Editing</h3><p>Sélection des meilleures images de la série.</p></li>
  <li><h3>Retouche</h3><p>Une retouche minime et naturelle, pour des images qui restent vraies.</p></li>
</ol>'''

def pcard(p, pre, lvl='', big=False):
    alt = p['imgs'][1] if len(p['imgs']) > 1 else p['cover']
    sz = '(max-width:900px) 100vw, 66vw' if big else '(max-width:520px) 100vw, (max-width:900px) 50vw, 33vw'
    return (f'<a class="pcard fp{" big" if big else ""}" href="{lvl}{p["slug"]}.html" data-u="{uslug(p["univers"])}" data-t="{tslug(p["type"])}" data-n="{len(p["imgs"])}">'
            f'<div class="im"><span class="n">{len(p["imgs"])} photos</span>{img(p["cover"], pre, alt=p["titre"], sizes=sz)}{img(alt, pre, cls="alt", alt="", sizes=sz)}</div>'
            f'<div class="tx"><h3>{E(p["titre"])}</h3><p>{E(p["marque"] or p["univers"])} · {E(p["type"])}</p></div></a>')

# ---------------- HOME
EXP = [
  ("2025 — aujourd'hui", 'studio.La Brune', 'Photographe produit à Nice : packshot créatif et packshot studio, de la conception à la retouche.'),
  ("2025 — aujourd'hui", 'SupPhoto Nice', 'Intervenante set design auprès des étudiants en BTS photographie.'),
  ('2022 — 2024', 'Chargée de production photo, Monaco', 'Catalogue papeterie sur set photo automatisé, cahier des charges et post-production avant mise en ligne.'),
  ('2012 — 2019', 'Veepee · Responsable de production photo', "Conception et pilotage des shootings catalogue et ambiance du site e-commerce. Direction artistique des photos créatives nature morte, de l'univers créatif à la réalisation (achat, stylisme, set design). Référente image du pôle still life : déco, maroquinerie, bijoux, art de la table, édition."),
  ('2011 — 2012', 'Veepee · Styliste photo', 'Set design et stylisme photo sur les shootings catalogue et ambiance, préparation des échantillons, contrôle qualité des images.'),
  ('2011', 'Citizen K · Karla Otto', 'Assistante styliste photo en nature morte pour le magazine Citizen K, puis assistante au bureau de presse Karla Otto.'),
  ('2007 — 2010', 'ESMOD', 'Diplôme de stylisme, spécialité accessoire.'),
]
def exp_list(items):
    return '<ul class="timeline">' + ''.join(f'<li><small>{E(d)}</small><b>{E(t)}</b><span>{E(x)}</span></li>' for d, t, x in items) + '</ul>'
def brands_strip():
    return '<ul class="brands">' + ''.join(f'<li>{E(b)}</li>' for b in BRANDS) + '</ul>'

def home():
    pre = ''
    NOP = dict(slug='', titre='', marque='', univers='')
    def selp(i): return BYIMG.get(i, NOP)
    sel = ''.join(f'<a class="fp vf" href="projets/{selp(i)["slug"] + ".html" if selp(i)["slug"] else ""}">{img(i, pre, alt=selp(i)["titre"], sizes="(max-width:620px) 50vw, 25vw")}<span class="cap"><b>{E(selp(i)["titre"])}</b>{E(selp(i)["marque"] or selp(i)["univers"])}</span></a>' for i in SELECTION)
    covers = {}
    for p in PROJECTS: covers.setdefault(p['univers'], p['cover'])
    ucount = {u: sum(1 for p in PROJECTS if p['univers'] == u) for u in UNIVERS}
    univ = ''.join(f'<a href="projets/?univers={uslug(u)}">{img(covers[u], pre, alt="", sizes="(max-width:520px) 100vw, 33vw")}<span><b>{E(u)}</b><small>{ucount[u]} projet{"s" if ucount[u]>1 else ""}</small></span></a>' for u in UNIVERS)
    n_ph = sum(len(p['imgs']) for p in PROJECTS)
    def L(i, cls, alt, eager=False):
        return img(i, pre, cls=cls, alt=alt, eager=eager, sizes='100vw').replace('-m.webp"', '-l.webp"', 1)
    def big(i, alt):
        return img(i, pre, alt=alt, sizes='(max-width:760px) 100vw, 60vw').replace('-m.webp"', '-l.webp"', 1)
    alts = HERO_ALTS
    slides = ''.join(L(i, 'L' + (' on' if k == 0 else ''), alts[k], k == 0).replace('<img ', f'<img style="object-position:{pos}" ', 1) for k, (i, pos) in enumerate(HERO))
    body = f"""<section class="hero" style="padding:0">
  {slides}
  <div class="wrap copy">
    <h1>Lumière Studio, Lumière naturelle, <i>un même regard.</i></h1>
    <p class="lede">Photographe produit à Nice. Plus de 15 ans de production photo pour des marques et des sites e-commerce, de la conception à la retouche.</p>
    <div class="ctas"><a class="btn sun" href="contact.html">Parler de votre projet</a><a class="btn line" href="projets/">Voir les projets</a></div>
  </div>
  <span class="scrollcue" aria-hidden="true"></span>
</section>

<section>
  <div class="wrap intro">
    <p class="statement">studio.La Brune réalise des visuels qui reflètent <i>l'essence de vos produits</i>, avec créativité et respect de l'identité visuelle de votre marque.</p>
    <dl class="figures">
      <div><dt>15 ans</dt><dd>de production photo, de la direction artistique au set design</dd></div>
      <div><dt>8 ans</dt><dd>chez Veepee, référente image du pôle still life</dd></div>
      <div><dt>{n_ph}</dt><dd>visuels pour {len(PROJECTS)} projets présentés ici</dd></div>
    </dl>
  </div>
</section>

<section style="padding-top:0">
  <div class="wrap">
    <div class="head"><div><h2>Sélection</h2><p class="sub">Cliquez sur une image pour découvrir la série complète.</p></div>
    <a class="btn line" href="projets/">Tous les projets</a></div>
    <div class="masonry">{sel}</div>
  </div>
</section>

<section style="padding-top:0">
  <div class="wrap">
    <div class="head"><div><h2>Deux savoir-faire</h2><p class="sub">Des images d'ambiance qui racontent votre marque, ou des packshots studio précis et cohérents pour toute une gamme.</p></div></div>
    <div class="duo">
      <a class="panel" href="projets/?type=creatif">{big(A['savoir_faire_creatif'], 'Packshot créatif : flacon de parfum sur les galets de Nice')}<div><h3>Packshot créatif</h3><p>Mise en scène, accessoires, décor et lumière pensés pour votre univers.</p></div></a>
      <a class="panel" href="projets/?type=studio">{big(A['savoir_faire_studio'], 'Packshot studio : bougeoirs rayés')}<div><h3>Packshot studio</h3><p>Une lumière maîtrisée : couleurs franches, reflets et matières précises.</p></div></a>
    </div>
  </div>
</section>

<section class="tint">
  <div class="wrap">
    <div class="head"><div><h2>Un regard forgé par l'expérience</h2><p class="sub">Avant de fonder studio.La Brune, Lucie a piloté pendant des années les shootings catalogue et ambiance d'un des leaders français du e-commerce.</p></div><a class="tlink" href="a-propos.html">Le parcours complet</a></div>
    <div class="exp">
      {exp_list(EXP[2:6])}
      <div class="brandbox"><p class="kicker">Marques photographiées</p>{brands_strip()}<p class="note">Et, en production, de nombreuses marques de déco, maroquinerie, bijoux, art de la table et édition.</p></div>
    </div>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="head"><div><h2>Univers</h2><p class="sub">Beauté, gourmandise, déco, papeterie, mode, fêtes : une diversité de produits et de thématiques.</p></div></div>
    <div class="univ">{univ}</div>
  </div>
</section>

<section class="tint">
  <div class="wrap">
    <div class="head"><div><h2>Toute la chaîne de production</h2><p class="sub">Un seul interlocuteur, de l'idée à l'image livrée.</p></div><a class="tlink" href="prestations.html">Voir les prestations</a></div>
    {STEPS}
  </div>
</section>

<section>
  <div class="wrap about">
    <div class="portrait"><img src="{portrait(pre)}" alt="Lucie, fondatrice de studio.La Brune" loading="lazy"></div>
    <div>
      <h2>Lucie, fondatrice</h2>
      <blockquote>« J'aime autant travailler la lumière naturelle, magnétique, du Sud-Est qu'explorer les subtilités de la lumière studio. »</blockquote>
      <p>Set designer, directrice artistique et responsable de production photo pendant plus de 15 ans, Lucie maîtrise aujourd'hui toute la chaîne de production en tant que photographe. Pour une photo impactante, elle privilégie une retouche minime et naturelle.</p>
      <p><a class="tlink" href="a-propos.html">Découvrir son parcours</a></p>
    </div>
  </div>
</section>

<section style="padding-top:0"><div class="wrap">{contact_block(pre)}</div></section>"""
    page('index.html', 'studio.La Brune · Photographe produit à Nice',
         'Photographe produit à Nice : packshot créatif et packshot studio. Plus de 15 ans de production photo pour des marques et des sites e-commerce.',
         body, over=True, home=True)

# ---------------- PROJECTS INDEX
def projets():
    pre = '../'
    ub = ''.join(f'<button type="button" data-u="{uslug(u)}" aria-pressed="false">{E(u)}</button>' for u in UNIVERS)
    cards = ''.join(pcard(p, pre, big=(k % 5 == 0)) for k, p in enumerate(PROJECTS))
    feat = PROJECTS[:6]
    slides = ''.join(img(p['cover'], pre, cls='L' + (' on' if k == 0 else ''), alt=p['titre'], eager=(k == 0), sizes='100vw').replace('-m.webp"', '-l.webp"', 1).replace('<img ', f'<img data-title="{E(p["titre"])}" data-href="{p["slug"]}.html" ', 1) for k, p in enumerate(feat))
    body = f"""<section class="hero phero" style="padding:0">
  {slides}
  <div class="wrap copy">
    <p class="crumb"><a href="../">Accueil</a> / Projets</p>
    <h1>Projets</h1>
    <p class="lede">{len(PROJECTS)} séries photo pour des marques et des sites e-commerce, en packshot créatif comme en packshot studio.</p>
    <a class="now" id="now" href="{feat[0]['slug']}.html"><small>À l'affiche</small><b>{E(feat[0]['titre'])}</b></a>
  </div>
</section>
<div class="fbar"><div class="wrap">
  <div class="filters" role="group" aria-label="Filtrer par type"><button type="button" data-t="all" aria-pressed="true">Tous les projets</button><button type="button" data-t="creatif" aria-pressed="false">Packshot créatif</button><button type="button" data-t="studio" aria-pressed="false">Packshot studio</button></div>
  <div class="filters" role="group" aria-label="Filtrer par univers"><button type="button" data-u="all" aria-pressed="true">Tous les univers</button>{ub}</div>
  <p class="count" id="count" role="status"></p>
</div></div>
<section style="padding-top:clamp(28px,4vw,48px)"><div class="wrap">
  <div class="pgrid">{cards}</div>
</div></section>
<section style="padding-top:0"><div class="wrap"><div class="band"><p>Un produit à mettre en valeur ?</p><a class="btn" href="../contact.html">Parler de votre projet</a></div></div></section>"""
    page('projets/index.html', 'Projets · studio.La Brune', 'Les projets photo de studio.La Brune : packshot créatif et packshot studio, beauté, gourmandise, déco, papeterie, mode, fêtes.', body, active='projets/', over=True)

# ---------------- PROJECT PAGES
def project(k):
    p = PROJECTS[k]; pre = '../'
    prv, nxt = PROJECTS[k-1], PROJECTS[(k+1) % len(PROJECTS)]
    gal = ''.join(f'<button type="button" class="fp vf" data-full="{pre}img/{NAME[i]}-l.webp">{img(i, pre, alt=p["titre"]+" — photo "+str(n+1), sizes="(max-width:620px) 50vw, 33vw")}</button>' for n, i in enumerate(p['imgs']))
    chips = ''.join(f'<li>{E(x)}</li>' for x in [p['type'], p['univers'], f'{len(p["imgs"])} photos'])
    brand = f'<p class="brandline">{E(p["marque"])}</p>' if p['marque'] else ''
    hero = img(p['cover'], pre, alt=p['titre'], eager=True, sizes='100vw').replace('-m.webp"', '-l.webp"', 1)
    body = f"""<section class="pj-hero" style="padding:0">
  {hero}
  <div class="wrap copy">
    <p class="crumb"><a href="../">Accueil</a> / <a href="./">Projets</a></p>
    {brand}<h1>{E(p['titre'])}</h1>
    <ul class="meta">{chips}</ul>
  </div>
</section>
<section><div class="wrap pj-intro">
  <h2 style="font-size:clamp(1.5rem,2.6vw,2.2rem)">{E(p['sous'])}</h2>
  <p>{E(p['texte'])}</p>
</div></section>
<section style="padding-top:0"><div class="wrap"><div class="gallery">{gal}</div></div></section>
<section style="padding-top:0"><div class="wrap">
  <div class="band" style="margin-bottom:clamp(48px,7vw,96px)"><p>Un projet dans cet esprit ?</p><a class="btn" href="../contact.html">Parler de votre projet</a></div>
  <div class="pnav">
    <a href="{prv['slug']}.html">{img(prv['cover'], pre, alt='', sizes='50vw')}<span><small>Projet précédent</small><b>{E(prv['titre'])}</b></span></a>
    <a href="{nxt['slug']}.html">{img(nxt['cover'], pre, alt='', sizes='50vw')}<span><small>Projet suivant</small><b>{E(nxt['titre'])}</b></span></a>
  </div>
</div></section>
<dialog id="lb" aria-label="Visionneuse"><div class="stage"><img alt=""></div><button class="x" type="button" aria-label="Fermer">×</button><button class="pv" type="button" aria-label="Photo précédente">‹</button><button class="nx" type="button" aria-label="Photo suivante">›</button><p class="ct"></p></dialog>"""
    title = p['titre'] + (f" · {p['marque']}" if p['marque'] else '')
    page(f'projets/{p["slug"]}.html', f'{title} · studio.La Brune', f"{p['type']} — {p['sous']}. {p['texte']}"[:155], body, active='projets/', over=True)

# ---------------- PRESTATIONS
def prestations():
    pre = ''
    body = f"""<section class="phead"><div class="wrap">
  <p class="crumb"><a href="./">Accueil</a> / Prestations</p>
  <h1>Prestations</h1>
  <p class="sub lede">De la conception à l'image livrée : toute la chaîne de production photographique, avec créativité et respect de l'identité visuelle de votre marque.</p>
</div></section>
<section style="padding-top:0"><div class="wrap offers">
  <article class="offer"><div class="im fp">{img(A['prestation_creatif'], pre, alt='Packshot créatif', sizes='(max-width:760px) 100vw, 50vw')}</div><div class="tx">
    <h2 style="font-size:clamp(1.8rem,3vw,2.6rem)">Packshot créatif</h2>
    <p class="sub">Des images d'ambiance qui racontent votre produit : mise en scène, accessoires, décor et lumière pensés pour votre univers, en intérieur comme en extérieur.</p>
    <ul><li>Moodboard et direction artistique</li><li>Stylisme photo, achat d'accessoires et set design</li><li>Lumière naturelle du Sud-Est ou lumière studio</li><li>Pour vos campagnes, réseaux sociaux, site et lancements</li></ul>
    <a class="btn" href="contact.html">Demander un devis</a></div></article>
  <article class="offer"><div class="im fp">{img(A['prestation_studio'], pre, alt='Packshot studio', sizes='(max-width:760px) 100vw, 50vw')}</div><div class="tx">
    <h2 style="font-size:clamp(1.8rem,3vw,2.6rem)">Packshot studio</h2>
    <p class="sub">Des visuels précis et cohérents pour présenter toute une gamme, avec un rendu fidèle des couleurs et des matières.</p>
    <ul><li>Lumière studio maîtrisée</li><li>Fond uni ou fond coloré, séries homogènes</li><li>Rendu fidèle des matières, reflets et couleurs</li><li>Pour vos fiches produits, catalogues et e-commerce</li></ul>
    <a class="btn" href="contact.html">Demander un devis</a></div></article>
</div></section>
<section class="tint"><div class="wrap">
  <div class="head"><div><h2>Le déroulé</h2><p class="sub">Cinq étapes, un seul interlocuteur.</p></div></div>
  {STEPS}
</div></section>
<section><div class="wrap">
  <div class="head"><div><h2>Comment ça marche</h2></div></div>
  <div class="how">
    <div><h3>Vous m'envoyez vos produits</h3><p>Vous m'envoyez vos échantillons et vos références à shooter, je m'occupe du reste. Les produits vous sont retournés après la séance.</p></div>
    <div><h3>Je me déplace</h3><p>Basée à Nice, je me déplace dans toute la région Sud-Est pour photographier vos produits sur place ou en extérieur.</p></div>
  </div>
</div></section>
<section style="padding-top:0"><div class="wrap faq">
  <h2>Questions fréquentes</h2>
  <details><summary>Quelle différence entre packshot créatif et packshot studio ?</summary><p>Le packshot studio présente le produit de façon précise et homogène, idéal pour une fiche produit ou un catalogue. Le packshot créatif le met en scène dans une ambiance qui raconte votre marque.</p></details>
  <details><summary>Quelle est votre expérience ?</summary><p>Plus de 15 ans en production photo, dont 8 ans chez Veepee comme styliste puis responsable de production photo et référente image du pôle still life (déco, maroquinerie, bijoux, art de la table, édition).</p></details>
  <details><summary>Combien de temps pour recevoir les photos ?</summary><p>Le délai dépend du nombre de visuels et du set design. Il est précisé dans le devis.</p></details>
  <details><summary>Quelle retouche ?</summary><p>Une retouche minime et naturelle, pour des images impactantes qui restent fidèles au produit.</p></details>
</div></section>
<section style="padding-top:0"><div class="wrap">{contact_block(pre)}</div></section>"""
    page('prestations.html', 'Prestations · studio.La Brune', "Packshot créatif et packshot studio à Nice : moodboard, set design, shooting, retouche. Plus de 15 ans d'expérience en production photo.", body, active='prestations.html')

def apropos():
    pre = ''
    strip = ''.join(f'<figure class="fp vf">{img(i, pre, alt="", sizes="(max-width:620px) 50vw, 25vw")}</figure>' for i in STRIP)
    body = f"""<section class="phead"><div class="wrap about">
  <div class="portrait"><img src="{portrait(pre)}" alt="Lucie, fondatrice de studio.La Brune" fetchpriority="high"></div>
  <div>
    <p class="crumb"><a href="./">Accueil</a> / Lucie</p>
    <h1>Lucie</h1>
    <blockquote>« J'aime autant travailler la lumière naturelle, magnétique, du Sud-Est qu'explorer les subtilités de la lumière studio. »</blockquote>
    <p>Je m'appelle Lucie et j'ai fondé studio.La Brune après plus de 15 ans d'expérience dans la photographie commerciale. En tant que set designer, directrice artistique et responsable de production photo, j'ai collaboré sur de nombreux shootings pour différentes marques et sites e-commerce, qu'il s'agisse de catalogues produits ou d'ambiances créatives.</p>
    <p>Aujourd'hui, je me lance en tant que photographe pour maîtriser l'intégralité de la chaîne de production et laisser libre cours à ma créativité au service des marques. Mes inspirations sont multiples, et cette appétence pour la diversité se retrouve dans les typologies et les thématiques que j'aborde.</p>
    <p>Pour une photo impactante, je privilégie une retouche minime et naturelle.</p>
  </div>
</div></section>
<section style="padding-top:0"><div class="wrap"><div class="masonry" style="columns:4 200px">{strip}</div></div></section>
<section class="tint"><div class="wrap">
  <div class="head"><div><h2>Parcours</h2><p class="sub">15 ans de production photo, de la presse au e-commerce.</p></div></div>
  <div class="exp">{exp_list(EXP)}<div class="brandbox"><p class="kicker">Marques photographiées</p>{brands_strip()}<p class="note">Domaines d'expertise : déco, art de la table, maroquinerie, bijoux, cosmétique, papeterie, édition, gourmandise.</p></div></div>
</div></section>
<section><div class="wrap"><div class="band"><p>Contactez-moi pour donner vie à vos idées.</p><a class="btn" href="contact.html">Me contacter</a></div></div></section>"""
    page('a-propos.html', 'Lucie · studio.La Brune', 'Lucie, photographe produit à Nice : 15 ans de production photo, dont 8 ans chez Veepee comme styliste et responsable de production photo.', body, active='a-propos.html')

def contact():
    body = f"""<section class="phead" style="padding-bottom:0"><div class="wrap">
  <p class="crumb"><a href="./">Accueil</a> / Contact</p>
  <h1>Contact</h1>
  <p class="sub lede">Un lancement, un catalogue, une campagne ? Décrivez votre projet, je vous réponds rapidement.</p>
</div></section>
<section style="padding-top:clamp(32px,5vw,56px)"><div class="wrap">{contact_block('')}</div></section>"""
    page('contact.html', 'Contact · studio.La Brune', 'Contactez studio.La Brune pour vos photos produit : packshot créatif ou packshot studio, à Nice et dans le Sud-Est.', body, active='')

home(); projets(); prestations(); apropos(); contact()
for k in range(len(PROJECTS)): project(k)
open(os.path.join(OUT, 'assets/favicon.svg'), 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="32" fill="#F5D1DD"/><circle cx="32" cy="32" r="24" fill="#FF1F24"/></svg>')
open(os.path.join(OUT, '_redirects'), 'w').write('/parcours /a-propos.html 301\n/portfolio /projets/ 301\n/portfolio-collections/* /projets/ 301\n/contact /contact.html 200\n')
# GitHub Pages : redirections (pas de _redirects), 404, domaine
def redirect(path, to):
    fp = os.path.join(OUT, path, 'index.html'); os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w').write(f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>studio.La Brune</title><link rel="canonical" href="https://studiolabrune.com{to}"><meta http-equiv="refresh" content="0; url={to}"><meta name="robots" content="noindex"></head><body><a href="{to}">Continuer</a></body></html>')
redirect('parcours', '/a-propos.html'); redirect('portfolio', '/projets/'); redirect('contact', '/contact.html')
page('404.html', 'Page introuvable · studio.La Brune', 'Page introuvable.', """<script>if(location.pathname.indexOf('/portfolio-collections')===0)location.replace('/projets/')</script>
<section class="phead"><div class="wrap"><h1>Page introuvable</h1><p class="sub lede">Cette page n'existe pas ou a été déplacée.</p><p style="margin-top:28px"><a class="btn" href="projets/">Voir les projets</a></p></div></section>""")
fp = os.path.join(OUT, '404.html'); html404 = open(fp).read(); open(fp, 'w').write(html404.replace('<head>', '<head>\n<base href="/">', 1))
open(os.path.join(OUT, 'CNAME'), 'w').write('studiolabrune.com\n')
open(os.path.join(OUT, '.nojekyll'), 'w').write('')
open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: https://studiolabrune.com/sitemap.xml\n')
urls = ['', 'projets/', 'prestations.html', 'a-propos.html', 'contact.html'] + [f'projets/{p["slug"]}.html' for p in PROJECTS]
open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>https://studiolabrune.com/{u}</loc></url>' for u in urls) + '</urlset>\n')
print('ok', len(urls), 'pages')
