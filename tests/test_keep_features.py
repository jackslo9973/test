"""지킬 기능 체크리스트(notes/keep.md)의 한 줄 = 테스트 하나.

- 지키는 것은 「옳은 동작」이 아니라 2022년 원본(태그 legacy-start · .venv)의 「지금 동작」이다.
- 기대값은 원본이 실제로 낸 출력이다(tests/expected/<번호>.json). 이 테스트는 기대값을 읽기만 한다.
- 확인은 유저가 보는 글 · 순서 · 링크로 한다(keep_support.Screen).
- 「원본 버그(지킴)」 표시 = 원본의 버그나 이상한 동작이지만 지금 동작이므로 그대로 지킨다.
"""
import datetime as dt
import json
import re
from urllib.parse import urlparse

from django.core import mail
from django.core.files.base import ContentFile
from django.db.models import Sum

from .keep_support import (
    OriginalOutputTestCase,
    Screen,
    frozen_time,
    image_sizes,
    model,
    model_named,
    page_at,
    publish_child,
    static_file_exists,
)

BREADS = [
    "/breads/anadama-bread/", "/breads/anpan/", "/breads/appam-hoppers/", "/breads/arepa/",
    "/breads/bagel/", "/breads/baguette-french-stick-french-bread/", "/breads/bammy/",
    "/breads/bazin/", "/breads/bhakri/", "/breads/black-bread/", "/breads/bolani/",
]
LOCATIONS = [
    "/locations/new-york/", "/locations/reykjavik/", "/locations/london/",
    "/locations/wellington/", "/locations/hofn/", "/locations/akranes/",
]
BLOG_POSTS = [
    "/blog/wild-yeast/", "/blog/bread-circuses/", "/blog/icelandic-baking/",
    "/blog/joy-baking-soda/", "/blog/sliced-bread/", "/blog/desserts-benefits/",
]
SCREENS = [
    "/", "/breads/anpan/", "/locations/reykjavik/", "/blog/wild-yeast/",
    "/contact-us/", "/search/?q=bread", "/gallery/", "/about/",
]
# 매장 영업 판정에 쓰는 고정 시각(서버 시각). 2022-04-11은 원본 커밋일(월요일)이다.
OPEN_CHECK_AT = dt.datetime(2022, 4, 11, 10, 0)
OPEN_RULE_TIMES = {
    "월 07:59": dt.datetime(2022, 4, 11, 7, 59),
    "월 08:00": dt.datetime(2022, 4, 11, 8, 0),
    "월 12:00": dt.datetime(2022, 4, 11, 12, 0),
    "월 18:00": dt.datetime(2022, 4, 11, 18, 0),
    "월 18:01": dt.datetime(2022, 4, 11, 18, 1),
    "토 12:00": dt.datetime(2022, 4, 16, 12, 0),
    "일 12:00": dt.datetime(2022, 4, 17, 12, 0),
}
CONTACT = {
    "Subject": "Order question",
    "Your Name": "Kim Baker",
    "Your Email": "kim@example.com",
    "Purpose": "Question",
    "Body": "Do you sell rye bread on Sundays?",
}


def child_links(screen, prefix):
    """prefix 아래 상세 화면으로 가는 링크(글, 주소) — 목록 화면의 항목 순서 그대로."""
    return [
        [text, href] for text, href in screen.links_in("main")
        if href and href.startswith(prefix) and href != prefix and "/tags/" not in href
    ]


def status_sentence(screen):
    return [c for c in screen.chunks_in("main") if "currently" in c]


def search_hits():
    hits = model_named("QueryDailyHits", "hits")
    rows = hits.objects.values("query__query_string").annotate(total=Sum("hits")).order_by("query__query_string")
    return {row["query__query_string"]: row["total"] for row in rows}


def submissions():
    return model("wagtailforms.FormSubmission").objects.order_by("pk")


def submission_data(submission):
    data = submission.form_data
    return json.loads(data) if isinstance(data, str) else data


class KeepFeatureTests(OriginalOutputTestCase):

    # ---------------------------------------------------------------- 문의 도우미

    def contact_post(self, values):
        form = self.screen("/contact-us/")
        data = {}
        for field in form.form_fields():
            label = (field["label"] or "").rstrip(":").strip()
            if label in values:
                data[field["name"]] = values[label]
        return self.client.post("/contact-us/", data, follow=True)

    # ---------------------------------------------------------------- A. 요청 원문

    def test_a1_menu(self):
        """메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다"""
        home = self.screen("/")
        reach = {}
        for text, href in home.links_in("before"):
            if href and href.startswith("/"):
                target = self.screen(href)
                reach[href] = [target.status, target.title]
        self.assertMatchesOriginal("A1", {
            "화면별 머리 링크": {url: self.screen(url).links_in("before") for url in SCREENS},
            "머리 링크로 열리는 화면": reach,
            "☰ 단추 글": [c for c in home.chunks_in("before") if c == "Toggle navigation"],
            "스크립트와 파일": [[src, static_file_exists(src)] for src in home.scripts],
        })

    def test_a2_blog_order_and_tag_filter(self):
        """블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다"""
        blog = self.screen("/blog/")
        by_tag = {}
        # 원본 버그(지킴): 태그 링크 주소에 끝 슬래시가 없어(/blog/tags/yeast) 한 번 301로 옮겨 간다
        for text, href in blog.links_in("main"):
            if href and "/tags/" in href:
                tagged = self.screen(href)
                by_tag[text] = {
                    "주소": href,
                    "이동": tagged.chain,
                    "안내": [c for c in tagged.chunks_in("main") if c.startswith("Viewing")],
                    "남은 글": child_links(tagged, "/blog/"),
                }
        self.assertMatchesOriginal("A2", {"글 목록": child_links(blog, "/blog/"), "태그를 누르면": by_tag})

    def test_a3_bread_origin_and_type(self):
        """빵: 빵마다 원산지와 종류가 보인다"""
        details = {}
        for url in BREADS:
            page = self.screen(url)
            details[url] = {"Origin": page.after("Origin"), "Type": page.after("Type")}
        self.assertMatchesOriginal("A3", {"목록 항목": child_links(self.screen("/breads/"), "/breads/"), "상세": details})

    def test_a4_location_hours_and_status(self):
        """매장: 영업시간과 영업 상태 문구가 보인다 (시각 고정: 2022-04-11 월 10:00)"""
        observed = {}
        with frozen_time(OPEN_CHECK_AT):
            for url in LOCATIONS:
                page = self.screen(url)
                observed[url] = {"상태 문구": status_sentence(page), "영업시간": page.between("Opening hours", "Address")}
        self.assertMatchesOriginal("A4", observed)

    def test_a5_search_finds_blog_bread_location(self):
        """검색: 검색하면 맞는 글 · 빵 · 매장이 나온다"""
        observed = {}
        # 원본 버그(지킴): 빵 결과의 라벨만 콜론 없이 「Bread」다(「Blog post:」 · 「Location:」과 다르다)
        for q in ["bread", "yeast", "Reykjavik", "Anpan", "Iceland"]:
            page = self.screen(f"/search/?q={q}")
            observed[q] = {"글": page.chunks_in("main"), "링크": page.links_in("main")}
        self.assertMatchesOriginal("A5", observed)

    def test_a6_contact_thank_you(self):
        """문의: 문의를 보내면 감사 화면이 뜬다"""
        page = Screen.of(self.contact_post(CONTACT))
        self.assertMatchesOriginal("A6", {"상태": page.status, "제목": page.title, "글": page.chunks_in("main")})

    def test_a7_api_pages(self):
        """외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다"""
        first = self.json_of("/api/v2/pages/?limit=20&offset=0")
        total = first["본문"]["meta"]["total_count"]
        lists = [first] + [self.json_of(f"/api/v2/pages/?limit=20&offset={o}") for o in range(20, total, 20)]
        ids = [item["id"] for part in lists for item in part["본문"]["items"]]
        self.assertMatchesOriginal("A7", {
            "목록": lists,
            "상세": {str(i): self.json_of(f"/api/v2/pages/{i}/") for i in ids},
        })

    def test_a8_pages_and_images_data(self):
        """데이터: DB의 페이지와 이미지가 그대로다 (원본 예제 데이터를 넣은 테스트 DB 기준)"""
        pages, images = [], []
        for o in range(0, 200, 20):
            part = self.client.get(f"/api/v2/pages/?limit=20&offset={o}").json()
            pages += part["items"]
            if o + 20 >= part["meta"]["total_count"]:
                break
        for o in range(0, 200, 20):
            part = self.client.get(f"/api/v2/images/?limit=20&offset={o}").json()
            images += part["items"]
            if o + 20 >= part["meta"]["total_count"]:
                break
        opened = {}
        for item in pages:
            path = urlparse(item["meta"]["html_url"]).path
            opened[path] = self.screen(path).status
        self.assertMatchesOriginal("A8", {
            "페이지 수": len(pages),
            "페이지": [[p["title"], p["meta"]["type"], p["meta"]["slug"]] for p in pages],
            "이미지 수": len(images),
            "이미지": [i["title"] for i in images],
            "페이지마다 열리나": opened,
        })

    # ---------------------------------------------------------------- B. 사용자 화면

    def test_b1_home(self):
        """홈 화면 본문: 히어로 · 프로모 · 추천 섹션 3개(자식 페이지를 각각 4·3·6개까지)"""
        before = self.screen("/")
        # 추천 섹션 3(블로그)은 글이 6개라 「6개까지」를 보려면 7번째 글이 있어야 한다
        publish_child("/home/blog/", "blog.BlogPage", title="The Seventh Loaf", slug="seventh-loaf")
        after = self.screen("/")
        self.assertMatchesOriginal("B1", {
            "글": before.chunks_in("main"),
            "링크": before.links_in("main"),
            "블로그 글 7개일 때 링크": after.links_in("main"),
        })

    def test_b2_blog_detail(self):
        """블로그 상세: 저자 이름 · 사진, 게시일, 본문, 하단 태그 링크"""
        observed = {}
        for url in BLOG_POSTS:
            page = self.screen(url)
            observed[url] = {
                "글": page.chunks_in("main"),
                "태그 링크": [[t, h] for t, h in page.links_in("main") if h and "/tags/" in h],
                "그림 크기": image_sizes(page.images_in("main")),
            }
        self.assertMatchesOriginal("B2", observed)

    def test_b3_blog_tags(self):
        """블로그 태그 목록과 태그 URL(<블로그>/tags/<slug>/), 없는 태그는 안내 메시지와 함께 인덱스로 이동"""
        blog = self.screen("/blog/")
        no_tag = self.screen("/blog/tags/")
        unknown = self.screen("/blog/tags/no-such-tag/")
        self.assertMatchesOriginal("B3", {
            "태그 목록": [[t, h] for t, h in blog.links_in("main") if h and "/tags/" in h],
            "태그 화면": {
                "/blog/tags/yeast/": self.screen("/blog/tags/yeast/").chunks_in("main"),
            },
            "/blog/tags/": {"이동": no_tag.chain, "제목": no_tag.title, "안내": no_tag.chunks_in("before")},
            "/blog/tags/no-such-tag/": {"이동": unknown.chain, "제목": unknown.title, "안내": unknown.chunks_in("before")},
        })

    def test_b4_blog_empty_message(self):
        """블로그 글이 없을 때 안내 문구"""
        publish_child("/home/", "blog.BlogIndexPage", title="News", slug="news")
        page = self.screen("/news/")
        self.assertMatchesOriginal("B4", {"상태": page.status, "글": page.chunks_in("main")})

    def test_b5_bread_ingredients(self):
        """빵 상세의 재료 목록"""
        # 예제 데이터의 빵 11개에는 재료가 하나도 없다(목록이 안 보인다). 재료가 있을 때를 보려고 둘에 붙인다
        ingredient = model("breads.BreadIngredient")
        for url_path, names in [("/home/breads/anpan/", ["Flour", "Water", "Yeast", "Salt", "Cinnamon"]),
                                ("/home/breads/bagel/", ["Salt", "Flour"])]:
            bread = page_at(url_path)
            bread.ingredients.set(ingredient.objects.filter(name__in=names))
            bread.save_revision().publish()
        self.assertMatchesOriginal("B5", {url: self.screen(url).between("Ingredients") for url in BREADS})

    def test_b6_bread_list_order_and_paging(self):
        """빵 목록: 최초 게시일 내림차순, 12개씩 페이지 나눔"""
        def look(url):
            page = self.screen(url)
            return {
                "항목": [t for t, h in child_links(page, "/breads/")],
                # 원본 버그(지킴): 페이지가 하나여도 막대가 보이고(count > 1), 번호 링크가 「?page=&page=N」 꼴이다
                # 누를 수 없는 previous · next는 주소 없는 링크(None)로 남긴다
                "페이지 막대": [[t, h] for t, h in page.links_in("main") if h is None or h.startswith("?")],
            }
        base = look("/breads/")
        # 12개씩을 넘기려면 13개가 있어야 한다(예제 데이터는 11개)
        publish_child("/home/breads/", "breads.BreadPage", title="Test Loaf A", slug="test-loaf-a")
        publish_child("/home/breads/", "breads.BreadPage", title="Test Loaf B", slug="test-loaf-b")
        self.assertMatchesOriginal("B6", {
            "빵 11개": base,
            "빵 13개 1쪽": look("/breads/"),
            "빵 13개 2쪽": look("/breads/?page=2"),
            "없는 쪽 99": look("/breads/?page=99"),
            "숫자 아닌 쪽": look("/breads/?page=abc"),
        })

    def test_b7_locations_index(self):
        """매장 목록: 이름순, 주소와 지도 링크 버튼"""
        page = self.screen("/locations/")
        self.assertMatchesOriginal("B7", {"글": page.chunks_in("main"), "링크": page.links_in("main")})

    def test_b8_location_detail_map(self):
        """매장 상세: 주소, Google 지도와 마커(위도 · 경도)"""
        observed = {}
        for url in LOCATIONS:
            page = self.screen(url)
            script = " ".join(page.inline_scripts)
            observed[url] = {
                "주소부터": page.between("Address"),
                "지도 위도": re.findall(r"lat:\s*([-\d.]+)", script),
                "지도 경도": re.findall(r"lng:\s*([-\d.]+)", script),
                "마커 제목": re.findall(r"title:\s*'([^']*)'", script),
            }
        self.assertMatchesOriginal("B8", observed)

    def test_b9_standard_and_gallery(self):
        """일반 페이지(StandardPage)와 갤러리 페이지(컬렉션 이미지 그리드)"""
        about = self.screen("/about/")
        gallery = self.screen("/gallery/")
        self.assertMatchesOriginal("B9", {
            "About 글": about.chunks_in("main"),
            "갤러리 글": gallery.chunks_in("main"),
            "갤러리 그림 크기": image_sizes(gallery.images_in("main")),
        })

    def test_b10_body_blocks(self):
        """본문 블록 5종: 제목 · 문단 · 이미지(캡션/출처) · 인용문 · 영상 임베드"""
        image = model("wagtailimages.Image").objects.order_by("pk").first()
        body = [
            {"type": "heading_block", "value": {"heading_text": "Heading two", "size": "h2"}},
            {"type": "heading_block", "value": {"heading_text": "Heading three", "size": "h3"}},
            {"type": "heading_block", "value": {"heading_text": "Heading four", "size": "h4"}},
            # 원본 버그(지킴): 크기를 고르지 않은 제목은 화면에 나오지 않는다(templates/blocks/heading_block.html:6-15)
            {"type": "heading_block", "value": {"heading_text": "Heading default", "size": ""}},
            {"type": "paragraph_block", "value": '<p>Plain <b>bold</b> and <a href="https://example.com/rye">a rye link</a>.</p>'},
            {"type": "image_block", "value": {"image": image.pk, "caption": "Fresh rye", "attribution": "Bakery photo"}},
            {"type": "block_quote", "value": {"text": "Bread is life.", "attribute_name": "A Baker"}},
            {"type": "embed_block", "value": "https://video.example/watch?v=1"},
        ]
        publish_child("/home/", "base.StandardPage", title="Blocks", slug="blocks", body=json.dumps(body))
        page = self.screen("/blocks/")
        self.assertMatchesOriginal("B10", {
            "제목": [[level, text] for level, text, region in page.headings if region == "main"],
            "글": page.chunks_in("main"),
            "링크": page.links_in("main"),
            "그림 크기": image_sizes(page.images_in("main")),
            "영상": [src for src, region in page.iframes if region == "main"],
        })

    def test_b11_footer_breadcrumb_meta(self):
        """푸터 문구, 브레드크럼, 페이지별 제목 · 설명 메타 태그"""
        self.assertMatchesOriginal("B11", {
            "푸터": {"글": self.screen("/").chunks_in("footer"), "링크": self.screen("/").links_in("footer")},
            "브레드크럼(빵 상세)": self.screen("/breads/anpan/").links_in("before"),
            "브레드크럼(블로그 글)": self.screen("/blog/wild-yeast/").links_in("before"),
            "제목과 설명": {
                url: [self.screen(url).title, self.screen(url).meta_description]
                for url in ["/", "/breads/", "/breads/anpan/", "/locations/reykjavik/", "/blog/wild-yeast/", "/about/"]
            },
        })

    def test_b12_search_paging_and_messages(self):
        """검색 화면의 나머지 동작: 10건씩 나눔, 결과 유형 라벨, 「결과 없음」 · 「검색어 없음」 문구"""
        # 10건씩을 넘기려면 결과가 11건 이상이어야 한다
        for i in range(1, 12):
            publish_child("/home/breads/", "breads.BreadPage", title=f"Paging Loaf {i:02d}", slug=f"paging-loaf-{i:02d}")

        def look(url):
            page = self.screen(url)
            return {"글": page.chunks_in("main"), "링크": page.links_in("main")}

        # 원본 버그(지킴): 결과 화면에 페이지 이동 링크가 없다(2쪽은 주소에 ?page=2를 넣어야 본다)
        self.assertMatchesOriginal("B12", {
            "loaf 1쪽": look("/search/?q=loaf"),
            "loaf 2쪽": look("/search/?q=loaf&page=2"),
            "loaf 없는 쪽 99": look("/search/?q=loaf&page=99"),
            "loaf 숫자 아닌 쪽": look("/search/?q=loaf&page=abc"),
            "결과 없음": look("/search/?q=zzzzqx"),
            "검색어 없음": look("/search/?q="),
            "q 없이": look("/search/"),
        })

    def test_b13_open_status_rule(self):
        """영업 상태 판정 규칙: 현재 시각 · 요일로 열림/닫힘 계산 (시각 고정)"""
        # 원본 버그(지킴): 시간대 없는 서버 시각(datetime.now())으로 판정한다
        observed = {}
        for name, when in OPEN_RULE_TIMES.items():
            with frozen_time(when):
                observed[name] = {url: status_sentence(self.screen(url)) for url in LOCATIONS}
        self.assertMatchesOriginal("B13", observed)

    # ---------------------------------------------------------------- C. 화면에 바로 안 보이는 결과

    def test_c1_contact_saved(self):
        """문의 제출이 DB에 저장되고 관리자의 폼 제출 목록에 쌓인다"""
        before = submissions().count()
        self.contact_post(CONTACT)
        after = submissions()
        self.assertMatchesOriginal("C1", {
            "늘어난 수": after.count() - before,
            "저장된 값": submission_data(after.last()),
            "저장된 화면": after.last().page.title,
        })

    def test_c2_contact_email(self):
        """문의 이메일 발송(from · to · subject 설정대로)"""
        mail.outbox = []
        self.contact_post(CONTACT)
        self.assertMatchesOriginal("C2", [
            {"제목": m.subject, "보낸이": m.from_email, "받는이": m.to, "본문": m.body.splitlines()}
            for m in mail.outbox
        ])

    def test_c3_contact_validation(self):
        """문의 입력 검증: 필수 표시(*)와 항목별 오류 문구, 감사 문구(thank_you_text)"""
        form = self.screen("/contact-us/")
        # 원본 버그(지킴): 오류 문구는 Subject 칸 것만 보인다(templates/base/form_page.html:29-31).
        # 그래서 빈 값이면 「This field is required.」가 한 번만, 잘못된 메일이면 오류 문구가 없다
        empty = Screen.of(self.contact_post({}))
        bad_mail = Screen.of(self.contact_post({**CONTACT, "Your Email": "not-an-email"}))
        thanks = Screen.of(self.contact_post(CONTACT))
        self.assertMatchesOriginal("C3", {
            "폼 칸": form.form_fields(),
            "폼 글": form.chunks_in("main"),
            "빈 값으로 보내면": empty.chunks_in("main"),
            "잘못된 메일로 보내면": bad_mail.chunks_in("main"),
            "감사 글": thanks.chunks_in("main"),
        })

    def test_c4_search_stats(self):
        """검색 통계 기록(검색어 · 조회수)"""
        before = search_hits()
        self.client.get("/search/?q=bread")
        self.client.get("/search/?q=bread")
        self.client.get("/search/?q=Yeast")
        self.client.get("/search/?q=")
        self.assertMatchesOriginal("C4", {"전": before, "후": search_hits()})

    def test_c5_image_renditions(self):
        """이미지 렌디션(템플릿마다 쓰는 자른 크기, 예: fill-1920x600)이 깨지지 않는다"""
        urls = ["/", "/blog/", "/blog/wild-yeast/", "/breads/", "/breads/anpan/",
                "/locations/", "/locations/reykjavik/", "/gallery/"]
        self.assertMatchesOriginal("C5", {url: image_sizes(self.screen(url).images_in()) for url in urls})

    def test_c6_redirects(self):
        """옛 주소 → 새 주소 리다이렉트"""
        redirect = model("wagtailredirects.Redirect")
        redirect.objects.create(old_path="/old-breads", redirect_page=page_at("/home/breads/"), is_permanent=True)
        redirect.objects.create(old_path="/old-blog", redirect_link="https://example.com/blog", is_permanent=False)
        observed = {}
        for path in ["/old-breads", "/old-breads/", "/old-blog", "/old-blog/"]:
            response = self.client.get(path)
            observed[path] = {"상태": response.status_code, "이동할 곳": response.get("Location")}
        observed["/old-breads/ 따라가면"] = self.screen("/old-breads/").title
        self.assertMatchesOriginal("C6", observed)

    # ---------------------------------------------------------------- D. 외부 연동 API와 접점

    def test_d1_api_images_documents(self):
        """/api/v2/images/, /api/v2/documents/ 응답도 그대로다"""
        first = self.json_of("/api/v2/images/?limit=20&offset=0")
        total = first["본문"]["meta"]["total_count"]
        images = [first] + [self.json_of(f"/api/v2/images/?limit=20&offset={o}") for o in range(20, total, 20)]
        first_id = first["본문"]["items"][0]["id"]
        self.assertMatchesOriginal("D1", {
            "이미지 목록": images,
            "이미지 상세(첫 번째)": self.json_of(f"/api/v2/images/{first_id}/"),
            "문서 목록": self.json_of("/api/v2/documents/"),
        })

    def test_d2_sitemap(self):
        """/sitemap.xml"""
        response = self.client.get("/sitemap.xml")
        body = response.content.decode("utf-8")
        self.assertMatchesOriginal("D2", {
            "상태": response.status_code,
            "loc": re.findall(r"<loc>([^<]*)</loc>", body),
            "lastmod": re.findall(r"<lastmod>([^<]*)</lastmod>", body),
        })

    def test_d3_document_download(self):
        """/documents/… 파일 다운로드 주소"""
        document = model("wagtaildocs.Document").objects.create(
            title="Price list", file=ContentFile(b"Rye 4.50\nAnpan 2.00\n", name="price-list.txt"),
        )
        response = self.client.get(document.url)
        content = b"".join(response.streaming_content) if response.streaming else response.content
        self.assertMatchesOriginal("D3", {
            "주소": document.url,
            "상태": response.status_code,
            "내용": content.decode("utf-8"),
            "내려받기 머리": response.get("Content-Disposition"),
            "형식": response.get("Content-Type"),
        })

    def test_d4_google_maps_script(self):
        """Google Maps 키와 외부 스크립트 로드"""
        self.assertMatchesOriginal("D4", {
            url: [src for src in self.screen(url).scripts if "maps.googleapis.com" in src] for url in LOCATIONS
        })

    def test_d6_languages(self):
        """다국어(영어 · 독일어 · 아랍어) — 화면에 언어 전환은 없다. 지금 동작을 지킨다"""
        # 원본 버그(지킴): <html>에 lang 속성이 없다(아랍어 RTL 표시도 없다)
        pages = self.client.get("/api/v2/pages/?limit=20").json()["items"]
        self.assertMatchesOriginal("D6", {
            "API의 locale": sorted({p["meta"].get("locale") for p in pages}, key=str),
            "/de/": self.client.get("/de/").status_code,
            "/ar/": self.client.get("/ar/").status_code,
            "홈의 html lang": self.screen("/").html_lang,
        })

    # ---------------------------------------------------------------- E. 의문점(결정 전) 중 유저가 쓰는 길

    def test_e1_search_without_slash(self):
        """/search(헤더 검색 폼의 주소, 슬래시 없음)가 /search/로 이어진다"""
        # 원본 버그(지킴): 헤더 폼은 /search로 보내고 CommonMiddleware가 /search/로 옮겨 준다
        response = self.client.get("/search?q=bread")
        self.assertMatchesOriginal("E1", {"상태": response.status_code, "이동할 곳": response.get("Location")})
