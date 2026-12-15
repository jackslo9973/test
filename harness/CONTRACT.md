# bakerydemo 판 올리기 검증 기준 — 목표 · 유지할 기능 · 완료 기준 · 변경 범위

- 검증 기준 = 판을 올리기 전후에 바뀌면 안 되는 기능과, 올리기가 끝났다고 볼 조건의 목록이다.
- 요청: `notes/request.md` · 지킬 기능 체크리스트: `notes/keep.md` · 문제 기록: `notes/problems.md` · 차이 분석: `notes/gap.md`
- 테스트가 「맞다」고 볼 값(기대값)은 **2022년 원본이 실제로 낸 출력**이다. 판을 올리기 전 `.venv`(Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3)와 원본 DB로 낸 출력을 `tests/expected/`에 둔다. 올린 뒤의 출력이나 「맞아 보이는 값」을 기대값으로 쓰지 않는다.
- 표의 번호(K1 · K9 …)는 「기능 한 줄 → 테스트 → 검사 출력의 한 줄」을 잇는 고리다. 사람은 기능 이름으로 읽는다.
- ★ = `notes/problems.md`에서 「깨질 수 있는 기능」으로 적힌 기능이다. 가장 꼼꼼히 잡는다.

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 유지할 기능의 기능 칸 · 완료 기준 · 변경 범위 | 올리기 전(지금) | Claude 초안, 사람이 확정 |
| 유지할 기능의 기대값 · 주소 · 테스트 칸 | 기능 중심 테스트 단계 | feature-tests 스킬(기대값 파일을 남기는 방법은 사람이 정한다 — CLAUDE.md 「폴더」) |
| 완료 기준의 「올린 뒤」 칸 | 올린 뒤 | fix-issue 스킬이 검사 출력에서 옮긴다 |

## 목표

| 구성 | 올리기 전(2022 원본) | 목표 | 확인 |
|---|---|---|---|
| Python | 3.10.22 | 3.12.x | 새 가상환경의 `python --version` |
| Django | 4.0.10 | 6.0.x | 새 가상환경의 설치 목록 |
| Wagtail | 2.16.3 | 8.1.x | 새 가상환경의 설치 목록 |

- 목표 판으로 한 번에 올린다(CLAUDE.md 「공통 규칙」).
- 유저가 쓰는 화면과 외부 연동 API만 다룬다. 관리 화면(`/admin/`)은 범위 밖이다(`notes/request.md`).

## 유지할 기능 (올리기 전후 모두 통과)

K1~K8은 `notes/request.md` 「유지할 기능」 원문이다. K9부터는 `notes/keep.md` B~D에서 더한 기능이다. 기대값 · 주소 · 테스트 칸은 기능 중심 테스트 단계에 채운다.

| 번호 | 지킬 기능 (사람이 읽는 이름) | ★ | 근거 | 확인할 주소 · 데이터 | 기대값(2022 원본 출력) | 테스트 |
|---|---|---|---|---|---|---|
| K1 | 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 | ★ | `templates/includes/header.html:8` `:22-29`, `templates/base.html:42-43`, problems 12 | | | |
| K2 | 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | | `blog/models.py:170-175` `:181-196` | | | |
| K3 | 빵: 빵마다 원산지와 종류가 보인다 | | `templates/breads/breads_index_page.html:27-32`, `bread_page.html:32-43` | | | |
| K4 | 매장: 영업시간과 영업 상태 문구가 보인다 | | `templates/locations/location_page.html:22-26` `:41-61`, `locations/models.py:185-197` | | | |
| K5 | 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 | ★ | `search/views.py:13-56`, problems 6 | | | |
| K6 | 문의: 문의를 보내면 감사 화면이 뜬다 | ★ | `base/models.py:342`, `templates/base/form_page_landing.html:10`, problems 9 | | | |
| K7 | 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 | ★ | `api.py:13`, `urls.py:23`, problems 10 | | | |
| K8 | 데이터: DB의 페이지와 이미지가 그대로다 | ★ | DB 페이지 31 · 이미지 37(`notes/gap.md` D6), problems 7 | | | |
| K9 | 홈 화면: 히어로 · 프로모 · 추천 섹션 3개(자식 4 · 3 · 6개까지) | | `templates/base/home_page.html:7-122` | | | |
| K10 | 블로그 상세: 저자 · 게시일 · 본문 · 태그 링크 | | `templates/blog/blog_page.html:16-40` | | | |
| K11 | 없는 태그는 안내 메시지와 함께 블로그 목록으로 돌아간다 | | `blog/models.py:185-190`, `templates/includes/messages.html:1-9` | | | |
| K12 | 빵 상세의 재료 목록 | | `templates/breads/bread_page.html:44-57` | | | |
| K13 | 빵 목록: 최초 게시일 내림차순, 12개씩 페이지 나눔 | | `breads/models.py:182-184` `:197` | | | |
| K14 | 매장 목록: 이름순, 주소와 지도 링크 | | `templates/locations/locations_index_page.html:16-29` | | | |
| K15 | 일반 페이지와 갤러리 페이지(컬렉션 이미지 그리드) | | `templates/base/standard_page.html`, `gallery_page.html:16` | | | |
| K16 | 본문 블록 5종: 제목 · 문단 · 이미지(캡션/출처) · 인용문 · 영상 임베드 | ★ | `base/blocks.py`, `templates/blocks/*`, problems 7 | | | |
| K17 | 푸터 문구 · 브레드크럼 · 아이콘(푸터 SNS · 브레드크럼 홈) | ★ | `templates/includes/footer.html:8-32`, `tags/breadcrumbs.html:11`, `includes/head.html:30-31`, problems 4 | | | |
| K18 | 검색 화면: 10건씩 나눔, 결과 유형 라벨, 「결과 없음」 · 「검색어 없음」 문구 | ★ | `search/views.py:48`, `templates/search/search_results.html:14-37` | | | |
| K19 | 문의 입력 검증: 필수 표시와 오류 문구 | ★ | `templates/base/form_page.html:22-50` | | | |
| K20 | 문의 제출이 저장되고 메일이 설정대로 나간다 | ★ | `base/models.py:342` `:360-366`, problems 9 | | | |
| K21 | 검색 통계(검색어 · 조회수)가 쌓인다 | ★ | `search/views.py:38-41`, problems 6 | | | |
| K22 | 이미지 렌디션(템플릿마다 쓰는 자른 크기)이 깨지지 않는다 | ★ | 예 `templates/base/home_page.html:7`, problems 11 | | | |
| K23 | `/api/v2/images/` · `/api/v2/documents/` 응답이 그대로다 | ★ | `api.py:14-15`, problems 10 | | | |
| K24 | `/sitemap.xml` · `/documents/…` 다운로드 주소 | | `urls.py:18` `:22` | | | |

- `notes/keep.md` D의 운영 연동(Elasticsearch · S3 · GCS)과 다국어는 이 표에 넣지 않았다. 로컬 테스트로 원본 출력을 남길 수 없다(추측). 운영 쪽은 `notes/problems.md` 12 · 13 · 14의 확인 방법으로 사람이 본다.

## 완료 기준

아래가 모두 참이면 끝이다. 「올리기 전」 칸은 2026-12-15에 원본(`.venv`)에서 실제로 돌린 결과다.

| 번호 | 완료 기준 | 무엇으로 확인하나 | 올리기 전(원본) | 올린 뒤 |
|---|---|---|---|---|
| D1 | 목표 판으로 돈다 | 새 가상환경의 설치 목록(`kituv.py pip list` — 실행 전 묻는다), `python --version` | Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3 | |
| D2 | 유지할 기능 테스트가 모두 통과한다 | `manage.py test`의 `Found N test(s)` · `Ran N tests` · `OK` 줄. **N은 위 표 K1~K24를 덮는 테스트 수 이상이어야 한다. N = 0이면 실패로 본다** | `Found 0 test(s)` · `Ran 0 tests` · `OK` (테스트 없음 — 통과로 보지 않는다) | |
| D3 | 같은 테스트가 원본에서도 통과한다(기대값이 원본 출력이라는 증거) | 원본 `.venv`로 `manage.py test` | (테스트를 만든 뒤 채운다) | |
| D4 | 기대값과 테스트를 바꾸지 않았다 | `git diff --stat <기준 커밋> -- tests/` 출력이 비어 있다 | (기준 커밋 전) | |
| D5 | 시스템 점검 통과 | `manage.py check` → `System check identified no issues` | `System check identified no issues (0 silenced).` | |
| D6 | 모델과 마이그레이션이 맞는다 | `manage.py makemigrations --check --dry-run` → `No changes detected` | **실패(종료 코드 1)**: `Migrations for 'blog': 0004_alter_blogpagetag_tag.py - Alter field tag on blogpagetag` — 원본부터 남은 마이그레이션이 있다 | |
| D7 | DB의 페이지와 이미지가 그대로다 | 원본 DB **사본**에 `migrate`한 뒤 읽기 전용으로 센 수 | 페이지 31(live 31) · 이미지 37 · 렌디션 15 · 문의 제출 1 · 검색 기록 3 | |
| D8 | 원본 DB와 원본 가상환경이 그대로다 | `bakerydemodb`의 SHA-1 · `.venv` 설치 목록이 `../setup/lock-2022.txt`와 같다 | SHA-1 `aaa9fbafb47a78af543857eedbfcd988db90a7b7` · 38개 패키지(lock-2022와 같음) | |
| D9 | 화면이 원본과 같다 | 원본과 올린 뒤의 화면 캡처 비교(`notes/problems.md` 7 · 11의 확인 방법) | (올리기 전에 캡처한다) | |
| D10 | 기준점과 올린 결과가 커밋되어 있고 셋업 파일이 끼지 않았다 | `git log`, `git status --short --ignored`, `git show --stat <결과 커밋>` | 기준점 커밋 아직 없음(테스트 · 기대값을 만든 뒤 사람이 커밋) | |

- D6: 원본부터 실패하므로 「원본과 같게」가 아니라 「올린 뒤 `No changes detected`」를 기준으로 둔다. 이 0004를 어떻게 다룰지는 사람이 정한다.

## 변경 범위

### 고칠 파일

`notes/problems.md`의 문제마다 근거에서 모았다. 원인 분석에서 확정하고 사람이 승인한 파일만 고친다(fix-issue 스킬).

| 파일 | 왜 | 문제 |
|---|---|---|
| `requirements/base.txt` · `requirements/production.txt` | 판 고정 · 운영 패키지 판(고칠 때 묻는다 — CLAUDE.md 「폴더」) | 1 4 5 13 14 |
| `runtime.txt` · `Dockerfile` | Python 판 | 1 |
| `bakerydemo/settings/base.py` | `wagtail.core` · `modeladmin` · debug-toolbar · 검색 백엔드 · `USE_L10N` | 2 3 5 6 12 |
| `bakerydemo/settings/dev.py` · `bakerydemo/settings/production.py` | `BASE_URL`, 저장소 설정, Elasticsearch | 12 13 |
| `bakerydemo/urls.py` | `wagtail.core` · debug-toolbar | 2 5 |
| `bakerydemo/base/models.py` · `blog/models.py` · `breads/models.py` · `locations/models.py` · `base/blocks.py` | `wagtail.core` · 이전 패널 API | 2 |
| `bakerydemo/*/migrations/*.py` (16개의 import 줄), 새 마이그레이션 | `wagtail.core` import, 새 스키마 | 2 7 |
| `bakerydemo/base/wagtail_hooks.py` | `modeladmin` | 3 |
| `bakerydemo/search/views.py` | 검색 기록 모델 이동 | 6 |
| `bakerydemo/base/templatetags/navigation_tags.py` · `base/management/commands/load_initial_data.py` | `wagtail.core` | 2 |
| `bakerydemo/templates/includes/head.html` | 아이콘 CSS 공급원 | 4 |
| `bakerydemo/base/fixtures/bakerydemo.json` | 옮겨진 모델 · 필드(fixture를 계속 쓰기로 정한 경우만) | 8 |

### 고치지 않을 파일

| 파일 | 왜 |
|---|---|
| `tests/expected/` | 기대값 = 2022 원본 출력(CLAUDE.md 「폴더」) |
| 테스트 파일 | 기준 커밋 뒤에는 고치지 않는다. 실패하면 멈춘다(CLAUDE.md 「공통 규칙」) |
| `.venv/` | 원본 출력을 내는 기준 환경. 올린 판은 새 가상환경에 설치한다 |
| `bakerydemodb` | 원본 DB. 마이그레이션과 화면 확인은 사본으로 한다 |
| `bakerydemo/media/` | 원본 이미지 |
| `bakerydemo/static/js/` (jQuery · bootstrap) | 올리기와 무관(`notes/gap.md` F1) |
| 위 「고칠 파일」에 없는 템플릿 | 제거 기록이 없다(`notes/gap.md` T2). 바꿀 이유가 확인되면 먼저 묻는다 |
| `notes/request.md` · `notes/keep.md` | 이 검증 기준의 근거 |

## 정할 것

- 기대값 파일을 누가 어떻게 남기나(Claude는 `tests/expected/`를 고치지 않는다).
- 원본부터 남은 마이그레이션 `blog 0004`(D6)를 어떻게 다루나.
- 기준 커밋(태그) 이름.
- 원본 DB 사본의 이름과 자리(지금 `.gitignore`는 `bakerydemodb`라는 이름만 무시한다).
