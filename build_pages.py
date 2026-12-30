"""Builds one search-friendly page per product from the data inside index.html."""
import base64, html, json, pathlib, re, shutil

SITE = "https://nassimtekaka76-hash.github.io/NB-STORE/"
NAME = "Nassim Beauty Store"
e = lambda t: html.escape(str(t or ""), quote=True)

data = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>',
                            pathlib.Path("index.html").read_text(encoding="utf-8"), re.S).group(1))
out = pathlib.Path("p")
shutil.rmtree(out, ignore_errors=True)
(out / "img").mkdir(parents=True)

CSS = ("body{margin:0;background:#fbf5ec;color:#33161f;font:16px/1.7 Tajawal,sans-serif}"
       "main{max-width:640px;margin:auto;padding:20px 16px}h1{color:#5a1f33;font-size:26px}"
       "img{width:100%;border-radius:18px;margin:6px 0;background:#f0e2cc}a{color:#5a1f33}"
       ".btn{display:block;text-align:center;background:#d9533b;color:#fff;font-weight:700;"
       "padding:14px;border-radius:12px;text-decoration:none;margin:18px 0}")

def page(title, desc, url, body, head=""):
    return (f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{e(title)}</title><meta name="description" content="{e(desc)}">'
            f'<link rel="canonical" href="{e(url)}"><meta property="og:title" content="{e(title)}">'
            f'<meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{e(url)}">'
            f'{head}<style>{CSS}</style></head><body><main>{body}</main></body></html>\n')

links, urls = [], [SITE, SITE + "p/"]
for p in data["products"]:
    pid = re.sub(r"[^A-Za-z0-9_-]", "", p["id"])
    imgs = []
    for i, src in enumerate(p.get("img", [])[:4]):
        m = re.match(r"data:image/(\w+);base64,(.+)", src, re.S)
        if m:
            f = f"{pid}-{i + 1}.{m[1]}"
            (out / "img" / f).write_bytes(base64.b64decode(m[2]))
            imgs.append(f)
    url = f"{SITE}p/{pid}.html"
    title = f'{p["n"]} | متوفر عند {NAME}'
    desc = f'{p["n"]} متوفر عند {NAME} (نسيم بيوتي ستور) في الجزائر. {p.get("tag", "")} توصيل لـ 69 ولاية والدفع عند الاستلام.'
    try:
        price = int(p.get("price") or 0)
    except (TypeError, ValueError):
        price = 0
    if not 0 < price < 1_000_000:
        price = 0
    head = ""
    if imgs:
        head += f'<meta property="og:image" content="{SITE}p/img/{imgs[0]}">'
    if price:
        ld = {"@context": "https://schema.org", "@type": "Product", "name": p["n"], "description": p.get("d") or desc,
              "offers": {"@type": "Offer", "price": price, "priceCurrency": "DZD", "url": url,
                         "availability": "https://schema.org/InStock", "seller": {"@type": "Organization", "name": NAME}}}
        if imgs:
            ld["image"] = [f"{SITE}p/img/{f}" for f in imgs]
        head += '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c") + "</script>"
    body = (f'<p><a href="../">{NAME}</a></p><h1><bdi>{e(p["n"])}</bdi></h1>'
            f'<p><b>متوفر عند {NAME} (نسيم بيوتي ستور)</b><br>توصيل لـ 69 ولاية والدفع عند الاستلام</p>'
            + (f"<p><b>{price} دج</b></p>" if price else "<p><b>اسألينا على السعر</b></p>")
            + f'<a class="btn" href="../?p={pid}">ادخلي للمتجر واطلبي</a>'
            + "".join(f'<img src="img/{f}" alt="{e(p["n"])}" loading="lazy">' for f in imgs)
            + f'<p>{e(p.get("s"))}</p><p><b>{e(p.get("tag"))}</b></p><p>{e(p.get("d"))}</p>'
            + ("<h2>طريقة الاستعمال</h2><ol>" + "".join(f"<li>{e(t)}</li>" for t in p["use"]) + "</ol>" if p.get("use") else "")
            + f'<a class="btn" href="../?p={pid}">ادخلي للمتجر واطلبي</a>')
    (out / f"{pid}.html").write_text(page(title, desc, url, body, head), encoding="utf-8")
    links.append(f'<li><a href="{pid}.html"><bdi>{e(p["n"])}</bdi></a></li>')
    urls.append(url)

(out / "index.html").write_text(page(f"كل المنتجات | {NAME}", f"كل منتجات العناية بالبشرة المتوفرة عند {NAME} في الجزائر.",
    SITE + "p/", f'<p><a href="../">{NAME}</a></p><h1>كل المنتجات</h1><ul>{"".join(links)}</ul>'), encoding="utf-8")
pathlib.Path("sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
print(len(links), "product pages")
