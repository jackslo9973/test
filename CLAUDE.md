# bakerydemo — 레거시 현대화 챌린지

Wagtail 공식 예제 빵집 사이트(2022년 판)를 현행 판으로 올린다. 유저가 쓰는 기능과 외부 연동 API는 올린 뒤에도 그대로여야 한다.

| 목표 판 | 지킬 것 | 문제 기록 |
|---|---|---|
| Wagtail 8.1 · Django 6 · Python 3.12 | `notes/request.md`의 「유지할 기능」 | `notes/problems.md` |

## 폴더

| 폴더 | 역할 | Claude 권한 |
|---|---|---|
| `notes/` | 메모: 요청 · 지킬 기능 · 차이 분석 · 문제 기록 | 묻지 않고 쓴다 |
| `tests/expected/` | 테스트 기대값 | 고치지 않는다 |
| `requirements/` | 설치 목록 | 묻고 고친다 |
| `.claude/` | 스킬 · 권한 설정 | 묻고 고친다 |

## 실행 환경

가상환경을 활성화하지 않고 가상환경의 Python을 직접 부른다. 명령은 이 `bakerydemo` 폴더에서 실행한다.

| 하는 일 | 명령 (Windows PowerShell) |
|---|---|
| 앱 Python | `.\.venv\Scripts\python.exe` |
| 서버 | `.\.venv\Scripts\python.exe manage.py runserver 8040` |
| 테스트 | `.\.venv\Scripts\python.exe manage.py test` |

- 답과 보고는 한국어로 쓴다.

## 보고 형식

1. 결론 한 줄
2. 근거가 있는 표: 줄마다 근거(파일:줄 · 명령 출력 · 문서)를 단다
3. 사람이 판단할 것

- 직접 확인하지 못한 것은 「추측」이라고 쓴다.

## 공통 규칙

- 목표 판으로 한 번에 올린다.
- 테스트가 실패하면 테스트와 기대값은 고치지 않고 멈춘 뒤 보고한다.
- 커밋과 태그는 사람이 한다. 요청받지 않으면 `git commit` · `git tag`를 하지 않는다.
