"""
Pratham Folio clone - Flask app.
Replicates the structure & style of https://prathamfolio.com (WordPress + nayla theme + Elementor).
All original CSS / JS / fonts / images are referenced from the original site's URLs (no generated assets).

Admin panel: /admin  -> change any asset URL from its original URL to a new image URL.
"""
import json
import os
import urllib.request
import urllib.error
from pathlib import Path

from flask import Flask, request, redirect, url_for, session, render_template, jsonify

BASE_DIR = Path(__file__).resolve().parent.parent
# On Vercel serverless the project filesystem is read-only, so persist overrides
# to a writable temp path. Locally keep them next to the project.
if os.environ.get("VERCEL"):
    OVERRIDES_FILE = Path("/tmp/assets_overrides.json")
else:
    OVERRIDES_FILE = BASE_DIR / "assets_overrides.json"

ORIGIN = "https://prathamfolio.com"
UPLOADS = ORIGIN + "/wp-content/uploads"

# ---------------------------------------------------------------------------
# Asset registry: key -> {"label": ..., "url": original url}
# The template uses asset_url(key): returns the override when the admin has set
# one, otherwise the original URL.
# ---------------------------------------------------------------------------
ASSETS = {
    # Hero
    "hero_main":   {"label": "Hero main image", "url": UPLOADS + "/2026/09/2-scaled.png"},
    "hero_side":   {"label": "Hero side image", "url": UPLOADS + "/2026/09/2-scaled.png"},
    "hero_banner": {"label": "Hero banner image", "url": UPLOADS + "/2026/09/Untitled-design-28-scaled.png"},
    # Services cards
    "service_branding":     {"label": "Service: Branding & Visual Designing", "url": UPLOADS + "/2026/09/2-1-scaled.png"},
    "service_web":          {"label": "Service: Web Designing & Development", "url": UPLOADS + "/2026/09/3-scaled.png"},
    "service_marketing":    {"label": "Service: Marketing & Communication", "url": UPLOADS + "/2026/09/4-scaled.png"},
    "service_performance":  {"label": "Service: Performance & Strategy Marketing", "url": UPLOADS + "/2026/09/5-scaled.png"},
    # Visual Archive
    "archive_1":  {"label": "Visual Archive 1", "url": UPLOADS + "/2026/09/Untitled-design-32.png"},
    "archive_2":  {"label": "Visual Archive 2", "url": UPLOADS + "/2026/09/Untitled-design-32.png"},
    "archive_3":  {"label": "Visual Archive 3", "url": UPLOADS + "/2026/09/Untitled-design-32.png"},
    "archive_4":  {"label": "Visual Archive 4", "url": UPLOADS + "/2026/09/Untitled-design-32.png"},
    "archive_5":  {"label": "Visual Archive 5", "url": UPLOADS + "/2026/09/April-Creatives-scaled.png"},
    "archive_6":  {"label": "Visual Archive 6", "url": UPLOADS + "/2026/09/8-1-scaled.png"},
    "archive_7":  {"label": "Visual Archive 7", "url": UPLOADS + "/2026/09/2-2-scaled.png"},
    "archive_8":  {"label": "Visual Archive 8", "url": UPLOADS + "/2026/09/Boat-Airdopes-scaled.png"},
    "archive_9":  {"label": "Visual Archive 9", "url": UPLOADS + "/2026/09/May-Creatives-scaled.png"},
    "archive_10": {"label": "Visual Archive 10", "url": UPLOADS + "/2026/09/POST-2.webp"},
    "archive_11": {"label": "Visual Archive 11", "url": UPLOADS + "/2026/09/April-Creatives-1-scaled.png"},
    "archive_12": {"label": "Visual Archive 12", "url": UPLOADS + "/2026/09/1-scaled.png"},
    "archive_13": {"label": "Visual Archive 13", "url": UPLOADS + "/2026/09/We-Are-HIRING-3-scaled.png"},
    "archive_14": {"label": "Visual Archive 14", "url": UPLOADS + "/2026/10/14-scaled.png"},
    "archive_15": {"label": "Visual Archive 15", "url": UPLOADS + "/2026/10/4-scaled.png"},
    "archive_16": {"label": "Visual Archive 16", "url": UPLOADS + "/2026/09/4-1-scaled.png"},
    "archive_17": {"label": "Visual Archive 17", "url": UPLOADS + "/2026/10/6-scaled.png"},
    "archive_18": {"label": "Visual Archive 18", "url": UPLOADS + "/2026/09/3-1-scaled.png"},
    "archive_19": {"label": "Visual Archive 19", "url": UPLOADS + "/2026/09/serum-poster23-1.webp"},
    "archive_20": {"label": "Visual Archive 20", "url": UPLOADS + "/2026/09/Untitled-design-32.png"},
    "archive_21": {"label": "Visual Archive 21", "url": UPLOADS + "/2026/09/Untitled-design-32.png"},
    "archive_22": {"label": "Visual Archive 22", "url": UPLOADS + "/2026/09/Untitled-design-32.png"},
    # Creative toolkit icons
    "toolkit_canva":       {"label": "Toolkit: Canva", "url": UPLOADS + "/2026/09/6.png"},
    "toolkit_illustrator": {"label": "Toolkit: Adobe Illustrator", "url": UPLOADS + "/2026/09/7.png"},
    "toolkit_photoshop":   {"label": "Toolkit: Adobe Photoshop", "url": UPLOADS + "/2026/09/8.png"},
    "toolkit_figma":       {"label": "Toolkit: Figma", "url": UPLOADS + "/2026/09/9.png"},
    "toolkit_capcut":      {"label": "Toolkit: Capcut", "url": UPLOADS + "/2026/09/10.png"},
    "toolkit_wordpress":   {"label": "Toolkit: WordPress", "url": UPLOADS + "/2026/09/11.png"},
    "toolkit_elementor":   {"label": "Toolkit: Elementor", "url": UPLOADS + "/2026/09/12.png"},
    "toolkit_woocommerce": {"label": "Toolkit: Woo Commerce", "url": UPLOADS + "/2026/09/13.png"},
    "toolkit_pratham_1":   {"label": "Toolkit: Pratham 1", "url": UPLOADS + "/2026/09/14.png"},
    "toolkit_pratham_2":   {"label": "Toolkit: Pratham 2", "url": UPLOADS + "/2026/09/15.png"},
    "toolkit_pratham_3":   {"label": "Toolkit: Pratham 3", "url": UPLOADS + "/2026/09/16.png"},
    "toolkit_pratham_4":   {"label": "Toolkit: Pratham 4", "url": UPLOADS + "/2026/09/17.png"},
    "toolkit_pratham_5":   {"label": "Toolkit: Pratham 5", "url": UPLOADS + "/2026/09/18.png"},
    "toolkit_pratham_6":   {"label": "Toolkit: Pratham 6", "url": UPLOADS + "/2026/09/19.png"},
    "toolkit_pratham_7":   {"label": "Toolkit: Pratham 7", "url": UPLOADS + "/2026/09/20.png"},
    # Beyond the Visuals - tab 1: Digital Marketing Projects
    "dm_paperboat":   {"label": "DM: PaperBoat Consumer Behaviour", "url": UPLOADS + "/2026/09/PaperBoat-Consumer-Behaviour-scaled.png"},
    "dm_mediaplan":  {"label": "DM: Media Planning", "url": UPLOADS + "/2026/09/Media-Planning-scaled.png"},
    "dm_zomato":     {"label": "DM: Zomato CRM Automation", "url": UPLOADS + "/2026/09/Zomato-CRM-Automation-scaled.png"},
    "dm_designthink": {"label": "DM: Design Thinking", "url": UPLOADS + "/2026/09/Design-Thinking-scaled.png"},
    # Beyond the Visuals - tab 2: Brochures / Pitch Deck
    "deck_ktco":     {"label": "Deck: KT&Co Company Deck", "url": UPLOADS + "/2026/09/Copy-of-Copy-of-KTco-Company-Deck-scaled.png"},
    "deck_a3":       {"label": "Deck: A3 pitch deck", "url": UPLOADS + "/2026/09/dfgh009.webp"},
    "deck_paperboat": {"label": "Deck: PaperBoat copy", "url": UPLOADS + "/2026/09/PaperBoat-Consumer-Behaviour-scaled.png"},
    "deck_screenshot": {"label": "Deck: Ganpati Bappa screenshot", "url": UPLOADS + "/2026/09/Screenshot-2026-01-10-at-8.39.24-PM.webp"},
    "deck_mediaplan": {"label": "Deck: Media Planning (extra)", "url": UPLOADS + "/2026/09/Media-Planning-scaled.png"},
    # Beyond the Visuals - tab 3: Website Designing
    "web_arihant":   {"label": "Web: Arihant Stores", "url": UPLOADS + "/2026/09/Untitled-design-19-2-scaled.png"},
    "web_lifconv":   {"label": "Web: Lifconv (Beingloop)", "url": UPLOADS + "/2026/09/devfrg.webp"},
    "web_pacote":    {"label": "Web: Pacote (Beingloop)", "url": UPLOADS + "/2026/09/w2df3f.webp"},
    "web_portfolio": {"label": "Web: My Portfolio", "url": UPLOADS + "/2026/09/fergthyju.webp"},
    # Beyond the Visuals - tab 4: Packaging & Label Designing
    "label_1": {"label": "Label design 1", "url": UPLOADS + "/2026/09/0101.webp"},
    "label_2": {"label": "Label design 2", "url": UPLOADS + "/2026/09/0202.webp"},
    # Video editing previews
    "video_1": {"label": "Video Editing reel 1", "url": UPLOADS + "/2026/11/copy_971F372E-3A50-4C44-8003-D6258EA65552.mov"},
    "video_2": {"label": "Video Editing reel 2", "url": UPLOADS + "/2026/11/copy_1271E7A3-502A-46DC-8C3E-965781A263ED.mov"},
    "video_3": {"label": "Video Editing reel 3", "url": UPLOADS + "/2026/11/copy_C6B5BE38-C7BD-4C7C-B7F4-1B940CEE2FAA.mov"},
    "video_4": {"label": "Video Editing reel 4", "url": UPLOADS + "/2026/11/copy_AD8E2706-802A-49F6-B1D1-58374DD95C27-2.mov"},
    # About page
    "about_portrait": {"label": "About page portrait", "url": UPLOADS + "/2026/10/qwerg-scaled.png"},
    # Mobile fallback / footer avatar
    "mobile_fallback": {"label": "Mobile fallback portrait", "url": UPLOADS + "/2026/10/werf.png"},
    # Favicon
    "favicon_32":  {"label": "Favicon 32px", "url": UPLOADS + "/2026/11/cropped-PORTFOLIO-3-scaled-1-32x32.png"},
    "favicon_192": {"label": "Favicon 192px", "url": UPLOADS + "/2026/11/cropped-PORTFOLIO-3-scaled-1-192x192.png"},
    "favicon_180": {"label": "Apple touch icon", "url": UPLOADS + "/2026/11/cropped-PORTFOLIO-3-scaled-1-180x180.png"},
    # Extra project images used on the Projects page
    "proj_influencer": {"label": "Project: Influencer Email Marketing", "url": UPLOADS + "/2026/10/Influencer-Email-Marketing-scaled.png"},
    "proj_social":     {"label": "Project: Social Media Analysis", "url": UPLOADS + "/2026/10/Social-Media-Analysis-scaled.png"},
    "proj_commercial": {"label": "Project: Commercial Designing", "url": UPLOADS + "/2026/10/Commercial-Designing-scaled.png"},
    "proj_raw":        {"label": "Project: RAW Commercial Designing", "url": UPLOADS + "/2026/10/RAW-Commercial-Designing-scaled.png"},
    "proj_seo":        {"label": "Project: SEO", "url": UPLOADS + "/2026/10/SEO-1-scaled.png"},
    "proj_nkacademy":  {"label": "Project: NK Academy", "url": UPLOADS + "/2026/10/NK-ACADEMY.png"},
    "proj_analytics":  {"label": "Project: Web Analytics Assignment", "url": UPLOADS + "/2026/10/Web-Analytics-Assignment-scaled.png"},
    "proj_archive_1":  {"label": "Projects page: archive image 1", "url": UPLOADS + "/2026/09/Untitled-design-32.png"},
    "proj_archive_2":  {"label": "Projects page: archive image 2", "url": UPLOADS + "/2026/09/Untitled-design-32.png"},
    "proj_archive_3":  {"label": "Projects page: archive image 3", "url": UPLOADS + "/2026/09/Untitled-design-32.png"},
    "proj_archive_4":  {"label": "Projects page: archive image 4", "url": UPLOADS + "/2026/09/Untitled-design-32.png"},
}


def load_overrides():
    """Load asset URL overrides from local file + ASSET_MAP env var (Vercel)."""
    overrides = {}
    raw = os.environ.get("ASSET_MAP", "").strip()
    if raw:
        try:
            data = json.loads(raw)
            if isinstance(data, dict):
                overrides.update({str(k): str(v) for k, v in data.items()})
        except (ValueError, TypeError):
            pass
    if OVERRIDES_FILE.exists():
        try:
            data = json.loads(OVERRIDES_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                overrides.update({str(k): str(v) for k, v in data.items()})
        except (ValueError, TypeError, OSError):
            pass
    return overrides


def save_overrides_file(overrides):
    try:
        OVERRIDES_FILE.write_text(json.dumps(overrides, indent=2), encoding="utf-8")
        return True
    except OSError:
        return False


def push_overrides_to_vercel(overrides):
    """If a Vercel API token + project id are configured, persist ASSET_MAP as
    an environment variable so overrides survive serverless cold starts."""
    token = os.environ.get("VERCEL_API_TOKEN", "").strip()
    project = os.environ.get("VERCEL_PROJECT_ID", "").strip()
    if not token or not project:
        return None
    payload = json.dumps({"key": "ASSET_MAP", "value": json.dumps(overrides),
                          "type": "encrypted",
                          "target": ["production", "preview", "development"]}).encode()
    req = urllib.request.Request(
        f"https://api.vercel.com/v9/projects/{project}/env",
        data=payload,
        headers={"Authorization": f"Bearer {token}",
                 "Content-Type": "application/json",
                 "accept": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return f"vercel:{resp.status}"
    except urllib.error.HTTPError as e:
        return f"vercel-error:{e.code}"
    except Exception as e:  # noqa: BLE001
        return f"vercel-error:{type(e).__name__}"


app = Flask(__name__,
           template_folder=str(BASE_DIR / "templates"),
           static_folder=str(BASE_DIR / "public" / "static"))
app.secret_key = os.environ.get("SECRET_KEY", "pratham-folio-clone-secret-key")


@app.context_processor
def inject_helpers():
    """Expose asset_url() to every template."""
    overrides = load_overrides()

    def asset_url(key):
        meta = ASSETS.get(key)
        if meta is None:
            return ""
        return overrides.get(key) or meta["url"]

    return {"asset_url": asset_url, "assets": ASSETS, "origin": ORIGIN}


# ---------------------------------------------------------------------------
# Public pages
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/about-me/")
def about():
    return render_template("about.html")


@app.route("/projects/")
def projects():
    return render_template("projects.html")


# ---------------------------------------------------------------------------
# Admin
# ---------------------------------------------------------------------------
def is_admin():
    return session.get("admin") is True


@app.route("/admin", methods=["GET"])
def admin_panel():
    if not is_admin():
        return render_template("admin_login.html"), 401
    overrides = load_overrides()
    rows = []
    for key, meta in ASSETS.items():
        rows.append({
            "key": key,
            "label": meta["label"],
            "original": meta["url"],
            "current": overrides.get(key) or meta["url"],
            "overridden": key in overrides,
        })
    return render_template("admin_panel.html", rows=rows, overrides_count=len(overrides))


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        password = request.form.get("password", "")
        if password and password == os.environ.get("ADMIN_PASSWORD", "admin123"):
            session["admin"] = True
            return redirect(url_for("admin_panel"))
        return render_template("admin_login.html", error="Password salah."), 401
    if is_admin():
        return redirect(url_for("admin_panel"))
    return render_template("admin_login.html")


@app.route("/admin/logout", methods=["POST"])
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))


@app.route("/admin/api/assets", methods=["GET"])
def admin_api_assets():
    if not is_admin():
        return jsonify({"error": "unauthorized"}), 401
    overrides = load_overrides()
    return jsonify({
        "assets": [{
            "key": key,
            "label": meta["label"],
            "original": meta["url"],
            "current": overrides.get(key) or meta["url"],
            "overridden": key in overrides,
        } for key, meta in ASSETS.items()],
        "overrides_count": len(overrides),
    })


@app.route("/admin/api/assets", methods=["POST"])
def admin_api_save():
    if not is_admin():
        return jsonify({"error": "unauthorized"}), 401
    payload = request.get_json(silent=True) or {}
    overrides = load_overrides()
    updates = payload.get("updates", {})
    removed = payload.get("removed", [])
    for key in removed:
        overrides.pop(key, None)
    for key, url in updates.items():
        url = str(url).strip()
        if key not in ASSETS:
            continue
        if url:
            overrides[key] = url
        else:
            overrides.pop(key, None)
    file_ok = save_overrides_file(overrides)
    vercel_status = push_overrides_to_vercel(overrides)
    return jsonify({
        "ok": True,
        "saved_to_file": file_ok,
        "vercel": vercel_status,
        "overrides_count": len(overrides),
    })


@app.route("/api/app", defaults={"subpath": ""}, strict_slashes=False)
@app.route("/api/app/<path:subpath>")
def vercel_entry(subpath=""):
    """Vercel rewrites all requests to /api/app and provides the original
    URL in the `x-original-url` header. Dispatch back to the real Flask
    routes for that original path.
    """
    from werkzeug.exceptions import HTTPException, NotFound, MethodNotAllowed

    # Prefer the original path from Vercel's x-original-url header; fall back
    # to the path that arrived in the rewritten URL.
    original = (request.headers.get("x-original-url") or "").strip()
    if original:
        original = "/" + original.lstrip("/")
        if original == "/api/app":
            original = "/"
    else:
        original = "/" + subpath if subpath else "/"
    adapter = app.url_map.bind(server_name=request.host, script_name="")

    # Try the path as-is, then with/without trailing slash.
    candidates = [original]
    if original.endswith("/"):
        candidates.append(original.rstrip("/") or "/")
    else:
        candidates.append(original + "/")

    last_exc = None
    for candidate in candidates:
        try:
            endpoint, args = adapter.match(candidate, method=request.method)
        except (NotFound, MethodNotAllowed) as exc:
            last_exc = exc
            continue
        view = app.view_functions.get(endpoint)
        if view is None or view.__name__ == "vercel_entry":
            last_exc = NotFound()
            continue
        return view(**args)

    # Let Flask render its normal 404/405 page.
    if last_exc is not None:
        raise last_exc
    raise NotFound()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
