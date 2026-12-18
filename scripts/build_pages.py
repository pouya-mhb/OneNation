"""Build the public site from an explicit list of files, using only Python."""

import re
import shutil
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"
CHARTER = Path("Charter/OneNation-Charter-3.0-fa.md")
PUBLIC = (
    "index.html",
    "fa.html",
    "assets/mark.svg",
    "assets/globe.svg",
    "assets/site.css",
    "assets/manrope.woff2",
    "assets/vazirmatn.woff2",
    "assets/Manrope-LICENSE.txt",
    "assets/Vazirmatn-LICENSE.txt",
    CHARTER,
)


def render_charter(markdown: str) -> str:
    """Render the v3 charter's title, edition, numbered headings and plain paragraphs."""
    title, edition, *blocks = re.split(r"\n\s*\n", escape(markdown.strip()))
    if not title.startswith("# ") or "۳٫۰" not in edition:
        raise ValueError("Expected the Persian charter v3")
    title = title.removeprefix("# ")
    contents = []
    body = []
    articles = 0
    for block in blocks:
        if match := re.fullmatch(r"## (\d+) ـ (.+)", block):
            number = int(match[1])
            if number != len(contents) + 1:
                raise ValueError(f"Unexpected chapter {number}")
            contents.append(f'<li><a href="#chapter-{number}">{match[2]}</a></li>')
            body.append(f'<h2 id="chapter-{number}">{block[3:]}</h2>')
        elif match := re.fullmatch(r"### ماده (\d+) ـ (.+)", block):
            articles += 1
            if int(match[1]) != articles:
                raise ValueError(f"Expected article {articles}")
            body.append(f'<h3 id="article-{articles}">{block[4:]}</h3>')
        elif block.startswith("#"):
            raise ValueError(f"Unknown heading {block}")
        else:
            body.append(f"<p>{block}</p>")
    if len(contents) != 10 or articles != 50:
        raise ValueError("Incomplete charter v3")

    return f"""<!doctype html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} — پیش‌نویس نسخهٔ ۳</title>
<link rel="icon" href="../assets/mark.svg">
<link rel="stylesheet" href="../assets/site.css">
<style>
main.wrap{{max-width:760px;padding:48px 0 80px}}
[dir=rtl] main h1{{font-size:clamp(32px,5vw,52px);margin:12px 0}}
main p{{font-size:18px;line-height:2.1;color:var(--ink)}}
main a{{color:var(--blue);text-decoration:underline;text-underline-offset:5px}}
main a:hover{{color:var(--ink)}}
ol{{margin:32px 0 0;columns:2;column-gap:48px}}
li{{break-inside:avoid;padding:8px 0}}
h2{{padding-top:32px;margin:48px 0 20px;font-size:30px;color:var(--blue);border-top:1px solid var(--line)}}
h3{{margin:30px 0 8px;font-size:22px}}
:target{{scroll-margin-top:24px}}
@media(max-width:720px){{ol{{columns:1}}main p{{font-size:17px}}}}
</style>
</head>
<body>
<header><div class="wrap row">
<a class="brand" dir="ltr" href="../fa.html"><img src="../assets/mark.svg" width="36" height="36" alt="">OneNation</a>
<a class="language" lang="en" href="../index.html">English intro</a>
</div></header>
<main class="wrap">
<a href="../fa.html">بازگشت به معرفی پروژه</a>
<h1>{title}</h1>
<p>{edition}</p>
<a download href="{CHARTER.name}">دریافت متن منشور (Markdown)</a>
<ol id="contents" aria-label="فهرست فصل‌ها">
{chr(10).join(contents)}
</ol>
{chr(10).join(body)}
<div class="actions"><a href="#contents">فهرست فصل‌ها</a><a href="../fa.html">معرفی پروژه</a></div>
</main>
</body>
</html>
"""


def main() -> None:
    page = render_charter((ROOT / CHARTER).read_text(encoding="utf-8"))
    for path in PUBLIC:
        target = SITE / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, target)
    (SITE / CHARTER.with_suffix(".html")).write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
