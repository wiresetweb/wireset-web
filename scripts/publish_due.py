"""Publish queued blog posts whose date has arrived. Folders: _queue/YYYY-MM-DD-slug/"""
import datetime, html, json, pathlib, shutil, sys

root = pathlib.Path(__file__).resolve().parent.parent
today = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat()

def insert(path, marker, text, before=False):
    s = path.read_text(encoding="utf-8")
    i = s.index(marker) if before else s.index(marker) + len(marker)
    path.write_text(s[:i] + text + s[i:], encoding="utf-8")

for folder in sorted((root / "_queue").glob("20*")):
    if folder.name[:10] > today:
        continue
    m = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    d = datetime.date.fromisoformat(today)
    page = (folder / "index.html").read_text(encoding="utf-8")
    page = page.replace("__DATE__", today).replace("__LONGDATE__", f"{d:%B} {d.day}, {d.year}")
    out = root / "blog" / m["slug"]
    out.mkdir(exist_ok=False)
    (out / "index.html").write_text(page, encoding="utf-8")
    url = f"https://wiresetweb.com/blog/{m['slug']}/"
    e = html.escape
    insert(root / "blog/index.html", '<div class="post-grid">\n', f'''          <a class="post-card" href="/blog/{m['slug']}/">
            <div class="pc-body">
              <span class="pc-cat">{e(m['category'])}</span>
              <h3>{e(m['title'])}</h3>
              <p>{e(m['excerpt'])}</p>
              <span class="pc-meta">{m['minutes']} min read&nbsp;&middot;&nbsp;Read guide&nbsp;&rarr;</span>
            </div>
          </a>
''')
    entry = {"@type": "BlogPosting", "headline": m["title"], "url": url, "datePublished": today,
             "author": {"@type": "Organization", "name": "Wireset Web"}}
    insert(root / "blog/index.html", '"blogPost": [\n', "    " + json.dumps(entry) + ",\n")
    insert(root / "sitemap.xml", "</urlset>",
           f"  <url>\n    <loc>{url}</loc>\n    <lastmod>{today}</lastmod>\n"
           "    <changefreq>monthly</changefreq>\n    <priority>0.6</priority>\n  </url>\n", before=True)
    shutil.rmtree(folder)
    print("Published", m["slug"])
