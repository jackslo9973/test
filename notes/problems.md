# 문제 기록 초안 — Wagtail 8.1 · Django 6 · Python 3.12 올리기

작성일: 2026-12-15. `notes/gap.md`의 차이 분석을 문제 단위로 묶은 **초안**이다. 무엇을 올릴지는 사용자가 고른다.

- **문제로 올린 기준**: 올리기를 막는 줄, `notes/keep.md`의 기능을 깨뜨릴 수 있는 줄
- **gap 줄 번호**: `notes/gap.md` 표의 `#` 열(P·C·T·F·D)이다. 근거의 `파일:줄`과 문서 약호(W5.0, D5.1, 지원표 등)도 `gap.md`를 따른다.
- **「추측」**: `gap.md`에서 「추측」으로 표시한 근거는 여기서도 추측이다.
- **확인 방법의 새 가상환경 이름**: `.venv-new`는 예시다. `.gitignore`의 `.venv*/`에 걸리므로 커밋되지 않는다.

## 한눈에 보기

| # | 문제 | 종류 | gap 줄 | 깨질 수 있는 keep.md 기능 | 함께 풀 문제 |
|---|---|---|---|---|---|
| 1 | 판 고정과 실행 환경 | 막음 | P1 P2 P3 P8 | 전부 | 2 3 4 5 |
| 2 | `wagtail.core` 경로와 이전 패널 API | 막음 | C1 C2 C3 | 전부 | 1, 7 |
| 3 | `modeladmin` 제거 | 막음 | C4 | 전부(앱이 뜨지 않음) | 1 |
| 4 | 아이콘 패키지 `wagtailfontawesome` | 막음 | P4 P5 T1 F2 | 모든 화면의 아이콘 | 1 |
| 5 | django-debug-toolbar | 막음 | P6 | 전부 | 1 |
| 6 | 검색 기록 모델 이동과 검색 백엔드 설정 | 막음 + 위험 높음 | C5 C6 D3 | 검색, 검색 통계 | 1, 7 |
| 7 | DB 마이그레이션(본문 StreamField · 권한 · 한 번에 올리기) | 위험 높음 | D1 D2 D5 | 본문 블록, 모든 페이지 본문, 데이터 | 1 2 6 8 |
| 8 | 초기 데이터 fixture | 막음(fixture를 쓸 때) | D4 | 데이터, 테스트 기준값 | 7 |
| 9 | 문의 저장과 메일 | 위험 중 | C12 | 문의 저장 · 메일 · 감사 화면 | — |
| 10 | 외부 API v2 응답 값 | 위험 중 | C14 | `/api/v2/pages/` · images · documents | — |
| 11 | 이미지 렌디션 | 위험 중 | T3 | 이미지 렌디션, 화면이 원본과 같다 | 1 |
| 12 | 제거된 Django 설정(저장소 · `USE_L10N`) | 위험(운영) / 위험 낮음 | C8 C10 | 정적 파일(☰ 메뉴 JS), 이미지 저장, 블로그 게시일 | 14 |
| 13 | 운영 Elasticsearch | 막음(운영 ES를 쓸 때) | P9 C7 | 운영 검색 | 14 |
| 14 | 운영 패키지 판 | 위험(운영) | P10 P11 P12 P13 P14 | 운영 정적 파일 · 저장소 · DB · 캐시 | 12 13 |

## 함께 풀어야 하는 묶음

- **묶음 A — 1 · 2 · 3 · 4 · 5 (한 번에)**
  - Wagtail 2.16에는 새 경로(`wagtail.models`, `wagtail.admin.panels`)가 없다. 이 경로는 3.0에서 생겼다(W3.0).
  - Wagtail 8.1에는 옛 경로가 없다. 5.0에서 제거됐다(W5.0).
  - 그래서 코드를 판 올리기 전에 미리 고칠 수도, 나중에 고칠 수도 없다. 판 고정을 푸는 일(1)과 같은 순간에 풀어야 앱이 뜬다.
  - 3 · 4 · 5도 새 판에서 import가 실패해 앱 시작을 막으므로 이 묶음에 들어간다.
- **묶음 B — 2(C2) · 7 · 8**
  - 마이그레이션 파일의 `wagtail.core` import(C2)가 풀려야 `migrate`가 돈다.
  - 그 뒤 본문과 권한 데이터 이전(7)이 같은 마이그레이션 흐름에서 일어난다.
  - fixture(8)는 7이 끝난 새 구조와 맞아야 한다.
- **묶음 C — 6 · 7**: 검색 기록 데이터(D3)는 마이그레이션(7)과 함께 옮겨진다.
- **묶음 D — 12 · 13 · 14**: 운영 설정을 바꾸는 방식(`STORAGES` 등)이 운영 패키지 판(whitenoise, django-storages, elasticsearch-py)에 따라 정해진다.

---

## 문제

### 1. 판 고정과 실행 환경

- **종류**: 막음
- **gap 줄**: P1 P2 P3 P8
- **깨질 수 있는 기능**: 전부(설치가 안 되면 아무것도 뜨지 않는다)
- **근거**
  - `requirements/base.txt:3` `wagtail>=2.16,<2.17` — Wagtail 8.1은 `Django>=5.2`, Python `>=3.11`을 요구한다(PyPI, 지원표).
  - `requirements/base.txt:1` `Django>=4.0,<4.1` — Wagtail 2.16이 `Django<4.1`을 요구한다(venv). Django 6.0은 Python `>=3.12`(D6.0).
  - `runtime.txt:1` 3.10.2, `Dockerfile:1` `:33` 3.9, 지금 `.venv` 3.10.22 — Wagtail 2.16은 Python 3.10까지(지원표).
  - Pillow(P8): 9.5.0은 cp312 Windows 설치 파일은 있지만 Linux·macOS용은 없다(PyPI). Docker(Linux) 빌드에서만 막힌다.
  - Wagtail이 끌고 오는 의존성(P7)은 고정돼 있지 않아 새 가상환경에서 자동으로 풀린다. 그래서 따로 올리지 않았지만, 지금 `.venv`는 다시 쓸 수 없다.
- **완료 상태**
  - 새 가상환경에 Python 3.12, Django 6.0.x, Wagtail 8.1.x가 설치돼 있다.
  - 의존성 충돌이 없다.
  - `requirements/`, `runtime.txt`, `Dockerfile`이 같은 판을 가리킨다.
- **확인 방법**
  1. `.venv-new\Scripts\python.exe --version` → `3.12.x`
  2. `py -3.13 ..\setup\kituv.py pip list -p .venv-new` → `django 6.0.x`, `wagtail 8.1.x`
  3. `py -3.13 ..\setup\kituv.py pip check -p .venv-new` → 충돌 없음
  4. `requirements/base.txt`, `runtime.txt`, `Dockerfile`을 열어 판이 서로 맞는지 눈으로 확인
- **얽힘**: 묶음 A. 2 · 3 · 4 · 5와 함께 풀어야 앱이 뜬다.

### 2. `wagtail.core` 경로와 이전 패널 API

- **종류**: 막음
- **gap 줄**: C1 C2 C3
- **깨질 수 있는 기능**: 전부(모델 · URL · 마이그레이션을 불러오다 실패한다)
- **근거**
  - `wagtail.core` import(C1): `settings/base.py:60`, `urls.py:9`, `base/blocks.py:3`, `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9` `:11`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`
  - 마이그레이션 16개의 `wagtail.core` import(C2): 예 `base/migrations/0001_initial.py`
  - 이전 패널 API(C3): `base/models.py:8` `:19`, `blog/models.py:13` `:16` `:18`, `breads/models.py:7` `:14`, `locations/models.py:10` `:13`
  - W3.0에서 이름이 바뀌었고, W5.0에서 `wagtail.core`, `wagtail.admin.edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`이 제거됐다.
- **완료 상태**
  - `bakerydemo/` 아래(마이그레이션 포함)에 `wagtail.core`와 `edit_handlers` import가 하나도 없다.
  - 새 가상환경에서 `manage.py check`가 오류 없이 끝난다.
- **확인 방법**
  1. 저장소 루트에서 `git grep -n "wagtail.core" -- bakerydemo` → 결과 없음
  2. `git grep -n "edit_handlers\|StreamFieldPanel\|ImageChooserPanel\|SnippetChooserPanel" -- bakerydemo` → 결과 없음
  3. `.venv-new\Scripts\python.exe manage.py check` → `System check identified no issues`
  4. `.venv-new\Scripts\python.exe manage.py makemigrations --check --dry-run` → 마이그레이션 파일 import 오류 없음
- **얽힘**: 묶음 A(1과 같은 순간에), 묶음 B(C2가 풀려야 7이 돈다)

### 3. `modeladmin` 제거

- **종류**: 막음
- **gap 줄**: C4
- **깨질 수 있는 기능**: 기능 자체는 관리 화면(범위 밖)이다. 하지만 import 실패로 앱 전체가 뜨지 않는다.
- **근거**
  - `settings/base.py:57`, `base/wagtail_hooks.py:1-2` `:71-72`
  - W5.1에서 폐기 예고, W6.0에서 제거됐다.
  - 별도 패키지 `wagtail-modeladmin` 2.5.0은 `Wagtail>=7.0`을 요구하고 Wagtail 8을 지원한다고 표기한다(PyPI).
- **정할 것**: `wagtail-modeladmin` 패키지로 갈지, snippets로 옮길지
- **완료 상태**
  - 새 판에서 `wagtail.contrib.modeladmin` import가 없다.
  - 앱이 뜬다.
  - 관리 메뉴의 Bread Categories, People, Footer Text가 고른 방식으로 열린다.
- **확인 방법**
  1. `git grep -n "wagtail.contrib.modeladmin" -- bakerydemo` → 결과 없음(별도 패키지를 고르면 그 패키지 경로만 남는다)
  2. `manage.py check` 통과
  3. 브라우저에서 `/admin/`에 로그인해 해당 메뉴 3개가 열리는지 확인(범위 밖이지만 앱이 뜨는지 보는 용도)
- **얽힘**: 묶음 A

### 4. 아이콘 패키지 `wagtailfontawesome`

- **종류**: 막음
- **gap 줄**: P4 P5 T1 F2
- **깨질 수 있는 기능**: 모든 화면 — 푸터 SNS 아이콘, 브레드크럼 홈 아이콘. `{% load %}`가 실패하면 페이지 전체가 깨진다.
- **근거**
  - `requirements/base.txt:4`
  - 설치본 1.1.4와 최신 1.2.1 모두 `wagtail_hooks.py:2` `from pkg_resources import`, `:11-13` `from wagtail.core import hooks`. 새 판에서 import가 실패한다.
  - `../setup/lock-2022.txt:2`: 지금도 `setuptools==81.0.0`이 있어야 뜬다. 새 가상환경에서 `pkg_resources`가 없을 수 있다는 것은 추측이다.
  - 템플릿 `templates/includes/head.html:30-31` `{% load wagtailfontawesome %}{% fontawesome_css %}`
  - 아이콘 클래스 `includes/footer.html:10-27`, `tags/breadcrumbs.html:11`
  - CSS 공급원: 패키지 `templatetags/wagtailfontawesome.py:15` → `wagtailfontawesome/css/fontawesome.css`
- **정할 것**: 다른 아이콘 패키지로 바꿀지, FontAwesome CSS와 글꼴을 정적 파일로 직접 넣을지
- **완료 상태**
  - `requirements`와 `INSTALLED_APPS`에 `wagtailfontawesome`이 없다(또는 새 판에서 import되는 대체재로 바뀌었다).
  - 모든 페이지가 200으로 뜨고, 푸터 아이콘 3개와 브레드크럼 홈 아이콘이 원본과 같은 모양으로 보인다.
- **확인 방법**
  1. `git grep -n "wagtailfontawesome" -- requirements bakerydemo` → 고른 방식에 맞는 결과만 남는다
  2. 서버를 띄우고 브라우저로 홈(`/`), 블로그 상세, 매장 상세를 열어 푸터 아이콘(GitHub · Twitter · 링크)과 브레드크럼 집 아이콘을 원본 화면과 나란히 비교
  3. 브라우저 개발자 도구의 Network 탭에서 아이콘 CSS와 글꼴 파일이 404가 아닌지 확인
- **얽힘**: 묶음 A(P5는 1의 새 가상환경 구성과 묶인다)

### 5. django-debug-toolbar

- **종류**: 막음
- **gap 줄**: P6
- **깨질 수 있는 기능**: 전부(공통 설정과 `urls.py`에서 항상 불러온다)
- **근거**
  - `requirements/base.txt:5` `<4` — 3.8.1의 지원 표기는 Django 3.2~4.1이다(PyPI). 최신 9.0.0은 `django>=5.2`.
  - 불러오는 곳: `settings/base.py:66` `:78`, `urls.py:5` `:24`
  - Django 6에서 실제로 실패하는지는 추측이다.
- **완료 상태**: 새 판에서 debug-toolbar가 Django 6 지원 판이거나 개발 설정에서만 불러온다. 어느 쪽이든 `manage.py check`가 통과한다.
- **확인 방법**
  1. `py -3.13 ..\setup\kituv.py pip list -p .venv-new` → `django-debug-toolbar`가 없거나, Django 6을 지원하는 판(예: 9.x)
  2. `manage.py check` 통과
  3. 운영 설정(`DJANGO_SETTINGS_MODULE=bakerydemo.settings.production`)으로 `manage.py check`를 실행해도 debug-toolbar 오류가 없다
- **얽힘**: 묶음 A
- 참고: `/__debug__/`가 항상 열려 있는 문제(`keep.md` E 섹션)도 여기서 함께 정리할 수 있다.

### 6. 검색 기록 모델 이동과 검색 백엔드 설정

- **종류**: 막음(C5) + 위험 높음(C6, D3)
- **gap 줄**: C5 C6 D3
- **깨질 수 있는 기능**: 검색(글 · 빵 · 매장이 나온다), 검색 화면의 결과 수 · 라벨 · 문구, 검색 통계
- **근거**
  - `search/views.py:6` `from wagtail.search.models import Query`, `:38-41`. W5.0에서 `wagtail.contrib.search_promotions`로 옮겨졌고, W6.0에서 `wagtail.search`에 없다.
  - `settings/base.py:181` `wagtail.search.backends.database`, `:182` `'INDEX'`. W8.0에서 `INDEX`가 `INDEX_PREFIX`로 바뀌었다. Wagtail 8.1은 `modelsearch` 패키지에 의존한다(PyPI). 백엔드 경로와 결과가 그대로인지는 추측이다.
  - DB: `wagtailsearch_query` 3건. W5.0이 일일 조회수를 관리 명령으로 복사하라고 안내한다.
- **완료 상태**
  - 같은 검색어로 원본과 같은 결과(항목, 순서, 개수, 유형 라벨)가 나온다.
  - 검색할 때마다 검색 기록이 새 모델에 쌓인다.
  - 기존 3건이 보존된다.
- **확인 방법**
  1. **판을 올리기 전에** 원본 서버에서 `/search/?q=bread`, `/search/?q=London`(매장), `/search/?q=` (빈 검색), `/search/?q=zzzz` (결과 없음)를 열어 화면을 저장해 둔다. 검색어는 예시이고 바꿔도 된다.
  2. 올린 뒤 같은 주소를 열어 결과 목록, 라벨(Blog post · Location · Bread), "No results found" · "You didn’t search for anything!" 문구를 비교
  3. 관리 화면의 검색 홍보(Promoted search results) 쪽에서 검색어 기록이 보이는지, 검색 한 번 뒤 조회수가 늘었는지 확인
- **얽힘**: 묶음 A(C5는 import 실패라 앱 시작을 막는다), 묶음 C(D3 데이터는 7의 마이그레이션과 함께 옮겨진다)

### 7. DB 마이그레이션 — 본문 StreamField · 권한 구조 · 한 번에 올리기

- **종류**: 위험 높음
- **gap 줄**: D1 D2 D5
- **깨질 수 있는 기능**: 본문 블록 5종(제목 · 문단 · 이미지 · 인용문 · 영상), 모든 페이지 본문, 데이터(페이지와 이미지가 그대로)
- **근거**
  - DB: `base_homepage.body` 컬럼 타입이 `TEXT`
  - StreamField 선언: `base/models.py:124` `:174` `:306` `:350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`
  - W5.0에서 TextField 기반 StreamField의 이전이 필수가 됐다. 변환 결과는 추측이다.
  - DB: `wagtailcore_grouppagepermission`에 `permission_type` 컬럼. W5.1에서 `permission` 외래키로 바뀌었고, W6.0에서 제거됐다.
  - 지원표 문서는 기능 판을 하나씩 올리길 권장한다. 스키마 변경이 한꺼번에 많으면 makemigrations가 "실패하기 쉽다"고 한다. `AGENT.md`의 "목표 판으로 한 번에" 방식과 충돌한다.
- **정할 것**: 한 번에 올리기를 먼저 시도하고 막히면 판을 나눌지, 처음부터 LTS 판(5.2 → 6.3 → 7.0 → 8.1 등)을 거쳐 갈지
- **완료 상태**
  - 원본 DB 사본에 `migrate`가 끝까지 돈다.
  - 마이그레이션이 남지 않는다(`makemigrations --check` 통과).
  - 페이지 31개(live 31), 이미지 37개, 문의 제출 1건, 검색 기록 3건이 그대로다.
  - 모든 페이지 본문이 원본과 같이 보인다.
- **확인 방법**
  1. **올리기 전에** `bakerydemodb`를 복사해 둔다(`AGENT.md`의 기준점)
  2. 사본 DB로 `manage.py migrate` → 오류 없이 끝
  3. `manage.py makemigrations --check --dry-run` → `No changes detected`
  4. 읽기 전용으로 개수 비교: 페이지 · live 페이지 · 이미지 · 문의 제출 · 검색 기록 수가 31 · 31 · 37 · 1 · 3인지(`gap.md` D6)
  5. 브라우저로 홈, 블로그 글 1개, 빵 1개, 매장 1개, About(StandardPage)을 열어 본문의 제목 · 문단 · 이미지 캡션 · 인용문 · 영상이 원본 화면과 같은지 비교
- **얽힘**: 묶음 B(2의 C2가 먼저 풀려야 하고, 8은 이 결과에 맞춘다), 묶음 C(6의 D3)

### 8. 초기 데이터 fixture

- **종류**: 막음(fixture로 DB를 만들 때)
- **gap 줄**: D4
- **깨질 수 있는 기능**: 데이터. 테스트 DB를 fixture로 만든다면 기능 테스트 전체의 기준값이 흔들린다.
- **근거**
  - `base/fixtures/bakerydemo.json:1142` `wagtailsearch.query`, `:1451` `:1458` `permission_type`
  - 사용처 `base/management/commands/load_initial_data.py:41` `loaddata`
  - W5.0과 W6.0에서 두 모델과 필드가 옮겨지거나 제거됐다. 실제 실패는 실행해 보지 않았다.
  - 컨테이너 시작 때 이 명령을 쓴다(`docker-entrypoint.sh:15-16`).
- **정할 것**: fixture를 새 구조로 고칠지, 테스트에서는 원본 DB 사본을 쓰고 fixture는 운영 초기 적재용으로만 고칠지
- **완료 상태**: 빈 DB에 `migrate` → `load_initial_data`가 오류 없이 끝나고, 페이지 31개와 이미지 37개가 들어간다(fixture를 계속 쓰기로 정한 경우).
- **확인 방법**
  1. 빈 SQLite 파일을 가리키게 한 뒤 `manage.py migrate` → `manage.py load_initial_data` 실행 → 오류 없음
  2. 그 DB에서 페이지와 이미지 수가 31 · 37인지 확인
  3. 그 DB로 서버를 띄워 홈 화면이 원본과 같은지 확인
- **얽힘**: 묶음 B(7의 새 스키마에 맞춰야 한다)

### 9. 문의 저장과 메일

- **종류**: 위험 중
- **gap 줄**: C12
- **깨질 수 있는 기능**: 문의를 보내면 감사 화면이 뜬다, 문의 제출이 DB에 저장된다, 문의 메일 발송, 입력 검증(필수 표시 · 오류 문구)
- **근거**
  - `base/models.py:342` `AbstractEmailForm`, `:360-366` 메일 설정
  - 프로젝트 코드는 `send_mail`을 직접 부르지 않는다. 그래서 D6.0의 메일 위치 인자 폐기는 Wagtail 내부만 해당한다.
  - W8.0의 `submissions_list_view_class`는 쓰지 않는다.
  - 메일 본문 형식이 판마다 달라지는지는 추측이다.
  - 메일 백엔드는 `console`이다(`settings/dev.py:5`).
- **완료 상태**
  - 문의 폼에 빈 값으로 보내면 필수 항목 오류가 원본과 같이 나온다.
  - 정상 입력으로 보내면 감사 화면과 `thank_you_text`가 뜬다.
  - 관리 화면 폼 제출 목록에 한 건이 늘어난다.
  - 콘솔에 메일 한 통이 from · to · subject 설정대로 찍힌다.
- **확인 방법**
  1. 개발 서버를 띄운 터미널을 열어 둔다
  2. 브라우저로 문의 페이지(Contact us)에서 아무것도 입력하지 않고 제출 → 필수 항목 오류 확인
  3. 5개 항목(Subject · Your Name · Your Email · Purpose · Body)을 채워 제출 → 감사 화면 확인
  4. 서버 터미널에 출력된 메일의 From · To · Subject와 본문 항목을 원본에서 같은 입력으로 보냈을 때와 비교
  5. 문의 제출 수가 1 → 2로 늘었는지 확인(관리 화면 Forms 또는 읽기 전용 DB 조회)
- **얽힘**: 없음(묶음 A가 풀려 앱이 떠야 확인할 수 있다)

### 10. 외부 API v2 응답 값

- **종류**: 위험 중
- **gap 줄**: C14
- **깨질 수 있는 기능**: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다, `/api/v2/images/`, `/api/v2/documents/`
- **근거**
  - `api.py:13-15`, `urls.py:23`. `api_fields` 지정이 없어 기본 필드만 나간다.
  - W8.1에서 v2 응답 형식은 그대로다. 8.2부터 폐기 경고, 9.0에서 제거 예정이다.
  - W8.0에서 v2의 리치텍스트를 HTML로 직렬화하도록 바뀌었다.
  - 기본 필드(`meta` 등)의 값이 같은지는 추측이다.
- **완료 상태**: 같은 요청에 대해 원본과 올린 뒤의 JSON이 항목 이름 · 값 · 개수 · 순서까지 같다. 다르다면 그 차이가 설명되고, 사용자가 받아들였다.
- **확인 방법**
  1. **판을 올리기 전에** 원본 서버에서 저장: `curl -s "http://localhost:8000/api/v2/pages/?limit=50" > api-pages-before.json` (images · documents도 같은 방식)
  2. 올린 뒤 같은 명령으로 `api-pages-after.json` 저장
  3. 두 파일을 비교한다. 예: VS Code의 파일 비교, 또는 `git diff --no-index api-pages-before.json api-pages-after.json`
  4. 상세 하나도 비교: `/api/v2/pages/<id>/`
  - 저장 파일은 저장소 밖이나 scratch 폴더에 두는 것을 권장한다.
- **얽힘**: 없음(묶음 A가 풀려야 확인할 수 있다)

### 11. 이미지 렌디션

- **종류**: 위험 중
- **gap 줄**: T3
- **깨질 수 있는 기능**: 이미지 렌디션(템플릿마다 쓰는 자른 크기), "화면이 원본과 같다"(완료 조건)
- **근거**
  - 예: `templates/base/home_page.html:7` `fill-1920x600`, `blog/blog_index_page.html:30`, `tags/gallery.html:4`
  - Willow 1.4 → 1.11 이상, Pillow 9.5 → 최신(P7, PyPI). 다시 만들어진 렌디션이 같은지는 추측이다.
  - DB에 렌디션 15건이 있다(D6).
- **완료 상태**
  - 모든 이미지 자리에 이미지가 뜬다(깨진 이미지 없음).
  - 크기(가로 · 세로 px)와 자른 영역이 원본과 같다.
  - 화질 차이는 눈으로 구분되지 않는 수준이다.
- **확인 방법**
  1. **판을 올리기 전에** 홈, 블로그 목록, 빵 목록, 매장 목록, 갤러리를 같은 창 크기로 화면 캡처해 둔다
  2. 올린 뒤 같은 창 크기로 캡처해 나란히 비교
  3. 브라우저 개발자 도구에서 주요 이미지 몇 개의 `width` · `height`(예: 홈 히어로 1920×600, 블로그 목록 850×450)가 같은지 확인
  4. Network 탭에서 이미지 요청에 404가 없는지 확인
- **얽힘**: 묶음 A(Pillow · Willow 판은 1에서 정해진다)

### 12. 제거된 Django 설정 — 저장소 설정 · `USE_L10N`

- **종류**: 위험(운영) — C8, 위험 낮음 — C10
- **gap 줄**: C8 C10
- **깨질 수 있는 기능**
  - C8: 운영 정적 파일. ☰ 메뉴가 기대는 jQuery와 bootstrap.js도 여기서 서비스된다(F1). 그 밖에 S3 · GCS 이미지 저장.
  - C10: 블로그 게시일 표기
- **근거**
  - `settings/production.py:92` `STATICFILES_STORAGE`, `:101` `:110` `DEFAULT_FILE_STORAGE` — D5.1에서 제거됐다. 남아 있을 때 오류 없이 무시되는지는 추측이다.
  - `settings/base.py:152` `USE_L10N` — D5.0에서 제거됐다. 남아 있을 때 어떻게 되는지는 문서에 없다(추측).
  - ☰ 메뉴의 JS 로드: `templates/base.html:42-43`
- **완료 상태**
  - 운영 설정에 제거된 설정 이름이 없고, `STORAGES`로 같은 동작(압축 · 해시가 붙은 정적 파일, 환경변수가 있을 때 S3 · GCS)을 한다.
  - 운영 설정으로 띄운 화면에서 ☰ 메뉴가 열린다.
  - 블로그 게시일 표기가 원본과 같다.
- **확인 방법**
  1. `git grep -n "STATICFILES_STORAGE\|DEFAULT_FILE_STORAGE\|USE_L10N" -- bakerydemo/settings` → 결과 없음
  2. 운영 설정으로 `manage.py collectstatic --noinput` → 오류 없이 끝나고, `collect_static/`에 해시가 붙은 파일명이 생긴다
  3. 운영 설정으로 서버를 띄우고 창을 좁혀 ☰ 단추를 눌러 메뉴가 열리는지 확인
  4. 블로그 목록과 상세에서 게시일 문자열(예: "April 11, 2022" 형식)이 원본 캡처와 같은지 확인
- **얽힘**: 묶음 D(14의 whitenoise · django-storages 판에 따라 설정 방식이 정해진다)

### 13. 운영 Elasticsearch

- **종류**: 막음(운영에 `ELASTICSEARCH_ENDPOINT`가 있을 때)
- **gap 줄**: P9 C7
- **깨질 수 있는 기능**: 운영 검색 서버 연동(`keep.md` D)
- **근거**
  - `requirements/production.txt:2` `elasticsearch==5.5.3`
  - `settings/production.py:51` `RequestsHttpConnection`, `:54` `elasticsearch5`, `:62`
  - ES5 · 6 백엔드는 W5.1에서 폐기 예고, W6.0에서 제거됐다.
  - `RequestsHttpConnection`이 elasticsearch-py 8에 없다는 것은 추측이다.
- **정할 것**: 운영에서 ES를 계속 쓸지(쓴다면 7 · 8로), DB 검색만 쓸지
- **완료 상태**: 운영 설정에 `elasticsearch5`가 없다. ES를 쓴다면 지원 판 백엔드로 바뀌어 연결 · 색인 · 검색이 된다. 안 쓴다면 관련 코드와 패키지를 정리했다.
- **확인 방법**
  1. `git grep -n "elasticsearch5\|RequestsHttpConnection" -- bakerydemo requirements` → 결과 없음
  2. ES를 쓴다면: 테스트용 ES를 띄우고 `ELASTICSEARCH_ENDPOINT`를 설정한 뒤 `manage.py update_index` → 오류 없음. 이어서 `/search/?q=bread` 결과가 나오는지 확인
  3. ES를 안 쓴다면: 운영 설정으로 `manage.py check` 통과
- **얽힘**: 묶음 D(P14의 aws-requests-auth와 함께)

### 14. 운영 패키지 판

- **종류**: 위험(운영)
- **gap 줄**: P10 P11 P12 P13 P14
- **깨질 수 있는 기능**: 운영 정적 파일(☰ 메뉴 JS 포함), S3 · GCS 이미지 저장, 운영 DB 접속, 운영 캐시
- **근거** (모두 `requirements/production.txt`)
  - `:7` whitenoise `<5.1` — 최신 6.12가 Django 6.0을 표기한다. 5.0이 도는지는 추측이다.
  - `:10` django-storages `<1.9` — 최신 1.14.6도 Django 5.1까지만 표기한다. 동작은 추측이다.
  - `:4` dj-database-url 0.4.1 — 최신 3.1.2가 Django 6을 표기한다. 0.4.1의 엔진 이름이 맞는지는 추측이다.
  - `:14` django-redis 5.2.0 — 최신 7.0.0은 `Django>=5.2`. 5.2.0이 도는지는 추측이다.
  - `:8` `:9` `:12` `:13` boto3 · google-cloud-storage · botocore · aws-requests-auth(2019년 판) — Python 3.12에서 설치되고 동작하는지는 추측이다.
- **완료 상태**
  - `requirements/production.txt` 전체가 Python 3.12 새 가상환경에 충돌 없이 설치된다.
  - 운영 설정으로 `check`와 `collectstatic`이 통과한다.
  - `DATABASE_URL`(Postgres)과 `CACHE_URL`(Redis)로 서버가 뜬다.
- **확인 방법**
  1. 별도 새 가상환경에 `requirements/production.txt` 설치 → `py -3.13 ..\setup\kituv.py pip check -p <그 가상환경>` 충돌 없음
  2. 운영 설정으로 `manage.py check --deploy`, `manage.py collectstatic --noinput`
  3. `docker-compose up`(Postgres · Redis 포함)으로 띄워 홈 화면과 ☰ 메뉴가 뜨는지 확인. Docker는 P8 때문에 Python 3.12 기반 이미지로 바뀌어 있어야 한다.
- **얽힘**: 묶음 D(12 · 13)

---

## 올리지 않은 줄

| gap 줄 | 무엇 | 올리지 않은 이유 |
|---|---|---|
| P7 | Wagtail이 끌고 오는 의존성 | `requirements`에 고정돼 있지 않아 새 가상환경에서 자동으로 풀린다. 새 가상환경을 만드는 일은 문제 1에 포함 |
| C9 | `BASE_URL` | 관리자 알림 메일의 링크에만 쓰여 `keep.md` 기능과 닿지 않는다 |
| C11 | `DEFAULT_AUTO_FIELD` | 이미 `AutoField`로 명시돼 있어 Django 6 기본값 변경의 영향이 없다(안전) |
| C13 | 블로그 태그 경로 `@route` | W4.0 이후에도 계속 지원된다고 확인됐다. 태그 필터는 문제 7의 화면 비교에서 함께 본다 |
| C15 | 영업 상태 판정 | 판을 올려도 로직이 그대로다. 테스트에서 시각을 고정하는 일은 테스트 작성 쪽의 일이다 |
| C16 | `django-dotenv` | 표준 라이브러리만 import해서 Python 3.12에서 막힐 것이 없다(안전) |
| T2 | Wagtail 템플릿 태그 | 제거 기록을 찾지 못했다(출력 동일성은 추측). 화면 비교(문제 7 · 11)에서 함께 잡힌다 |
| F1 | ☰ 메뉴 JS | 올리기 자체로는 안 깨진다. 운영 정적 파일 설정 때문에 깨질 위험은 문제 12에서 다룬다 |
| F3 | 관리 화면 아이콘 이름(`fa-*`) | 관리 화면은 범위 밖이다(`request.md`, 교안 5쪽) |
| D6 | 비교 기준값 | 문제가 아니라 기준값이다. 문제 7 · 8 · 9의 확인 방법에서 쓴다 |
| — | `keep.md` 요약 줄(개별 위험을 못 찾은 기능) | 개별 위험이 없다. 묶음 A가 풀리면 함께 뜬다. 빵 · 매장 · 사이트맵 등은 문제 7의 화면 비교와 앞으로 만들 기능 테스트로 확인한다 |
