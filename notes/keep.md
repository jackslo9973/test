# 지킬 기능 체크리스트 — Wagtail 8.1 · Django 6 · Python 3.12 업그레이드

`notes/request.md`의 "유지할 기능"(A)에, 코드를 읽고 찾은 빠진 기능(B~D)을 합쳤다.
근거는 `bakerydemo/` 안의 `파일:줄`이다. 앱을 실행해 확인한 것이 아니라 코드를 읽고 정리한 것이므로, 각 항목은 올린 뒤 화면과 응답으로 직접 확인해야 한다.

## A. 요청 원문 (request.md)

- [ ] 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
- [ ] 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다
- [ ] 빵: 빵마다 원산지와 종류가 보인다
- [ ] 매장: 영업시간과 영업 상태 문구가 보인다
- [ ] 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
- [ ] 문의: 문의를 보내면 감사 화면이 뜬다
- [ ] 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다
- [ ] 데이터: DB의 페이지와 이미지가 그대로다

## B. 추가 — 사용자 화면

- [ ] 홈 화면 본문: 히어로(이미지·소개 문구·CTA 링크), 프로모 블록, 추천 섹션 3개(자식 페이지를 각각 4·3·6개까지) — `templates/base/home_page.html:7-122`, `base/models.py:134`
- [ ] 블로그 상세: 저자 이름·사진, 게시일, 본문, 하단 태그 링크 — `templates/blog/blog_page.html:16-40`, `blog/models.py:95`(authors), `blog/models.py:110`(get_tags)
- [ ] 블로그 태그 목록과 태그 URL(`<블로그>/tags/<slug>/`), 없는 태그는 안내 메시지와 함께 인덱스로 이동 — `blog/models.py:181-183`, `templates/blog/blog_index_page.html:8-22`, `templates/includes/messages.html:1-9`
- [ ] 블로그 글이 없을 때 안내 문구 — `blog_index_page.html:48-52`
- [ ] 빵 상세의 재료 목록 — `templates/breads/bread_page.html:44-57`, `breads/models.py:123`
- [ ] 빵 목록: 최초 게시일 내림차순, 12개씩 페이지 나눔 — `breads/models.py:182-184`, `breads/models.py:197`
  - 주의: 페이지 이동 막대는 `breads.paginator.count > 1`일 때 보인다(`breads_index_page.html:41`). `count`는 전체 항목 수라서 빵이 2개 이상이면 항상 보인다. 올린 뒤 동작이 같은지 비교할 것
- [ ] 매장 목록: 이름순, 주소와 지도 링크 버튼 — `templates/locations/locations_index_page.html:16-29`, `locations/models.py:117`
- [ ] 매장 상세: 주소, Google 지도와 마커(위도·경도) — `templates/locations/location_page.html:74-109`, `locations/models.py:203-204`
- [ ] 일반 페이지(StandardPage)와 갤러리 페이지(컬렉션 이미지 그리드) — `templates/base/standard_page.html`, `templates/base/gallery_page.html:16`, `templates/tags/gallery.html:3-11`
- [ ] 본문 블록 5종: 제목·문단·이미지(캡션/출처)·인용문·영상 임베드 — `base/blocks.py`, `templates/blocks/*`
- [ ] 푸터 문구, 브레드크럼, 페이지별 제목·설명 메타 태그 — `base/templatetags/navigation_tags.py:79-102`, `templates/includes/footer.html:32`, `templates/includes/head.html:11-23`
- [ ] 검색 화면의 나머지 동작: 10건씩 나눔, 결과 유형 라벨, "결과 없음"·"검색어 없음" 문구 — `search/views.py:48`, `templates/search/search_results.html:14-37`
  - 주의: 템플릿에 페이지 이동 막대가 없다(11번째 결과부터는 `?page=2`를 직접 입력). "그대로"인지 "고칠 것"인지 정할 것
  - 주의: 운영에서 Elasticsearch를 쓰면 대상이 전체 페이지로 넓어지고, 블로그·매장이 아닌 결과는 모두 "Bread"로 표시된다
- [ ] 영업 상태 판정 규칙: 현재 시각·요일로 열림/닫힘 계산 — `locations/models.py:185-197`
  - 주의: `datetime.now()`를 쓰는 timezone naive 방식. `USE_TZ=True`인 Django 6에서 시간대 처리가 달라질 수 있으니, 문구뿐 아니라 판정 결과를 확인할 것

## C. 추가 — 화면에 바로 안 보이는 결과

- [ ] 문의 제출이 DB에 저장되고 관리자의 폼 제출 목록에 쌓인다 — `base/models.py:342`(AbstractEmailForm)
- [ ] 문의 이메일 발송(from·to·subject 설정대로) — `base/models.py:360-366`
  - 주의: 지금 설정은 `console` 백엔드라 실제 발송은 안 된다(`settings/dev.py:5`, `settings/production.py:31`). 운영에서 실제 발송을 쓴다면 같은 설정이 유지돼야 한다
- [ ] 문의 입력 검증: 필수 표시(`*`)와 항목별 오류 문구, 감사 문구(`thank_you_text`) — `templates/base/form_page.html:22-50`, `templates/base/form_page_landing.html:10`
- [ ] 검색 통계 기록(검색어·조회수) — `search/views.py:38-41`
- [ ] 이미지 렌디션(템플릿마다 쓰는 자른 크기, 예: `fill-1920x600`)이 깨지지 않는다 — 각 `templates/**/*.html`의 `{% image %}`
- [ ] 옛 주소 → 새 주소 리다이렉트 — `settings/base.py:46`, `settings/base.py:87`

## D. 추가 — 외부 연동 API와 접점

- [ ] `/api/v2/images/`, `/api/v2/documents/` 응답도 그대로다 — `api.py:13-15`
- [ ] `/sitemap.xml` — `urls.py:22`
- [ ] `/documents/…` 파일 다운로드 주소 — `urls.py:18`
- [ ] Google Maps 키와 외부 스크립트 로드 — `settings/base.py:176`, `location_page.html:109`
- [ ] 운영 검색 서버(Elasticsearch)와 저장소(S3·GCS) 연동 — `settings/production.py:48-90`, `settings/production.py:94-104`
  - 확인 필요: 업그레이드 대상 Wagtail이 Elasticsearch 5 백엔드를 지원하지 않을 가능성이 크다(추정)
- [ ] 다국어(영어·독일어·아랍어) — `settings/base.py:189-196`
  - 화면에 언어 전환 링크는 없다. 번역 페이지가 DB에 있다면 주소와 RTL(아랍어) 표시를 확인할 것

## E. 넣을지 확인 후 결정 (기능이 아니라 현재 코드의 의문점)

- [ ] `/search`(슬래시 없음, `templates/includes/header.html:15`)와 `search/`(슬래시 있음, `urls.py:20`)가 다르다. 지금은 `CommonMiddleware`가 맞춰 준다. Django 6에서도 같은지 확인
- [ ] `templates/search/search_box.html`은 입력 이름이 `query`라 뷰가 읽는 `q`와 맞지 않는다. 이 파일이 쓰이는지 확인하지 못했다
- [ ] `form_page.html`은 `page.intro`를 그리지만 `FormPage`에는 `intro` 필드가 없다(`base/models.py:342-351`). 지금도 안 보이는 기능
- [ ] `/__debug__/`가 항상 열려 있다(`urls.py:24`). 기능이 아니라 정리 대상

## 검증 방법 제안

- 올리기 전에 `bakerydemo/base/fixtures/bakerydemo.json`을 로드한 상태에서 주요 URL의 HTML과 `/api/v2/*` JSON을 저장해 두고, 올린 뒤 같은 URL과 비교한다
- 우선순위: 문의 저장·메일 발송, 이미지 렌디션, 매장 영업 판정(화면에 잘 안 드러나는데 올릴 때 깨지기 쉬운 곳)
