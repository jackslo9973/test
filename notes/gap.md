# 올리기를 막는 것과 깨질 위험 — Wagtail 8.1 · Django 6 · Python 3.12

조사일: 2026-12-15. 고치거나 설치한 것 없이, 읽기만 하는 명령으로 조사했다.

- **설치된 판**: `py -3.13 ..\setup\kituv.py pip list -p .venv`로 확인했다. 안내받은 `py -3.12`는 이 PC의 `py` 실행기에 3.12가 등록돼 있지 않아 실패했다.
- **DB 기준값**: `bakerydemodb`를 읽기 전용으로 열어 셌다.
- **판별 근거**: 패키지 범위는 `.venv`의 패키지 정보(METADATA)와 PyPI에서, 제거·변경 시점은 공식 문서에서 확인했다.
- **「추측」**: 직접 확인하지 못한 것이다.

**결론**: 판 셋은 따로 올릴 수 없다. 아래 표에서 "막음"으로 표시한 줄을 한꺼번에 풀어야 앱이 뜬다.

- Wagtail 2.16은 Django 3.2·4.0, Python 3.7~3.10까지만 지원한다.
- Django 6.0은 Python 3.12 이상이 필요하다.
- Django 6.0을 지원하는 Wagtail은 7.2부터다.

## 근거 약호

| 약호 | 출처 |
|---|---|
| 지원표 | Upgrading Wagtail 지원 표 — https://docs.wagtail.org/en/stable/releases/upgrading.html |
| W3.0 · W4.0 · W5.0 · W5.1 · W6.0 · W8.0 · W8.1 | Wagtail 릴리스 노트 — `https://docs.wagtail.org/en/stable/releases/<판>.html` |
| D5.0 · D5.1 · D6.0 | Django 릴리스 노트 — `https://docs.djangoproject.com/en/dev/releases/<판>/` |
| PyPI | pypi.org의 패키지 정보와 파일 목록 |
| venv | `.venv`의 패키지 정보(METADATA) |
| DB | `bakerydemodb`를 읽기 전용으로 조회한 결과 |

## 표

경로는 `bakerydemo/` 기준이다. 단, `requirements/`, `runtime.txt`, `Dockerfile`, `manage.py`, `../setup/`은 저장소 루트 기준이다.

| # | 구분 | 무엇 | 근거 | 요구 범위 / 영향 | 판정 | 관련 keep.md 기능 | 확인 |
|---|---|---|---|---|---|---|---|
| P1 | 패키지 | Wagtail 판 고정 | `requirements/base.txt:3` `wagtail>=2.16,<2.17`, venv 2.16.3 | Wagtail 8.1은 `Django>=5.2`, Python `>=3.11`을 요구함(PyPI). 지원표 8.1 행은 Django 5.2·6.0·6.1, Python 3.11~3.15 | **막음** | 전부 | 확인 |
| P2 | 패키지 | Django 판 고정 | `requirements/base.txt:1` `Django>=4.0,<4.1`, venv 4.0.10 | Wagtail 2.16이 `Django<4.1,>=3.2`를 요구함(venv). Django 6.0은 Python `>=3.12`(D6.0, PyPI). Django 6.0을 지원하는 Wagtail은 7.2부터(지원표) | **막음** | 전부 | 확인 |
| P3 | 패키지 | Python 판 | `runtime.txt:1` 3.10.2, `Dockerfile:1` `:33` 3.9, venv 3.10.22 | Wagtail 2.16은 Python 3.10까지(지원표). Django 6.0은 3.12 이상(D6.0). Wagtail 8.1은 3.10 지원을 뺌(W8.1) | **막음** | 전부 | 확인 |
| P4 | 패키지 | `wagtailfontawesome` | `requirements/base.txt:4` `<1.2`. 설치본 1.1.4와 최신 1.2.1(2020-01-20) 모두 `wagtail_hooks.py:2` `from pkg_resources import`, `:11-13` `from wagtail.core import hooks` | 패키지 정보에는 `wagtail>=1.4.0`만 있고 상한이 없어서 설치는 되지만 import가 실패함. `wagtail.core`는 W5.0에서 제거됨 | **막음** | 모든 페이지의 아이콘(T1). Wagtail hook을 불러올 때 앱 전체가 멈출 수 있음 | import 경로는 확인(최신판도 내려받아 읽음). 공개 화면에서도 hook을 불러오는지는 추측 |
| P5 | 패키지 | `setuptools`(`pkg_resources`) 의존 | `../setup/lock-2022.txt:2` "setuptools==81.0.0이 있어야 2022 원본 서버가 뜬다" | 새 3.12 가상환경에는 setuptools가 기본으로 없을 수 있음. 있어도 `pkg_resources`가 빠진 판이면 P4가 실패함 | 막음(P4와 묶임) | P4와 같음 | 추측 |
| P6 | 패키지 | django-debug-toolbar | `requirements/base.txt:5` `<4`, venv 3.8.1. 항상 불러오는 곳: `settings/base.py:66` `:78`, `urls.py:5` `:24` | 3.8.1의 지원 표기는 Django 3.2·4.0·4.1(PyPI). 최신 9.0.0은 `django>=5.2`(PyPI) | **막음** | 전부(공통 설정이라 운영에서도 불러옴) | 표기는 확인. Django 6에서 실제로 실패하는지는 추측 |
| P7 | 패키지 | Wagtail이 끌고 오는 의존성 | venv 대 Wagtail 8.1 요구(PyPI): taggit 2.1.0 → `>=5.0`, modelcluster 5.3 → `>=6.5`, treebeard 4.7.1 → `>=4.8`, DRF 3.15.1 → `>=3.18`, django-filter 21.1 → `>=23.3`, bs4 4.9.3 → `>=4.13.3`, Willow 1.4.1 → `>=1.11[heif]`, draftjs_exporter 2.1.7 → `>=7.3` | `requirements`에 고정돼 있지 않아 새 가상환경에서는 자동으로 풀림. 새로 생기는 의존성: django-tasks, modelsearch, laces, django-ninja, pydantic, swapper, permissionedforms. 지금 `.venv`는 다시 쓸 수 없음 | 위험 낮음 | 블로그 태그(taggit), API(DRF) | 확인 |
| P8 | 패키지 | Pillow | venv 9.5.0. Wagtail 2.16이 `Pillow<10.0.0`을 요구함(venv). Wagtail 8.1은 `Pillow>=9.1.0`(PyPI) | Pillow 9.5.0에는 cp312 **Windows** 설치 파일이 있음(PyPI 파일 목록). 교안 7쪽의 "3.12용 설치 파일 없음"은 Windows에서는 틀림. Linux와 macOS용 cp312 파일은 없어서 Docker(Linux) 빌드에서는 막힘 | Windows는 막지 않음. Docker는 막음 | 이미지, 렌디션 | 확인 |
| P9 | 패키지 | elasticsearch 5 | `requirements/production.txt:2` `elasticsearch==5.5.3` | ES5·6 백엔드는 W5.1에서 폐기 예고, W6.0에서 제거됨. ES 7이나 8로 먼저 올려야 함 | **막음**(운영에 `ELASTICSEARCH_ENDPOINT`가 있을 때) | 운영 검색 | 확인 |
| P10 | 패키지 | whitenoise | `requirements/production.txt:7` `>=5.0,<5.1` | 최신 6.12의 지원 표기는 Django 4.2~6.0(PyPI). 5.0이 Django 6에서 도는지 | 위험(운영) | 정적 파일(☰ 메뉴의 JS 포함) | 추측 |
| P11 | 패키지 | django-storages | `requirements/production.txt:10` `>=1.8,<1.9` | 최신 1.14.6의 지원 표기도 Django 5.1까지라 Django 6 지원이 표기돼 있지 않음(PyPI) | 위험(운영) | S3·GCS 이미지 저장 | 표기는 확인. 동작은 추측 |
| P12 | 패키지 | dj-database-url | `requirements/production.txt:4` `==0.4.1` | 최신 3.1.2는 Django 6 지원 표기가 있음(PyPI). 0.4.1이 만드는 엔진 이름이 맞는지 | 위험(운영) | 운영 DB 접속 | 추측 |
| P13 | 패키지 | django-redis | `requirements/production.txt:14` `==5.2.0` | 최신 7.0.0은 `Django<7.0,>=5.2`(PyPI) | 위험(운영) | 운영 캐시 | 5.2.0이 Django 6에서 도는지는 추측 |
| P14 | 패키지 | boto3, botocore, google-cloud-storage, aws-requests-auth | `requirements/production.txt:8` `:9` `:12` `:13`(2019년 판) | Python 3.12에서 설치되고 동작하는지 | 위험(운영) | S3·GCS, ES 인증 | 추측 |
| C1 | 코드 | `wagtail.core` 경로 | `settings/base.py:60`, `urls.py:9`, `base/blocks.py:3`, `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9` `:11`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8` | W3.0에서 `wagtail`로 이름이 바뀌었고, W5.0에서 이전 경로가 제거됨 | **막음** | 전부(앱이 뜨지 않음) | 확인 |
| C2 | 코드 | 마이그레이션 16개의 `wagtail.core` import | 예: `base/migrations/0001_initial.py`, `0002_auto_20170329_0055.py`, `locations/migrations/0003_auto_20170329_0055.py` | 위와 같음. `migrate`와 `test`가 import 단계에서 실패함. W3.0이 안내하는 자동 변환 도구 `wagtail updatemodulepaths`가 8.1에도 남아 있는지는 모름 | **막음** | 데이터, 전부 | import 실패는 확인. 도구가 남아 있는지는 추측 |
| C3 | 코드 | 이전 패널 API | `base/models.py:8` `:19`, `blog/models.py:13` `:16` `:18`, `breads/models.py:7` `:14`, `locations/models.py:10` `:13` | W3.0에서 `wagtail.admin.panels`로 이름이 바뀜. W5.0에서 `edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`이 제거됨 | **막음** | 전부(관리 화면 코드지만 모델을 import할 때 실패함) | 확인 |
| C4 | 코드 | `wagtail.contrib.modeladmin` | `settings/base.py:57`, `base/wagtail_hooks.py:1-2` `:71-72` | W5.1에서 폐기 예고, W6.0에서 제거됨. 대안인 별도 패키지 `wagtail-modeladmin` 2.5.0은 `Wagtail>=7.0`을 요구하고 Wagtail 8을 지원한다고 표기함(PyPI) | **막음** | 없음(관리 화면). 다만 앱 전체가 뜨지 않음 | 확인 |
| C5 | 코드 | 검색 기록 `Query` | `search/views.py:6` `:38-41` | W5.0에서 `wagtail.contrib.search_promotions`로 옮겨짐. W6.0에서 "`wagtail.search`에 더 이상 없음" | **막음** | 검색, 검색 통계 | 확인 |
| C6 | 코드 | DB 검색 백엔드 설정 | `settings/base.py:181` `wagtail.search.backends.database`, `:182` `'INDEX'` | W8.0에서 `WAGTAILSEARCH_BACKENDS`의 `INDEX`가 `INDEX_PREFIX`로 바뀜. Wagtail 8.1은 `modelsearch` 패키지에 의존함(PyPI). 백엔드 경로와 검색 결과가 그대로인지 | 위험 높음 | 검색(글·빵·매장), 결과 수와 라벨 | 추측 |
| C7 | 코드 | Elasticsearch 설정 | `settings/production.py:51` `RequestsHttpConnection`, `:54` `elasticsearch5`, `:62` | ES5 백엔드는 W6.0에서 제거됨. `RequestsHttpConnection`은 elasticsearch-py 8에 없는 것으로 앎 | **막음**(운영 ES를 쓸 때) | 운영 검색 | 백엔드는 확인. 연결 클래스는 추측 |
| C8 | 코드 | 정적 파일과 업로드 저장소 설정 | `settings/production.py:92` `STATICFILES_STORAGE`, `:101` `:110` `DEFAULT_FILE_STORAGE` | D5.1에서 두 설정이 제거됨. 남아 있을 때 오류 없이 무시되는지(압축된 정적 파일과 S3·GCS가 조용히 꺼지는지) | 위험(운영) | 정적 파일(☰ 메뉴의 JS), 이미지 저장 | 제거는 확인. 무시되는 방식은 추측 |
| C9 | 코드 | `BASE_URL` | `settings/dev.py:8`, `settings/production.py:34` | W5.0에서 "더 이상 인식하지 않음". `WAGTAILADMIN_BASE_URL`로 바꿔야 함 | 위험 낮음 | 없음(관리자 알림 메일의 링크) | 확인 |
| C10 | 코드 | `USE_L10N` | `settings/base.py:152` | D5.0에서 제거됨. 남아 있을 때 오류가 나는지 무시되는지는 문서에 없음 | 위험 낮음 | 날짜 표기(블로그 게시일) | 추측 |
| C11 | 코드 | `DEFAULT_AUTO_FIELD` | `settings/base.py:91` `AutoField` | D6.0에서 기본값이 BigAutoField로 바뀜. 이미 명시돼 있어 영향 없음 | 안전 | 데이터 | 확인 |
| C12 | 코드 | 문의 메일 발송 | `base/models.py:342` `:360-366`. 프로젝트 코드는 `send_mail`을 직접 부르지 않음(검색 결과 없음) | D6.0의 메일 함수 위치 인자 폐기는 Wagtail 내부만 해당함. W8.0의 `submissions_list_view_class`는 쓰지 않음. 메일 본문 형식이 판마다 달라지는지 | 위험 중 | 문의 저장과 메일 | 직접 호출이 없다는 것은 확인. 본문 형식은 추측 |
| C13 | 코드 | 블로그 태그 경로 | `blog/models.py:181-183` `@route(r'^tags/…')` | W4.0에서 `route`가 `re_path`로 연결되며 계속 지원됨 | 위험 낮음 | 블로그 태그 필터, 없는 태그 리다이렉트 | 확인 |
| C14 | 코드 | 외부 API v2 | `api.py:13-15`, `urls.py:23`. `api_fields` 지정이 없어 기본 필드만 나감 | W8.1에서 v2 응답 형식은 그대로이고, 8.2부터 폐기 경고, 9.0에서 제거 예정. W8.0에서 v2의 리치텍스트를 HTML로 직렬화하도록 바뀜. 기본 필드(`meta` 등)의 값이 같은지 | 위험 중 | `/api/v2/pages/` 항목 이름과 값, images·documents | 형식 유지는 확인. 값이 같은지는 추측 |
| C15 | 코드 | 영업 상태 판정 | `locations/models.py:185-197` `datetime.now()`, `settings/base.py:148` `TIME_ZONE='UTC'` | 판을 올려도 로직은 그대로임. 테스트할 때는 시각을 고정해야 함 | 위험 낮음 | 매장 영업 상태 문구 | 확인 |
| C16 | 코드 | `django-dotenv` | `manage.py:5` `:9`, `bakerydemo/wsgi.py:12` `:16`. 패키지는 `os`, `re`, `sys`, `warnings`만 import함 | Python 3.12에서 막힐 import 없음 | 안전 | 없음 | 확인 |
| T1 | 템플릿 | FontAwesome 태그 | `templates/includes/head.html:30-31` `{% load wagtailfontawesome %}{% fontawesome_css %}`, 아이콘 클래스 `includes/footer.html:10-27`, `tags/breadcrumbs.html:11` | P4 패키지를 빼면 모든 페이지에서 `{% load %}`가 실패함. 패키지를 남기면 import가 실패함(P4) | **막음** | 모든 화면(메뉴, 푸터, 브레드크럼) | 의존 관계는 확인. 빼면 오류가 난다는 것은 Django 동작 기준 |
| T2 | 템플릿 | Wagtail 템플릿 태그 | `image`, `pageurl`, `richtext`, `wagtailuserbar` 사용처: 예 `templates/base.html:8`, `base/home_page.html:7` `:16` | 8.1에서도 이름과 출력이 같은지. W8.0의 `construct_wagtail_userbar` 변경은 이 프로젝트에 해당 hook이 없어 영향 없음 | 위험 낮음 | 홈, 목록, 상세 전부 | 출력이 같은지는 추측 |
| T3 | 템플릿 | 이미지 렌디션 | 예: `home_page.html:7` `fill-1920x600`, `blog_index_page.html:30`, `tags/gallery.html:4` | Willow 1.4 → 1.11 이상, Pillow 9.5 → 최신. 다시 만들어진 렌디션의 크기와 화질이 달라 "화면이 원본과 같다"를 판정할 때 영향을 줌 | 위험 중 | 이미지 렌디션, 화면 비교 | 추측 |
| F1 | 프런트 | ☰ 메뉴 JS | `templates/base.html:42-43`(jQuery 1.12.4, bootstrap 3.3.7), `includes/header.html:8` | Wagtail이나 Django와 무관한 정적 파일이라 올리기 자체로는 안 깨짐. C8(운영 정적 파일 설정)이 깨질 때만 영향 | 위험 낮음 | 메뉴(☰), 드롭다운 | 확인 |
| F2 | 프런트 | 아이콘 글꼴 공급원 | 패키지의 `templatetags/wagtailfontawesome.py:15`가 `wagtailfontawesome/css/fontawesome.css`를 링크함 | P4 패키지를 바꾸면 이 CSS와 글꼴 파일을 다른 방법으로 넣어야 함 | 위험 높음 | 푸터 SNS 아이콘, 브레드크럼 홈 아이콘 | 확인 |
| F3 | 프런트 | 관리 화면 아이콘 이름 | `base/wagtail_hooks.py:43` `:51` `:64`, `base/blocks.py:48` `:59` `:66`(`fa-*`) | 관리 화면의 아이콘이 비어 보일 수 있음. 범위 밖 | 범위 밖 | 없음 | 추측 |
| D1 | 데이터 | StreamField가 TEXT 컬럼 | DB: `base_homepage.body`의 타입이 `TEXT`. 모델: `base/models.py:124` `:174` `:306` `:350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142` | W5.0에서 TextField 기반 StreamField의 이전이 필수가 됨(W6.0에서 이 인자는 효과 없음). 한 번에 올리면 JSON으로 바꾸는 마이그레이션 중에 본문이 보존되는지 | 위험 높음 | 본문 블록 5종, 모든 페이지 본문, 데이터 | 컬럼 타입은 확인. 변환 결과는 추측 |
| D2 | 데이터 | 페이지 권한 구조 | DB: `wagtailcore_grouppagepermission`에 `permission_type` 컬럼 | W5.1에서 `permission` 외래키로 바뀌고, W6.0에서 `permission_type`이 제거됨. 그 사이의 데이터 이전 마이그레이션을 건너뛰지 않는지 | 위험 중 | 데이터(관리 권한) | 구조는 확인. 이전 과정은 추측 |
| D3 | 데이터 | 검색 기록 데이터 | DB: `wagtailsearch_query` 3건 | W5.0에서 모델이 옮겨짐. 일일 조회수는 관리 명령으로 복사하라고 안내함. 복사하지 않으면 통계가 사라짐 | 위험 중 | 검색 통계 | 이전 필요는 확인. 결과는 추측 |
| D4 | 데이터 | 초기 데이터 fixture | `base/fixtures/bakerydemo.json:1142` `wagtailsearch.query`, `:1451` `:1458` `permission_type`, 이를 쓰는 곳 `load_initial_data.py:41` | 두 모델과 필드가 W5.0과 W6.0에서 옮겨지거나 제거됨. 8.1에서 `loaddata`가 실패함 | **막음**(fixture로 테스트 DB를 만들 때) | 데이터, 테스트 기준값 | 모델 변경은 확인. 실패는 실행하지 않아 미확인 |
| D5 | 데이터 | 한 번에 올리기 | 지원표 문서: 기능 판을 하나씩 올리길 권장하며, 스키마 변경이 한꺼번에 많으면 makemigrations가 "실패하기 쉽다"고 함 | AGENT.md의 "목표 판으로 한 번에" 방식과 충돌함. 막히면 기준점으로 돌아가 판을 나눠 올려야 함 | 위험 높음 | 데이터, 전부 | 확인 |
| D6 | 데이터 | 비교 기준값 | DB: 페이지 31개(모두 live), 이미지 37개, 렌디션 15개, 문의 제출 1건, 검색 기록 3건. fixture도 페이지 31개, 이미지 37개 | 완료 조건의 "페이지와 이미지 수"를 비교할 기준. 문의 1건과 검색 기록 3건도 보존 대상 | 기준 | 데이터, 문의 저장, 검색 통계 | 확인 |
| — | keep.md | 개별 위험을 못 찾은 기능 | 빵 원산지·종류·재료, 빵 목록 정렬·페이지, 블로그 순서, 매장 영업시간·목록·지도, 갤러리, 푸터 문구, `/sitemap.xml`, `/documents/`, 리다이렉트, 다국어 | 코드상 Wagtail이나 Django 변경과 직접 닿는 곳을 찾지 못함. C1~C4, P4, T1이 풀리기 전에는 앱이 뜨지 않으므로 이 기능들도 그때까지는 함께 멈춤 | 공통 막음 외에는 위험 낮음 | 해당 기능 | 추측(실행하지 않음) |

## 올리기 전에 정할 것

- **아이콘(P4·T1·F2)**: 패키지를 다른 것으로 바꿀지, CSS와 글꼴을 직접 넣을지.
- **modeladmin(C4)**: `wagtail-modeladmin` 패키지로 갈지, snippets로 옮길지.
- **fixture(D4)**: 새 구조로 고칠지, 테스트에서는 지금 DB 사본을 쓸지.

## 판을 올리기 전에 테스트로 고정할 것

- 위험이 높은 것: C6 검색, D1 본문
- 오류 없이 조용히 바뀔 수 있는 것: C14 API 값, T3 렌디션, C8 운영 저장소
