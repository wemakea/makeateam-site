"""메이커팀 분야별 서비스 페이지 생성기.
사용: python3 _src/build_services.py  (저장소 루트에서)
원본 데이터: _src/services.json  (업체명 등 내부 정보는 넣지 않는다. 내부 기록은 구글 시트 '홈페이지 반영' 탭)
'_'로 시작하는 폴더라 GitHub Pages(Jekyll)에 공개되지 않는다.
"""
import json, html, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://makeateam.co.kr'
data = json.load(open(os.path.join(ROOT, '_src', 'services.json'), encoding='utf-8'))
NAV = [('performance', '공연'), ('artist', '아티스트'), ('staff', '행사 인력'), ('event', '행사 프로그램'), ('rental', '장비 렌탈')]  # 무대·물품 렌탈은 2026-12-03 이상기획(idealplan.co.kr)으로 이관, 수신기·악기는 메이커팀(상훈님 12/3 15:16)
e = lambda s: html.escape(s, quote=True)

# 화면 오른쪽 아래 카카오톡 상담 버튼 (모든 페이지 공통 — 메인 index.html의 .mt-kakao와 같은 모양, 2026-12-03 메이커팀문의맨 요청)
FAB = ('<a class="mt-kakao" href="https://pf.kakao.com/_xoTWvX/chat" target="_blank" rel="noopener" aria-label="카카오톡으로 문의하기" '
       'title="상담 평일 09:00~18:00, 그 밖의 시간에는 AI 상담원이 먼저 답해 드립니다">'
       '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 3C6.48 3 2 6.58 2 11c0 2.84 1.86 5.33 4.66 6.75L5.7 21.3c-.1.37.3.66.62.45l4.2-2.78c.49.05.98.08 1.48.08 5.52 0 10-3.58 10-8s-4.48-8-10-8z"/></svg><span>카톡 문의</span></a>')
HOURS = '<p class="hours">카카오톡 상담은 평일 09:00~18:00입니다. 그 밖의 시간에는 AI 상담원이 먼저 답해 드립니다.</p>'


def page(key, d):
    url = f"{BASE}/{d['path']}/"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": f"{d['title']} | 메이커팀", "url": url, "description": d['desc'], "inLanguage": "ko-KR"},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "메이커팀", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": d['title'], "item": url}]},
        {"@type": "ItemList", "name": d['title'], "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "item": (
                {"@type": "Person", "name": it['name'], "jobTitle": it.get('sub', ''), "description": it['one'], "image": f"{BASE}/{it['img']}",
                 "url": f"{url}{it['slug']}.html"} if d.get('kind') == 'artist' else {
                "@type": "Service", "name": it['name'], "description": it.get('one') or it.get('text'),
                "provider": {"@type": "Organization", "name": "메이커팀 MAKE A TEAM", "url": BASE + "/"},
                "areaServed": "KR"})}
            for i, it in enumerate(d['items'] + d['more'])]}]}
    if d.get('faq'):  # 분야 페이지 자주 묻는 질문 (AI 답변·검색 노출용, 12/5)
        ld['@graph'].append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d['faq']]})
    nav = ''.join(f'<a href="../{p}/"' + (' aria-current="page"' if p == key else '') + f'>{e(t)}</a>' for p, t in NAV)
    out = [
        '<!doctype html>', '<html lang="ko">', '<head>', '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f'<title>{e(d["title"])}: {e(d["seo_title"])} | 메이커팀</title>',
        f'<meta name="description" content="{e(d["desc"])}">',
        f'<link rel="canonical" href="{url}">',
        '<meta property="og:type" content="website">', '<meta property="og:site_name" content="메이커팀 MAKE A TEAM">',
        f'<meta property="og:title" content="{e(d["title"])} | 메이커팀">', f'<meta property="og:description" content="{e(d["desc"])}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{BASE}/{d["items"][0]["img"]}">',
        '<link rel="icon" href="../favicon.svg" type="image/svg+xml">', '<link rel="stylesheet" href="../assets/svc.css">',
        '<script type="application/ld+json">', json.dumps(ld, ensure_ascii=False, indent=1), '</script>', '<script src="/assets/analytics.js" defer></script>', '</head>', '<body>',
        '<header><div class="wrap bar"><a href="../"><img src="../assets/logo/h2_white.svg" alt="MAKE A TEAM 메이커팀" style="height:28px;width:auto;display:block"></a>'
        f'<nav aria-label="분야">{nav}<a href="../guide/">가이드</a><a href="../#contact">문의하기</a></nav></div></header>',
        '<section class="hero"><div class="wrap">',
        f'<p class="crumb"><a href="../">메이커팀</a> › {e(d["title"])}</p>',
        f'<div class="en">{e(d["en"])}</div><h1>{e(d["title"])}</h1><p>{e(d["lead"])}</p>',
        '</div></section>', '<main><div class="wrap">']
    lb = d.get('labels', ['잘 맞는 행사', '운영 방식'])
    groups = d.get('groups')  # [[키, 표시 이름], ...] 있으면 장르별로 묶어 보여 준다
    seq = [(None, it) for it in d['items']]
    if groups:
        seq = [(g, it) for g, _ in groups for it in d['items'] if it.get('genre') == g]
        gname = dict(map(tuple, groups))
        out.append('<nav class="gnav" aria-label="장르">' + ''.join(f'<a href="#g-{g}">{e(n)}</a>' for g, n in groups if any(it.get('genre') == g for it in d['items'])) + '</nav>')
    hx = 'h3' if groups else 'h2'
    cur = None
    for g, it in seq:
        if groups and g != cur:
            out.append(f'<h2 class="gh" id="g-{g}">{e(gname[g])}</h2>'); cur = g
        title = (f'<{hx}><a href="{it["slug"]}.html">{e(it["name"])}</a></{hx}>' if it.get('slug') else f'<{hx}>{e(it["name"])}</{hx}>')
        out.append('<article class="item">'
                   f'<img loading="lazy" src="../{it["img"]}" alt="{e(it["alt"])}">'
                   '<div>' + title + (f'<p class="sub">{e(it["sub"])}</p>' if it.get('sub') else '') + f'<p class="one">{e(it["one"])}</p><dl>'
                   f'<dt>{e(it.get("labels", lb)[0])}</dt><dd>{e(", ".join(it["fit"]))}</dd>'
                   f'<dt>{e(it.get("labels", lb)[1])}</dt><dd><ul>' + ''.join(f'<li>{e(h)}</li>' for h in it['how']) + '</ul></dd>'
                   + (f'<dt>{e(it.get("career_label", "주요 무대"))}</dt><dd><ul>' + ''.join(f'<li>{e(c)}</li>' for c in it['career'][:3]) + '</ul></dd>' if it.get('career') else '') + '</dl>'
                   '<div class="links">' + (f'<a href="{it["slug"]}.html">자세히 보기</a>' if it.get('slug') else '') + f'<a href="../#contact">{e(it["name"])} {"섭외 " if d.get("kind") == "artist" else ""}문의</a></div></div></article>')
    if d['more']:
        out.append('<section class="more"><h2>이런 것도 맡습니다</h2><p>필요한 것만 골라 맡기셔도 됩니다.</p><div class="grid">'
                   + ''.join(f'<div><b>' + (f'<a href="{m["href"]}">{e(m["name"])}</a>' if m.get('href') else e(m["name"])) + f'</b><span>{e(m["text"])}</span></div>' for m in d['more'])
                   + '</div>'
                   + (f'<p style="margin-top:24px">준비 방법은 <a href="{d["guide"]["href"]}" style="font-weight:700">{e(d["guide"]["text"])}</a>에서 볼 수 있습니다.</p>' if d.get('guide') else '')
                   + '</section>')
    if d.get('faq'):
        out.append('<section class="cfaq"><h2>자주 묻는 질문</h2>'
                   + ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in d['faq']) + '</section>')
    out += ['</div></main>',
            '<section class="cta"><div class="wrap"><strong>행사 날짜와 장소만 알려 주세요</strong>'
            '<p>규모와 필요한 구성을 확인한 뒤 견적과 운영 계획을 보내드립니다. 계약과 세금계산서는 주식회사 위메이커 명의로 처리합니다.</p>'
            '<a href="../#contact">문의하기</a><a class="kakao" href="https://pf.kakao.com/_xoTWvX/chat" target="_blank" rel="noopener">카카오톡 문의</a>' + HOURS + '</div></section>',
            '<footer><div class="wrap">메이커팀은 주식회사 위메이커가 운영합니다. 부산 본사, 서울 지사. 이메일 mat@wma.co.kr. '
            '<a href="../">홈</a> <a href="../guide/">행사 준비 가이드</a> <a href="https://blog.makeateam.co.kr/">블로그</a> <a href="../privacy.html">개인정보 처리방침</a></div></footer>',
            FAB, '</body>', '</html>', '']
    os.makedirs(os.path.join(ROOT, d['path']), exist_ok=True)
    open(os.path.join(ROOT, d['path'], 'index.html'), 'w', encoding='utf-8').write('\n'.join(out))
    return url


def head(title, desc, url, img, ld, depth='../'):
    return ['<!doctype html>', '<html lang="ko">', '<head>', '<meta charset="utf-8">',
            '<meta name="viewport" content="width=device-width, initial-scale=1">',
            f'<title>{e(title)}</title>', f'<meta name="description" content="{e(desc)}">', f'<link rel="canonical" href="{url}">',
            '<meta property="og:type" content="website">', '<meta property="og:site_name" content="메이커팀 MAKE A TEAM">',
            f'<meta property="og:title" content="{e(title)}">', f'<meta property="og:description" content="{e(desc)}">',
            f'<meta property="og:url" content="{url}">', f'<meta property="og:image" content="{BASE}/{img}">',
            f'<link rel="icon" href="{depth}favicon.svg" type="image/svg+xml">', f'<link rel="stylesheet" href="{depth}assets/svc.css">',
            '<script type="application/ld+json">', json.dumps(ld, ensure_ascii=False, indent=1), '</script>', '<script src="/assets/analytics.js" defer></script>', '</head>', '<body>']


def header(key):
    nav = ''.join(f'<a href="../{p}/"' + (' aria-current="page"' if p == key else '') + f'>{e(t)}</a>' for p, t in NAV)
    return ('<header><div class="wrap bar"><a href="../"><img src="../assets/logo/h2_white.svg" alt="MAKE A TEAM 메이커팀" style="height:28px;width:auto;display:block"></a>'
            f'<nav aria-label="분야">{nav}<a href="../guide/">가이드</a><a href="../#contact">문의하기</a></nav></div></header>')


TAIL = ['<section class="cta"><div class="wrap"><strong>행사 날짜와 장소만 알려 주세요</strong>'
        '<p>규모와 필요한 구성을 확인한 뒤 견적과 운영 계획을 보내드립니다. 계약과 세금계산서는 주식회사 위메이커 명의로 처리합니다.</p>'
        '<a href="../#contact">문의하기</a><a class="kakao" href="https://pf.kakao.com/_xoTWvX/chat" target="_blank" rel="noopener">카카오톡 문의</a>' + HOURS + '</div></section>',
        '<footer><div class="wrap">메이커팀은 주식회사 위메이커가 운영합니다. 부산 본사, 서울 지사. 이메일 mat@wma.co.kr. '
        '<a href="../">홈</a> <a href="../guide/">행사 준비 가이드</a> <a href="https://blog.makeateam.co.kr/">블로그</a> <a href="../privacy.html">개인정보 처리방침</a></div></footer>',
        FAB, '</body>', '</html>', '']


def detail(key, d, it, by_name):
    dt = it['detail']
    url = f"{BASE}/{d['path']}/{it['slug']}.html"
    cat_url = f"{BASE}/{d['path']}/"
    desc = dt['intro'][:150]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Service", "name": it['name'], "description": dt['intro'], "serviceType": d['title'], "url": url,
         "image": f"{BASE}/{it['img']}", "areaServed": "KR",
         "provider": {"@type": "Organization", "name": "메이커팀 MAKE A TEAM", "url": BASE + "/",
                      "parentOrganization": {"@type": "Organization", "name": "주식회사 위메이커", "url": "https://wma.co.kr/"}}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "메이커팀", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": d['title'], "item": cat_url},
            {"@type": "ListItem", "position": 3, "name": it['name'], "item": url}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in dt['faq']]}]}
    if d.get('kind') == 'artist':
        ld['@graph'][0]['name'] = f"{it['name']} 공연 섭외"
        ld['@graph'].append({"@type": "Person", "name": it['name'], "jobTitle": it.get('sub', ''), "image": f"{BASE}/{it['img']}", "description": dt['intro']})
        ttl = f"{it['name']} 섭외 · {it.get('sub', '')} | 메이커팀"
    else:
        ttl = f"{it['name']} | {d['title']} | 메이커팀"
    out = head(ttl, desc, url, it['img'], ld)
    out += [header(key),
            '<section class="hero"><div class="wrap">',
            f'<p class="crumb"><a href="../">메이커팀</a> › <a href="./">{e(d["title"])}</a> › {e(it["name"])}</p>',
            f'<div class="en">{e(d["en"])}</div><h1>{e(it["name"])}</h1>'
            + (f'<p class="tag">{e(it["tagline"])}</p>' if it.get('tagline') else '')  # 이름 아래 한 줄 (본인 요청 표기, 예: Wim Hoste)
            + f'<p>{e(it["one"])}</p>',
            '</div></section>',
            '<main><div class="wrap dt">', f'<img class="dt-hero" src="../{it["img"]}" alt="{e(it["alt"])}">', f'<p class="intro">{e(dt["intro"])}</p>']
    if dt.get('gallery'):
        # 갤러리 항목: "경로" 문자열(아티스트, alt 자동) 또는 ["경로", "alt"]
        gal = [(g, f'{it["name"]} 프로필 사진') if isinstance(g, str) else (g[0], g[1]) for g in dt['gallery']]
        out.append('<div class="gal">' + ''.join(f'<img loading="lazy" src="../{s}" alt="{e(a)}">' for s, a in gal) + '</div>')
    for sec in dt['sections']:
        out.append(f'<h2>{e(sec["h"])}</h2>')
        if 'table' in sec:
            h, *rows = sec['table']
            out.append('<div class="tw"><table><thead><tr>' + ''.join(f'<th scope="col">{e(c)}</th>' for c in h) + '</tr></thead><tbody>'
                       + ''.join('<tr>' + ''.join(f'<td>{e(c)}</td>' for c in r) + '</tr>' for r in rows) + '</tbody></table></div>')
        for tag in ('ul', 'ol'):
            if tag in sec:
                out.append(f'<{tag}>' + ''.join(f'<li>{e(x)}</li>' for x in sec[tag]) + f'</{tag}>')
        if 'p' in sec:
            out.append(f'<p>{e(sec["p"])}</p>')
        if 'link' in sec:  # 내려받기 링크 ["경로", "문구"] (예: 공항 영접 영문 안내서 PDF)
            out.append(f'<div class="rel"><a href="../{e(sec["link"][0])}" download>{e(sec["link"][1])}</a></div>')
    out.append('<h2>자주 묻는 질문</h2>')
    out += [f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in dt['faq']]
    rel = [by_name[n] for n in dt.get('related', []) if n in by_name and by_name[n].get('slug')]
    links = ''.join(f'<a href="../{r["_path"]}/{r["slug"]}.html">{e(r["name"])}</a>' for r in rel)
    links += f'<a href="./">{e(d["title"])} 전체 보기</a>'
    if dt.get('guide'):
        links += f'<a href="{dt["guide"][0]}">{e(dt["guide"][1])}</a>'
    out += ['<h2>함께 보면 좋은 서비스</h2>', f'<div class="rel">{links}</div>', '</div></main>'] + TAIL
    open(os.path.join(ROOT, d['path'], it['slug'] + '.html'), 'w', encoding='utf-8').write('\n'.join(out))
    return url


by_name = {}
for k, d in data.items():
    for it in d['items']:
        it['_path'] = d['path']; by_name[it['name']] = it
urls = []
for k, d in data.items():
    urls.append(page(k, d))
    for it in d['items']:
        if it.get('detail'):
            urls.append(detail(k, d, it, by_name))
print('\n'.join(urls))
open(os.path.join(ROOT, '_src', 'urls.txt'), 'w').write('\n'.join(urls) + '\n')
