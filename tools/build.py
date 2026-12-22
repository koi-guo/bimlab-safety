"""Builds index.html and publications.html from the files in content/.

Editors never touch this file: content is edited in Pages CMS (or directly in
content/*.json) and GitHub Actions runs this script after every save.
Traditional Chinese is generated from Simplified Chinese automatically.
"""
import glob, hashlib, html, json, os, re, sys
from datetime import date
from opencc import OpenCC

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
_cc = OpenCC("s2hk")

# ---------------------------------------------------------------- helpers
def TC(x): return _cc.convert(x or "")

def E(x):
    """Escape editor text; keep line breaks and **bold**."""
    s = html.escape(str(x or "").strip(), quote=True)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s).replace("\n", "<br>")

def T(zh, en, tag="span"):
    """Raw HTML in three languages (template text)."""
    return f'<{tag} class="zh">{zh}</{tag}><{tag} class="tc">{TC(zh)}</{tag}><{tag} class="en">{en}</{tag}>'

def F(d, key):
    """An editor field pair key_zh / key_en; one missing language falls back to the other."""
    zh, en = d.get(key + "_zh") or "", d.get(key + "_en") or ""
    return T(E(zh or en), E(en or zh))

def Z(d): return T(E(d.get("zh") or d.get("en")), E(d.get("en") or d.get("zh")))

def asset(p):
    """Normalise a media path to a site-relative one."""
    p = (p or "").strip()
    if isinstance(p, str) and re.match(r"https?://", p): return html.escape(p, quote=True)
    p = re.sub(r"^/?(bimlab-safety/)?", "", p)
    return html.escape(p, quote=True)

def url(u):
    """Only allow ordinary links."""
    u = (u or "").strip()
    if re.match(r"^(https?://|mailto:|#|[\w./-]+\.html)", u): return html.escape(u, quote=True)
    if re.match(r"^[\w-]+(\.[\w-]+)+(/|$)", u): return html.escape("https://" + u, quote=True)
    return ""

def ext(u): return ' target="_blank" rel="noopener"' if u.startswith("http") else ""

def num(x, default=None):
    try: return int(float(x))
    except (TypeError, ValueError): return default

def load(path):
    with open(path, encoding="utf-8") as f:
        try: return json.load(f)
        except json.JSONDecodeError as e: sys.exit(f"{path} is not valid JSON: {e}")

def one(name): return load(f"content/{name}.json")

def many(name):
    out = []
    for p in sorted(glob.glob(f"content/{name}/*.json")):
        d = load(p); d["id"] = os.path.splitext(os.path.basename(p))[0]
        if not d.get("hidden"): out.append(d)
    return out

def by_order(items):
    """Blank order = newest additions first, then by number."""
    new = sorted([d for d in items if num(d.get("order")) is None], key=lambda d: d["id"], reverse=True)
    return new + sorted([d for d in items if num(d.get("order")) is not None], key=lambda d: (num(d["order"]), d["id"]))

def video(path, poster="", auto=True, controls=False):
    src = asset(path); name = os.path.splitext(os.path.basename(path))[0]
    ps = asset(poster) or (f"assets/poster/{name}.jpg" if os.path.exists(f"assets/poster/{name}.jpg") else "")
    a = "muted loop playsinline data-auto" if auto else "playsinline"
    pre = "none" if ps else "metadata"
    return (f'<video {a} preload="{pre}"{" controls" if controls else ""}' + (f' poster="{ps}"' if ps else "")
            + f'><source src="{src}{"" if ps else "#t=0.1"}" type="video/mp4"></video>')

def media(d, cls="thumb"):
    if d.get("video"): return video(d["video"], d.get("poster"))
    if d.get("image"): return f'<img class="{cls}" src="{asset(d["image"])}" alt="" loading="lazy">'
    return ""

# ---------------------------------------------------------------- content
S, FLAG, LIFT = one("settings"), one("flagship"), one("lifting")
DIRS = one("directions")["items"]
PAPERS, PATENTS, FIGS = many("papers"), by_order(many("patents")), by_order(many("figures"))
PROJECTS, NEWS, VIDEOS = by_order(many("projects")), sorted(by_order(many("news")), key=lambda d: str(d.get("date") or ""), reverse=True), by_order(many("videos"))
AWARDS = sorted(by_order(many("awards")), key=lambda d: -num(d.get("year"), 0))
MEDIA = sorted(many("media"), key=lambda d: str(d.get("date") or ""), reverse=True)
PEOPLE = many("people")
GRANTED = [p for p in PATENTS if p.get("granted")]
VER = hashlib.md5(b"".join(open(f"assets/{f}", "rb").read() for f in ("site.css", "site.js", "motion.js"))).hexdigest()[:8]

HEAD = """<!DOCTYPE html>
<html lang="zh-Hans">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="HKUST BIM Lab – AI, robotics and digital twins for construction and building safety. 香港科技大学 BIM Lab 智能建造安全研究。">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Mulish:wght@400;600;700;800&family=Noto+Sans+SC:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/site.css?v={ver}">
<script>try{{if(!matchMedia('(prefers-reduced-motion: reduce)').matches){{document.documentElement.classList.add('motion');setTimeout(function(){{document.documentElement.classList.add('motion-safe')}},4000)}}}}catch(e){{}}</script>
</head>
<body class="lang-zh">
<div class="topbar"><div class="wrap">
  <span>{dept}</span>
  <span class="lang"><button data-l="zh">简体</button>|<button data-l="tc">繁體</button>|<button data-l="en">English</button></span>
</div></div>
<header class="site"><div class="wrap">
  <a class="logos" href="index.html" aria-label="HKUST BIM Lab">
    <img class="ust" src="assets/img/hkust_logo.png" alt="The Hong Kong University of Science and Technology">
    <span class="sep"></span>
    <img class="bim" src="assets/img/bimlab_logo.png" alt="HKUST BIM Lab">
  </a>
  <button class="menu-btn" aria-label="Menu">☰</button>
  <nav class="main">{nav}</nav>
</div></header>
"""

NAV = [("index.html#flagship", "旗舰研究", "Flagship"), ("index.html#research", "研究方向", "Research"),
       ("index.html#videos", "演示视频", "Demos"), ("index.html#projects", "项目", "Projects"),
       ("index.html#awards", "荣誉与媒体", "Awards & Media"), ("publications.html", "论文与专利", "Publications"),
       ("index.html#team", "团队", "Team")]

def header(title):
    nav = "".join(f'<a href="{h}">{T(z, e)}</a>' for h, z, e in NAV)
    dept = T("香港科技大学 土木及环境工程学系 · BIM Lab", "Dept. of Civil and Environmental Engineering, HKUST · BIM Lab")
    return HEAD.format(title=title, nav=nav, dept=dept, ver=VER)

def footer():
    mails = "<br>".join(f'<a href="mailto:{html.escape(c["email"].strip(), quote=True)}">{E(c["email"])}</a>' for c in S.get("contacts") or [] if c.get("email"))
    return f"""
<footer><div class="wrap">
  <div class="cols">
    <div>
      <div class="logos-f"><img src="assets/img/hkust_logo.png" alt="The Hong Kong University of Science and Technology"><img src="assets/img/bimlab_logo.png" alt="BIM Lab"></div>
      <p>{F(S, "about")}</p>
    </div>
    <div>
      <h4>{T("联系我们", "Contact")}</h4>
      <p>{F(S, "address")}</p><p>{mails}</p>
    </div>
    <div>
      <h4>{T("合作伙伴", "Partners")}</h4>
      <p>{F(S, "partners")}</p>
    </div>
  </div>
  <div class="fine">{T("论文配图版权归原出版社或作者所有，图下注明出处 DOI，仅用于学术展示。照片与视频由 BIM Lab 提供。",
       "Paper figures remain the copyright of their publishers or authors and are shown for academic purposes with their DOI. Photos and videos courtesy of HKUST BIM Lab.")}
  © {date.today().year} HKUST BIM Lab</div>
</div></footer>
<script src="assets/site.js?v={VER}"></script>
<script src="assets/motion.js?v={VER}"></script>
</body></html>"""

# ---------------------------------------------------------------- home page
def hero():
    stats = [(str(len(PAPERS)), T("篇安全相关论文", "safety-related papers")),
             (str(len(PATENTS)), T(f"项专利族（{len(GRANTED)} 项已授权）", f"patent families ({len(GRANTED)} granted)"))]
    stats += [(E(s.get("number")), F(s, "label")) for s in S.get("stats") or []]
    sh = "".join(f'<div class="stat"><b>{n}</b><span>{l}</span></div>' for n, l in stats)
    hv = S["hero_video"]; name = os.path.splitext(os.path.basename(hv))[0]
    return f"""
<section class="hero" id="top" style="padding:0">
  <div class="hero-panel" aria-hidden="true"></div>
  <video autoplay muted loop playsinline poster="assets/poster/{name}.jpg"><source src="{asset(hv)}" type="video/mp4"></video>
  <div class="wrap">
    <div class="eyebrow">{T("HKUST BIM Lab · 建造与建筑安全", "HKUST BIM Lab · Construction &amp; Building Safety")}</div>
    <h1>{F(S, "hero_title")}</h1>
    <p class="lead">{F(S, "hero_text")}</p>
    <div class="ctas">
      <a class="btn primary" href="#videos">▶ {T("观看演示", "Watch the demos")}</a>
      <a class="btn ghost" href="publications.html">{T("论文与专利", "Publications &amp; patents")}</a>
    </div>
  </div>
  <a class="more-detail" href="#news"><span>{T("了解更多", "More Detail")}</span><i aria-hidden="true"></i></a>
</section>
<div class="stats"><div class="wrap">{sh}</div></div>"""

def news():
    def card(n):
        u = url(n.get("link")); tag = "a" if u else "div"
        return (f'<{tag} class="card"' + (f' href="{u}"{ext(u)}' if u else "") + f'>{media(n)}<div class="body"><span class="tag">{E(n.get("date"))}</span>'
                f'<h3>{F(n, "title")}</h3><p class="muted small">{F(n, "text")}</p></div></{tag}>')
    return f"""
<section class="alt" id="news"><div class="wrap">
  <div class="sec-head"><div><div class="kicker">{T("近况", "Latest")}</div><h2>{T("最新动态", "What's new")}</h2></div></div>
  <div class="news">{"".join(card(n) for n in NEWS)}</div>
</div></section>"""

def flagship():
    f = FLAG
    mods = "".join(f"""<div class="card module">{media(m, "contain")}<div class="body"><div class="num">MODULE {i:02d}</div><h3>{F(m, "title")}</h3><p class="muted small">{F(m, "text")}</p></div></div>""" for i, m in enumerate(f["modules"], 1))
    kpis = "".join(f'<div class="kpi"><b>{F(k, "value") if k.get("value_zh") != k.get("value_en") else E(k["value_en"])}</b><span>{F(k, "label")}</span></div>' for k in f["kpis"])
    clips = "".join(f'<figure>{video(c["video"])}<figcaption>{F(c, "title")}</figcaption></figure>' for c in f["robot_clips"])
    pts = "".join(f"<li>{Z(p)}</li>" for p in f["pilot_points"])
    imgs = "".join(f'<img src="{asset(i)}" alt="" loading="lazy">' for i in f["pilot_images"])
    return f"""
<section id="flagship"><div class="wrap">
  <div class="flag-intro">
    <div>
      <div class="kicker">{T("旗舰研究", "Flagship research")}</div>
      <h2>{E(f["name"])}</h2>
      <p style="font-size:18px">{F(f, "intro")}</p>
      <div class="kpis">{kpis}</div>
      <p class="muted small">{F(f, "kpi_note")}</p>
    </div>
    <div>
      {video(f["film"], auto=False, controls=True)}
      <p class="muted small" style="margin-top:8px">{F(f, "film_text")}</p>
    </div>
  </div>
  <div class="modules">{mods}</div>
  <div class="pilot">
    <div>
      <div class="kicker">{T("真实工地试点", "Real-site pilot")}</div>
      <h3 style="font-size:24px;color:var(--blue)">{F(f, "pilot_title")}</h3>
      <ul class="check">{pts}</ul>
    </div>
    <div class="grid4">{imgs}</div>
  </div>
  <div class="robot-block"><div class="kicker">{T("机器人工地实测", "Robot field tests")}</div>
    <h3 style="font-size:24px;color:var(--blue)">{F(f, "robot_title")}</h3><p class="muted">{F(f, "robot_text")}</p>
    <div class="robot-strip">{clips}</div></div>
</div></section>"""

def research():
    cards, acc = "", ""
    for d in DIRS:
        c = d["code"]; n = sum(1 for p in PAPERS if p.get("direction") == c)
        cards += f"""<a class="card dir" href="publications.html#dir-{c}"><img class="thumb" src="{asset(d["cover"])}" alt="" loading="lazy"><div class="body"><div class="count">{c} · {n} {T("篇论文","papers")}</div><h3>{F(d, "title")}</h3><p>{F(d, "text")}</p></div></a>"""
        items = [x for x in FIGS if x.get("direction") == c]
        if not items: continue
        chips = "".join(f'<button type="button" class="acc-chip" data-k="{c}{i}">{F(x, "title")}</button>' for i, x in enumerate(items))
        def fig(x):
            doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", (x.get("doi") or "").strip())
            s = f'<span class="src">Source: <a href="https://doi.org/{E(doi)}" target="_blank" rel="noopener">doi:{E(doi)}</a></span>' if doi else ""
            return f'<figure data-zoom><img src="{asset(x["image"])}" alt="" loading="lazy"><figcaption>{F(x, "title")}{s}</figcaption></figure>'
        figs = "".join(f'<div class="acc-fig" data-k="{c}{i}" hidden>{fig(x)}</div>' for i, x in enumerate(items))
        acc += f"""<div class="acc-item">
  <div class="acc-row"><span class="acc-badge">{c}</span><span class="acc-main"><b>{F(d, "title")}</b><span class="acc-list">{chips}</span></span>
    <span class="acc-count">{len(items)} {T("张图","figures")}</span></div>
  <div class="acc-body" hidden><div class="acc-figs">{figs}</div></div>
</div>"""
    return f"""
<section class="alt" id="research"><div class="wrap">
  <div class="sec-head"><div><div class="kicker">{T("研究方向", "Research")}</div><h2>{T("五个研究方向", "Five research directions")}</h2></div>
    <p>{T("从工地到建成环境，覆盖施工安全、消防应急、设施检测、城市灾害和底层感知技术。点击卡片查看相关论文。",
          "From construction sites to the built environment: site safety, fire and emergency, facility inspection, urban hazards and the sensing technologies beneath them. Click a card for its papers.")}</p></div>
  <div class="dirs">{cards}</div>
  <div style="margin-top:60px">
    <div class="sec-head"><div><div class="kicker">{T("研究图集", "Figures")}</div><h3 style="font-size:24px;color:var(--blue)">{T("论文中的框架与成果", "Frameworks and results from our papers")}</h3></div></div>
    <p class="muted" style="margin-top:-18px">{T("点击关键词查看对应的论文配图，再点一次收起；点击图片可看大图。", "Click a keyword to see its figure, click again to hide; click a figure to enlarge.")}</p>
    <div class="acc">{acc}</div>
  </div>
</div></section>"""

def videos():
    g = "".join(f'<div class="card">{media(v)}<div class="body"><h3>{F(v, "title")}</h3><p>{F(v, "text")}</p></div></div>' for v in VIDEOS)
    return f"""
<section class="tint" id="videos"><div class="wrap">
  <div class="sec-head"><div><div class="kicker">{T("演示视频", "Demos")}</div><h2>{T("看系统如何工作", "See it working")}</h2></div>
    <p>{T("以下视频来自实地测试、系统录屏和媒体采访。", "Field tests, screen recordings of our systems and media coverage.")}</p></div>
  <div class="vfeature">
    <div class="card">{video("assets/video/nowtv_interview_2min.mp4", auto=False, controls=True)}<div class="body"><span class="tag">Now TV · 2024</span><h3>{T("《潮玩科技》专访：虚拟建筑安全助理", "Now TV feature: the Virtual Construction Safety Assistant")}</h3><p class="muted small">{T("在石湖墟工地拍摄，介绍与渠务署合作的 AI 安全助理（粤语）。", "Filmed at the Shek Wu Hui site; introduces the AI safety assistant developed with DSD (Cantonese).")}</p></div></div>
    <div class="card">{video("assets/video/demo_rag_rules.mp4", auto=False, controls=True)}<div class="body"><span class="tag blue">{T("系统录屏","Screen recording")}</span><h3>{T("安全规则检索聊天机器人", "Safety-rule retrieval chatbot")}</h3><p class="muted small">{T("安全主任上传现场照片提问，系统检索相关条文并给出判断和依据。", "A safety officer uploads a photo and asks; the system retrieves the relevant clauses and explains its judgement.")}</p></div></div>
  </div>
  <div class="vgrid">{g}</div>
</div></section>"""

def projects():
    def card(p):
        note = F(p, "note") if p.get("note_zh") or p.get("note_en") else ""
        top = media(p) or f'<div class="ph">{note or F(p, "title")}</div>'
        u = url(p.get("link")); more = f' · <a href="{u}"{ext(u)}>{T("了解更多", "More")} ↗</a>' if u else ""
        meta = note if (p.get("image") or p.get("video")) else ""
        return f"""<div class="card">{top}<div class="body"><span class="tag blue">{E(p.get("period"))}</span><h3>{F(p, "title")}</h3><p>{F(p, "text")}</p><div class="meta">{meta}{more}</div></div></div>"""
    steps = "".join(f"<li>{Z(s)}</li>" for s in LIFT["steps"])
    return f"""
<section id="projects"><div class="wrap">
  <div class="sec-head"><div><div class="kicker">{T("项目", "Projects")}</div><h2>{T("从研究到工地", "From research to real sites")}</h2></div>
    <p>{T("与渠务署等机构合作，把研究成果部署到真实工地。", "Working with DSD and others to deploy our research on real sites.")}</p></div>
  <div class="projects">{"".join(card(p) for p in PROJECTS)}</div>
  <div class="lifting">
    <div>
      <div class="kicker">{T("重点项目 · 吊装安全", "In focus · Lifting safety")}</div>
      <h3 style="font-size:24px;color:var(--blue)">{F(LIFT, "title")}</h3>
      <p>{F(LIFT, "text")}</p>
      <ul class="check">{steps}</ul>
    </div>
    <div>{video(LIFT["video"])}<img src="{asset(LIFT["image"])}" alt="" loading="lazy" style="margin-top:12px"></div>
  </div>
</div></section>"""

def awards():
    rows = ""
    for a in AWARDS:
        u = url(a.get("link")); name = F(a, "name")
        rows += f'<li><span class="y">{E(a.get("year"))}</span><span>' + (f'<a href="{u}"{ext(u)}>{name}</a>' if u else name) + "</span></li>"
    md = ""
    for m in MEDIA:
        u = url(m.get("link")) or "#videos"
        md += f'<a href="{u}"{ext(u)}><span class="d">{E(m.get("date")) or "—"}</span><span><span class="t">{F(m, "title")}</span><br><span class="o">{E(m.get("outlet"))}</span></span></a>'
    return f"""
<section class="alt" id="awards"><div class="wrap">
  <div class="sec-head"><div><div class="kicker">{T("荣誉与媒体", "Awards &amp; Media")}</div><h2>{T("获奖与报道", "Recognition")}</h2></div></div>
  <ul class="award-list">{rows}</ul>
  <h3 style="margin-top:44px;color:var(--blue);font-size:22px">{T("媒体报道", "In the media")}</h3>
  <div class="media-list" style="margin-top:16px">{md}</div>
</div></section>"""

def pub_card(p):
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", (p.get("doi") or "").strip())
    link = f' · <a href="https://doi.org/{E(doi)}" target="_blank" rel="noopener">doi:{E(doi)}</a>' if doi else ""
    return f"""<div class="pub" data-dir="{E(p.get("direction"))}"><div class="t">{E(p.get("title"))}</div><div class="a">{E(p.get("authors"))}</div>
      <div class="v"><span class="y">{E(p.get("year"))}</span>{E(p.get("venue"))} · {E(p.get("type"))}{link}</div></div>"""

def patent_card(p):
    return f'<div class="patent"><b>{E(p.get("number"))}</b><div class="small muted">{F(p, "region")} · {F(p, "status")}</div><p>{E(p.get("title"))}</p><div class="small muted">{E(p.get("inventors"))}</div></div>'

def publications():
    sel = sorted([p for p in PAPERS if p.get("featured") and not p.get("minor")], key=lambda p: -num(p.get("year"), 0))
    return f"""
<section id="publications"><div class="wrap">
  <div class="sec-head"><div><div class="kicker">{T("论文与专利", "Publications &amp; patents")}</div><h2>{T("代表论文", "Selected papers")}</h2></div>
    <a class="btn ghost" href="publications.html">{T(f"查看全部 {len(PAPERS)} 篇论文与 {len(PATENTS)} 项专利 →", f"All {len(PAPERS)} papers and {len(PATENTS)} patents →")}</a></div>
  <div class="pubs">{"".join(pub_card(p) for p in sel)}</div>
  <h3 style="margin-top:40px;color:var(--blue);font-size:22px">{T("已授权专利", "Granted patents")}</h3>
  <div class="patents three">{"".join(patent_card(p) for p in GRANTED)}</div>
</div></section>"""

def extended():
    h = "".join(f'<div>{media(x, "")}<h3 style="font-size:15px;margin-top:10px">{F(x, "title")}</h3><p>{F(x, "text")}</p></div>' for x in one("extended")["items"])
    return f"""
<section class="tint" id="extended" style="padding:60px 0"><div class="wrap">
  <div class="sec-head"><div><div class="kicker">{T("延伸应用", "Beyond the site")}</div><h2 style="font-size:26px">{T("建筑保安与设施巡检机器人", "Robots for building security and facilities")}</h2></div>
    <p>{T("同一套机器人与 AI 技术也用于建成后的建筑：夜间巡逻、消防设备检查和设施管理。", "The same robotics and AI also serve finished buildings: night patrols, fire-equipment checks and facility management.")}</p></div>
  <div class="ext">{h}</div>
</div></section>"""

# ---------------------------------------------------------------- team
LEVEL = {"rap": 0, "postdoc": 1, "ra": 2, "phd": 3, "mphil": 4}   # other levels come last

def surname(p):
    words = re.sub(r"\(.*?\)", "", p.get("name_en") or "").split()
    caps = [w for w in words if len(w) > 1 and w.isupper()]
    return (caps[-1] if caps else (words or [""])[-1]).upper(), " ".join(words)

def team():
    av = lambda p: asset(p.get("photo")) or "assets/img/avatar_placeholder.svg"
    pi = next(p for p in PEOPLE if p.get("group") == "pi")
    key = lambda f: lambda p: (LEVEL.get(p.get("level"), 9), num(p.get(f), 9999), surname(p))
    cur = sorted([p for p in PEOPLE if p.get("group") == "current"], key=key("join_year"))      # title, then year joined
    alum = sorted([p for p in PEOPLE if p.get("group") == "alumni"], key=key("leave_year"))      # title, then graduation year
    zh = lambda p: p.get("name_zh") or p.get("name_en")
    def card(p):
        return (f'<button class="person" data-pid="{E(p["id"])}"><img class="avatar" src="{av(p)}" alt="{E(p["name_en"])}" loading="lazy">'
                f'<b>{T(E(zh(p)), E(p["name_en"]))}</b><span>{F(p, "role")}</span>' + (f'<em>{E(p["topic"])}</em>' if p.get("topic") else "") + "</button>")
    def acard(p):
        return f'<button class="alum" data-pid="{E(p["id"])}"><img class="avatar" src="{av(p)}" alt=""><span><b>{T(E(zh(p)), E(p["name_en"]))}</b><br><span class="muted small">{F(p, "role")}</span></span></button>'
    def rec(p):
        rz, bz = p.get("role_zh") or p.get("role_en") or "", p.get("bio_zh") or ""
        links = [[E(l.get("label") or "Link"), url(l.get("url"))] for l in p.get("links") or [] if url(l.get("url"))]
        return dict(zh=zh(p), en=p["name_en"], img=html.unescape(av(p)), rz=rz, rt=TC(rz), re=p.get("role_en") or rz, bz=bz, bt=TC(bz), be=p.get("bio_en") or bz, zt=TC(zh(p)), links=links)
    data = json.dumps({p["id"]: rec(p) for p in PEOPLE}, ensure_ascii=False).replace("</", "<\\/")
    return f"""
<section id="team"><div class="wrap">
  <div class="sec-head"><div><div class="kicker">{T("团队", "Team")}</div><h2>{T("我们的团队", "Our team")}</h2></div>
    <p>{T("点击成员查看个人简介与学术主页。", "Click a member for their profile and academic pages.")}</p></div>
  <div class="pi">
    <img class="avatar" src="{av(pi)}" alt="Prof. Jack C.P. Cheng">
    <div>
      <div class="kicker">{T("实验室主任", "Lab Director")}</div>
      <h3 style="font-size:26px;color:var(--blue);margin:4px 0">{T("郑展鹏 教授", "Prof. Jack C.P. CHENG")}</h3>
      <p class="muted" style="margin:0 0 12px">{T("香港科技大学 土木及环境工程学系 教授、副系主任 · BIM Lab 主任<br>香港建造业议会委员 · 人工智能专责小组主席 · 建筑信息模拟及建造数码化委员会主席",
           "Professor and Associate Head, Dept. of Civil and Environmental Engineering, HKUST · Director, BIM Lab<br>Council Member, CIC · Chairperson, CIC Task Force on AI · Chairperson, CIC Committee on BIM and Construction Digitalisation")}</p>
      <p>{F(pi, "bio")}</p>
      <p class="small"><a href="mailto:cejcheng@ust.hk">cejcheng@ust.hk</a> · <a href="https://cejcheng.people.ust.hk/" target="_blank" rel="noopener">{T("个人主页","Homepage")} ↗</a> · <a href="https://orcid.org/0000-0002-1722-2617" target="_blank" rel="noopener">ORCID ↗</a></p>
      <p class="small"><span class="muted">{T("其他研究方向：", "Other research: ")}</span><a href="https://digitaltwin.hkust.edu.hk/" target="_blank" rel="noopener">{T("数字孪生", "Digital Twin")} ↗</a></p>
    </div>
  </div>
  <h3 style="color:var(--blue);font-size:22px">{T("现任成员", "Current members")}</h3>
  <div class="people">{"".join(card(p) for p in cur)}</div>
  <h3 style="color:var(--blue);font-size:22px;margin-top:40px">{T("校友", "Alumni")}</h3>
  <div class="alumni">{"".join(acard(p) for p in alum)}</div>
</div></section>
<div class="pm" id="pm" role="dialog" aria-modal="true"><div class="pm-box"><button class="pm-x" aria-label="Close">×</button>
  <img class="avatar" alt=""><div><h3></h3><div class="pm-role muted"></div><p class="pm-bio"></p><div class="pm-links"></div></div></div></div>
<script>window.PEOPLE={data};</script>"""

# ---------------------------------------------------------------- pages
def build_index():
    parts = [header("HKUST BIM Lab · 智能建造安全 | AI for Construction Safety"), hero(), news(), flagship(), research(),
             videos(), projects(), awards(), publications(), extended(), team(), footer()]
    return "\n".join(parts)

def build_pubs():
    n = lambda c: sum(1 for p in PAPERS if p.get("direction") == c)
    fb = f'<button class="on" data-f="all">{T("全部","All")} ({len(PAPERS)})</button>' + "".join(
        f'<button data-f="{d["code"]}">{d["code"]} · {F(d, "title")} ({n(d["code"])})</button>' for d in DIRS)
    body = ""
    for d in DIRS:
        ps = sorted([p for p in PAPERS if p.get("direction") == d["code"]], key=lambda p: (bool(p.get("minor")), -num(p.get("year"), 0)))
        body += f'<h3 id="dir-{d["code"]}" data-dir="{d["code"]}" style="grid-column:1/-1;color:var(--blue);font-size:22px;margin:24px 0 4px">{d["code"]} · {F(d, "title")}</h3>' + "".join(pub_card(p) for p in ps)
    return header("论文与专利 | Publications – HKUST BIM Lab Safety") + f"""
<section style="padding-top:50px"><div class="wrap">
  <div class="sec-head"><div><div class="kicker">{T("论文与专利", "Publications &amp; patents")}</div><h2>{T("安全相关论文", "Safety-related papers")}</h2></div>
    <input class="search" type="search" placeholder="搜索题目、作者、期刊…" data-ph-zh="搜索题目、作者、期刊…" data-ph-tc="搜尋題目、作者、期刊…" data-ph-en="Search title, author, venue…"></div>
  <div class="filters" data-target="#publist">{fb}</div>
  <div class="pubs" id="publist">{body}</div>
  <h2 style="margin-top:60px">{T("专利", "Patents")}</h2>
  <div class="patents" style="margin-top:20px">{"".join(patent_card(p) for p in PATENTS)}</div>
</div></section>""" + footer()

if __name__ == "__main__":
    pages = {"index.html": build_index(), "publications.html": build_pubs()}
    for name, text in pages.items():
        with open(name, "w", encoding="utf-8") as f: f.write(text)
    print(f"Built: {len(PAPERS)} papers, {len(PATENTS)} patents, {len(PROJECTS)} projects, {len(AWARDS)} awards, {len(PEOPLE)} people")
