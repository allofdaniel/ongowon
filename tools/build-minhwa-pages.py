#!/usr/bin/env python3
"""민화 소원 사전(/minhwa/)의 상징을 그림별 페이지(/minhwa/<id>/)로 만든다.

- 본문(설명·출처)은 허브 페이지 minhwa/index.html 의 <article class="sym" id="..."> 를 그대로 가져온다.
  → 설명을 고칠 때는 허브 페이지를 고친 뒤 이 스크립트를 다시 실행하면 된다.
- 그림별 페이지에만 들어가는 글(검색어에 바로 답하는 첫 문장, 선물 이야기, 자주 묻는 질문)은 아래 SYMBOLS 에서 고친다.
- 실행: python3 tools/build-minhwa-pages.py  (허브 페이지의 '자세히 보기' 링크, sitemap.xml 항목도 함께 맞춘다)
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://ongowon.com'
HUB = os.path.join(ROOT, 'minhwa', 'index.html')
UPDATED = '2026-12-03'

# id, 검색용 제목, 짧은 이름, 첫 문장(검색어에 대한 답), 선물 이야기, FAQ [(질문, 답)], 대표 이미지(없으면 None)
SYMBOLS = [
    dict(
        id='carp', name='잉어 그림',
        title='잉어 그림 의미 — 약리도(躍鯉圖), 합격과 출세를 비는 민화',
        lead='잉어 그림(약리도)은 어려운 관문을 넘어 크게 되라는 소원, 곧 합격과 출세를 비는 민화입니다.',
        gift='잉어는 “어떤 문 앞에 서더라도 힘차게 넘어가렴” 하는 응원입니다. 앞으로 숱한 시작을 맞을 아기에게, 그리고 그 곁을 지킬 부모에게 건네기 좋은 그림이에요. 온고원은 이 그림을 아기 담요에 담고, 그림의 뜻과 출처를 적은 소원 카드를 함께 넣습니다.',
        faq=[('잉어 그림을 왜 약리도라고 하나요?', '약리(躍鯉)는 ‘뛰어오르는 잉어’라는 뜻입니다. 잉어가 용문의 급류를 거슬러 올라 용이 되었다는 등용문 이야기를 그린 그림이라 이렇게 부릅니다.'),
             ('잉어 그림은 어떤 선물에 어울리나요?', '관문을 넘어 잘되라는 뜻이라 입학·합격·새 출발을 축하할 때 많이 고릅니다. 아기에게는 앞으로의 모든 시작을 응원하는 첫 선물이 됩니다.')],
        img='/images/carp.jpg'),
    dict(
        id='longevity', name='학과 소나무 · 십장생 그림',
        title='학과 소나무 그림 의미 — 십장생도(十長生圖), 건강과 장수를 비는 민화',
        lead='학과 소나무 그림은 십장생도의 하나로, 아프지 말고 오래 건강하게 살라는 소원을 비는 민화입니다.',
        gift='돌잔치에서 가장 많이 듣는 덕담이 “건강하게만 자라라”입니다. 십장생은 그 말을 그림으로 옮긴 것이에요. 학과 소나무, 해와 구름, 거북과 사슴처럼 오래 사는 것들을 한 장에 모아 아기의 무병장수를 빕니다.',
        faq=[('십장생은 무엇무엇인가요?', '흔히 해, 구름, 산, 물, 바위, 학, 사슴, 거북, 소나무, 불로초를 꼽습니다. 모두 오래 살거나 변하지 않는 것들입니다.'),
             ('학과 소나무 그림은 어떤 선물에 어울리나요?', '건강과 장수를 비는 그림이라 백일·돌 선물, 어르신의 생신 선물로 두루 쓰입니다.')],
        img='/images/crane.jpg'),
    dict(
        id='peony', name='모란 그림',
        title='모란 그림 의미 — 모란도(牡丹圖), 부귀와 행복을 비는 민화',
        lead='모란 그림(모란도)은 넉넉하고 귀하게, 행복하게 살라는 부귀의 소원을 비는 민화입니다.',
        gift='크고 화려한 모란은 “부족함 없이 귀하게 자라렴” 하는 마음입니다. 조선 왕실에서도 즐겨 쓴 꽃이라 품격 있는 축하 선물로 잘 어울려요.',
        faq=[('모란이 왜 부귀의 상징인가요?', '크고 화려한 꽃 모양 때문에 부귀와 풍요를 뜻하게 되었고, 조선 왕실에서도 그런 의미로 즐겨 썼습니다.'),
             ('모란 그림은 어떤 선물에 어울리나요?', '출산·돌 축하는 물론 집들이, 개업처럼 넉넉한 앞날을 비는 자리에 자주 고릅니다.')],
        img='/images/peony.jpg'),
    dict(
        id='books', name='책가도',
        title='책가도 의미 — 책거리 그림에 담긴 공부와 실력의 소원',
        lead='책가도(책거리)는 책과 문방구를 그린 민화로, 글과 배움을 귀하게 여기는 마음을 담은 그림입니다.',
        gift='책가도는 “책 가까이에서 자라렴” 하는 바람입니다. 공부를 강요하는 그림이라기보다, 아이가 배우는 즐거움을 알기를 비는 그림으로 건네 보세요.',
        faq=[('책가도와 책거리는 같은 그림인가요?', '둘 다 책과 문방구, 기물을 그린 그림을 말합니다. 책장(서가) 구조를 그대로 그리면 책가도, 책과 기물만 모아 그리면 책거리라고 구분해 부르기도 합니다.'),
             ('책가도는 어떤 선물에 어울리나요?', '돌잡이에서 붓·책을 잡으라고 바라는 마음처럼, 아이의 배움을 응원하는 돌 선물이나 입학 선물로 어울립니다.')],
        img='/images/books.jpg'),
    dict(
        id='tiger', name='까치호랑이 그림',
        title='까치호랑이 그림 의미 — 작호도(鵲虎圖), 나쁜 기운을 막는 민화',
        lead='까치호랑이 그림(작호도)은 호랑이가 나쁜 기운을 쫓고 까치가 기쁜 소식을 전한다는, 액막이의 뜻을 담은 민화입니다.',
        gift='까치호랑이는 “나쁜 건 다 막아 줄게” 하는 든든한 그림입니다. 새해 첫날 대문에 붙이던 그림이기도 해서, 한 해를 시작하는 아기에게 잘 어울려요.',
        faq=[('까치호랑이 그림은 왜 새해에 붙였나요?', '호랑이가 삼재(세 가지 재앙)를 쫓는다고 여겨, 새해에 나쁜 기운을 막으려고 문에 붙이곤 했습니다.'),
             ('까치호랑이에 다른 해석도 있나요?', '호랑이를 권력자, 까치를 백성으로 보고 권력을 풍자한 그림으로 읽는 해석도 있습니다.')],
        img=None),
    dict(
        id='bat', name='박쥐 무늬',
        title='박쥐 그림 의미 — 편복문(蝙蝠文), 복을 부르는 무늬',
        lead='민화와 옛 물건 속 박쥐는 한자 ‘복(蝠)’이 복 복(福)과 소리가 같아, 복을 부르는 상징으로 쓰였습니다.',
        gift='박쥐 다섯 마리는 오복(五福)을 뜻했습니다. 오래 살고, 넉넉하고, 건강하고, 덕을 쌓고, 편안하게 삶을 마치라는 다섯 가지 복을 아기에게 한꺼번에 빌어 주는 셈이에요.',
        faq=[('박쥐가 왜 복을 뜻하나요?', '박쥐의 한자 ‘편복(蝙蝠)’의 ‘복(蝠)’이 복 복(福)과 소리가 같기 때문입니다.'),
             ('박쥐 무늬는 어디에 쓰였나요?', '옷감, 가구 장식, 그릇, 떡살 등 생활 물건 곳곳에 ‘福’ 글자 대신 그려 넣었습니다.')],
        img=None),
]


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(s)


hub = read(HUB)
head_css = re.search(r'<style>.*?</style>', hub, re.S).group(0)
header = re.search(r'<header>.*?</header>\s*<div class="mnav".*?</div>\s*</div>', hub, re.S).group(0)
footer = re.search(r'<footer>.*?</footer>', hub, re.S).group(0)
scripts = hub[hub.index('</footer>') + len('</footer>'):hub.index('</body>')]
org = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', hub, re.S).group(1))['@graph'][0]

# 언어 전환은 허브(한·영·일)로 보낸다
header = header.replace('href="/minhwa/" data-lang="ko" class=cur aria-current=page', 'href="/minhwa/" data-lang="ko" class=cur')
footer = footer.replace('href="/minhwa/" data-lang="ko" class=cur aria-current=page', 'href="/minhwa/" data-lang="ko" class=cur')

EXTRA_CSS = """<style>
.lead{max-width:760px;margin:0 auto;font-family:var(--serif);font-size:clamp(18px,2vw,22px);line-height:1.6;color:var(--ink)}
.giftbox{max-width:860px;margin:0 auto;background:var(--rose);padding:36px clamp(24px,5vw,56px)}
.giftbox h2,.mfaq h2,.others h2{font-family:var(--serif);font-size:clamp(22px,2.4vw,28px);margin:0 0 12px}
.giftbox p{margin:0;color:#4A413A;font-size:16px;line-height:1.85}
.mfaq{max-width:860px;margin:0 auto}
.mfaq details{border-bottom:1px solid var(--line)}
.mfaq summary{cursor:pointer;padding:18px 4px;font-family:var(--serif);font-weight:700;font-size:17px}
.mfaq details p{margin:0 4px 20px;color:#4A413A}
.others{max-width:860px;margin:0 auto;text-align:center}
.others .toc{margin-top:16px}
.sym .more-link{display:inline-block;margin-top:10px;font-size:13px;color:var(--seal);border-bottom:1px solid currentColor}
</style>"""


def article_html(sid):
    m = re.search(r'<article class="sym[^"]*" id="%s">.*?</article>' % sid, hub, re.S)
    a = m.group(0)
    a = re.sub(r'<a class="more-link"[^>]*>.*?</a>', '', a)
    # 그림별 페이지에서는 h1 이 따로 있으므로 h2 를 '설명' 제목으로 둔다
    return a


def page(s):
    url = f"{SITE}/minhwa/{s['id']}/"
    desc = s['lead'] + ' 한국민족문화대백과사전 등 출처와 함께 뜻을 정리했습니다.'
    img = SITE + (s['img'] or '/images/og/minhwa.jpg?v=4')
    others = ''.join(f'<a href="/minhwa/{o["id"]}/">{html.escape(o["name"])}</a>' for o in SYMBOLS if o['id'] != s['id'])
    faq_html = ''.join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in s['faq'])
    ld = {"@context": "https://schema.org", "@graph": [
        org,
        {"@type": "Article", "@id": url + "#article", "headline": s['title'], "description": desc, "inLanguage": "ko",
         "url": url, "mainEntityOfPage": url, "image": [img], "datePublished": UPDATED, "dateModified": UPDATED,
         "author": {"@id": f"{SITE}/#org"}, "publisher": {"@id": f"{SITE}/#org"},
         "isPartOf": {"@type": "CreativeWork", "name": "민화 소원 사전", "url": f"{SITE}/minhwa/"}},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in s['faq']]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "온고원 홈", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "민화 소원 사전", "item": f"{SITE}/minhwa/"},
            {"@type": "ListItem", "position": 3, "name": s['name'], "item": url}]}]}
    t, d = html.escape(s['title'] + ' | 온고원'), html.escape(desc)
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<link rel="alternate" type="application/rss+xml" title="온고원 ONGOWON" href="{SITE}/rss.xml">
<meta name="application-name" content="온고원">
<meta name="apple-mobile-web-app-title" content="온고원">
<meta name="author" content="온고원 ONGOWON">
<meta property="og:type" content="article">
<meta property="og:site_name" content="ONGOWON 온고원">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:image" content="{img}">
<meta property="og:image:alt" content="{t}">
<meta property="og:url" content="{url}">
<meta property="article:published_time" content="{UPDATED}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{img}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<meta name="theme-color" content="#FBF7F0">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=Gowun+Batang:wght@400;700&family=Noto+Sans+KR:wght@300;400;500&display=swap" rel="stylesheet">
{head_css}
{EXTRA_CSS}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(',', ':'))}</script>
</head>
<body class="l-ko">

{header}

<main>
<section class="gd-hero">
  <div class="wrap">
    <nav class="crumb" aria-label="breadcrumb"><a href="/">온고원 홈</a> › <a href="/minhwa/">민화 소원 사전</a> › {html.escape(s['name'])}</nav>
    <div class="en">Minhwa Wish Guide</div>
    <h1>{html.escape(s['title'].split(' — ')[0])}</h1>
    <p class="lead">{html.escape(s['lead'])}</p>
    <div class="upd"><time datetime="{UPDATED}">최종 수정 {UPDATED}</time></div>
  </div>
</section>

<section class="sec" style="padding-top:24px;padding-bottom:40px">
  <div class="wrap" style="max-width:1080px">
    {article_html(s['id'])}
  </div>
</section>

<section class="sec" style="padding-top:0;padding-bottom:56px">
  <div class="wrap">
    <div class="giftbox"><h2>아기에게 건네는 {html.escape(s['name'])}</h2><p>{html.escape(s['gift'])}</p></div>
  </div>
</section>

<section class="sec" style="padding-top:0;padding-bottom:56px">
  <div class="wrap"><div class="mfaq"><h2>자주 묻는 질문</h2>{faq_html}</div></div>
</section>

<section class="sec" style="padding-top:0;padding-bottom:72px">
  <div class="wrap"><div class="others"><h2>다른 소원 그림의 뜻</h2><nav class="toc" aria-label="다른 상징">{others}</nav><p class="glink"><a href="/minhwa/">민화 소원 사전 전체 보기</a></p></div></div>
</section>

<section class="sec gcta">
  <div class="wrap">
    <h2>이 소원을 아기 담요에 담아 보세요</h2>
    <p>태몽과 소원으로 우리 아기만의 민화를 지어 볼 수 있어요.</p>
    <a class="btn red" href="/studio/">AI 민화 스튜디오</a>
    <a class="btn" href="/#collection">소원 민화 블랭킷 보기</a>
  </div>
</section>

<section class="sec" style="padding:48px 0">
  <div class="wrap"><p class="method">설명은 한국민족문화대백과사전(한국학중앙연구원) 본문을 기준으로 하고, 사전 밖 자료를 쓴 부분은 따로 표시했습니다. ‘아기에게 건네는’과 ‘자주 묻는 질문’은 온고원이 위 출처를 바탕으로 쉽게 풀어 쓴 글입니다.</p></div>
</section>
</main>

{footer}
{scripts}</body>
</html>
"""


for s in SYMBOLS:
    write(os.path.join(ROOT, 'minhwa', s['id'], 'index.html'), page(s))

# 허브 페이지: 각 상징 설명 끝에 '자세히 보기' 링크
new_hub = hub
for s in SYMBOLS:
    pat = re.compile(r'(<article class="sym[^"]*" id="%s">.*?)(</div>\s*</article>)' % s['id'], re.S)
    m = pat.search(new_hub)
    body = re.sub(r'<a class="more-link"[^>]*>.*?</a>', '', m.group(1))
    link = f'<a class="more-link" href="/minhwa/{s["id"]}/">{html.escape(s["name"])} 뜻 자세히 보기 →</a>\n      '
    new_hub = new_hub[:m.start()] + body + link + m.group(2) + new_hub[m.end():]
if '.sym .more-link' not in new_hub:
    new_hub = new_hub.replace('</style>', '.sym .more-link{display:inline-block;margin-top:10px;font-size:13px;color:var(--seal);border-bottom:1px solid currentColor}\n</style>', 1)
write(HUB, new_hub)

# sitemap.xml
sm_path = os.path.join(ROOT, 'sitemap.xml')
sm = read(sm_path)
for s in SYMBOLS:
    loc = f"{SITE}/minhwa/{s['id']}/"
    if loc in sm:
        continue
    img = f"\n    <image:image><image:loc>{SITE}{s['img']}</image:loc></image:image>" if s['img'] else ''
    sm = sm.replace('</urlset>', f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{UPDATED}</lastmod>{img}\n  </url>\n</urlset>")
sm = re.sub(r'(<loc>https://ongowon.com/minhwa/</loc>\s*<lastmod>)[^<]*', r'\g<1>' + UPDATED, sm)
write(sm_path, sm)
print('ok', len(SYMBOLS), 'pages')
