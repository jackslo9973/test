"""기능 중심 테스트의 도구.

- Screen: 응답 HTML에서 유저가 보는 것만 읽는다(글 순서 · 링크 · 그림 · 스크립트 · 폼).
  CSS 클래스나 태그 구조는 보지 않고, 영역(<main> 앞 · 안 · 뒤 · <footer>)으로만 나눈다.
- OriginalOutputTestCase: 원본 예제 데이터(load_initial_data)를 넣고, 원본이 낸 출력(tests/expected/)과 비교한다.
  이 모듈은 기대값 파일을 읽기만 한다.
- frozen_time: 시각에 따라 바뀌는 값(매장 영업 상태)을 고정한다.

앱 내부를 import하지 않는다(판을 올려도 깨지지 않게). 모델은 앱 레이블로 찾는다.
"""
import contextlib
import datetime as _dt
import io
import json
import re
import shutil
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from unittest import mock
from urllib.parse import unquote, urlparse

from django.apps import apps
from django.conf import settings
from django.contrib.staticfiles import finders
from django.core.management import call_command
from django.test import TestCase, override_settings

EXPECTED_DIR = Path(__file__).resolve().parent / "expected"


def _norm(text):
    return " ".join(text.split())


# ---------------------------------------------------------------- 화면 읽기

class Screen(HTMLParser):
    """유저가 보는 것만 읽는다. 영역: head · before(<main> 앞) · main · after(<main> 뒤) · footer."""

    HIDDEN = {"script", "style", "noscript", "template"}
    HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
    URL_IN_STYLE = re.compile(r"url\(\s*['\"]?([^'\")]*)['\"]?\s*\)")

    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.chunks = []        # (글, 영역)
        self.links = []         # {"text", "href", "region"}
        self.images = []        # (주소, 영역)
        self.iframes = []       # (주소, 영역)
        self.scripts = []       # <script src>
        self.inline_scripts = []
        self.headings = []      # (수준, 글, 영역)
        self.labels = {}        # for → 글
        self.fields = []        # {"name", "type", "id", "options"}
        self.title = ""
        self.meta_description = None
        self.html_lang = None
        self.status = None
        self.chain = []
        self._hidden = 0
        self._in_head = False
        self._in_title = False
        self._main = 0
        self._footer = 0
        self._seen_main = False
        self._anchors = []
        self._heading = None
        self._label = None
        self._select = None
        self._option = None
        self._script_text = None
        self.feed(html)
        self.close()

    @classmethod
    def of(cls, response):
        screen = cls(response.content.decode(response.charset or "utf-8"))
        screen.status = response.status_code
        screen.chain = [[url, code] for url, code in getattr(response, "redirect_chain", [])]
        return screen

    # 영역
    def _region(self):
        if self._in_head:
            return "head"
        if self._footer:
            return "footer"
        if self._main:
            return "main"
        return "after" if self._seen_main else "before"

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        region = self._region()
        style = a.get("style") or ""
        for url in self.URL_IN_STYLE.findall(style):
            self.images.append((url, region))
        if tag == "html":
            self.html_lang = a.get("lang")
        elif tag == "head":
            self._in_head = True
        elif tag == "title":
            self._in_title = True
        elif tag == "meta" and (a.get("name") or "").lower() == "description":
            self.meta_description = _norm(a.get("content") or "")
        elif tag == "main":
            self._main += 1
            self._seen_main = True
        elif tag == "footer":
            self._footer += 1
        elif tag == "script":
            if a.get("src"):
                self.scripts.append(a["src"])
            else:
                self._script_text = []
            self._hidden += 1
        elif tag in self.HIDDEN:
            self._hidden += 1
        elif tag == "a":
            self._anchors.append({"text": [], "href": a.get("href"), "region": region})
        elif tag == "img":
            self.images.append((a.get("src") or "", region))
        elif tag == "iframe":
            self.iframes.append((a.get("src") or "", region))
        elif tag in self.HEADINGS:
            self._heading = [tag, []]
        elif tag == "label":
            self._label = [a.get("for"), []]
        elif tag in ("input", "textarea"):
            self.fields.append({"name": a.get("name"), "type": a.get("type", tag), "id": a.get("id"), "options": []})
        elif tag == "select":
            self._select = {"name": a.get("name"), "type": "select", "id": a.get("id"), "options": []}
            self.fields.append(self._select)
        elif tag == "option" and self._select is not None:
            self._option = [a.get("value"), []]

    def handle_endtag(self, tag):
        if tag == "head":
            self._in_head = False
        elif tag == "title":
            self._in_title = False
        elif tag == "main":
            self._main = max(0, self._main - 1)
        elif tag == "footer":
            self._footer = max(0, self._footer - 1)
        elif tag == "script":
            if self._script_text is not None:
                self.inline_scripts.append("".join(self._script_text))
                self._script_text = None
            self._hidden = max(0, self._hidden - 1)
        elif tag in self.HIDDEN:
            self._hidden = max(0, self._hidden - 1)
        elif tag == "a" and self._anchors:
            link = self._anchors.pop()
            self.links.append({"text": _norm(" ".join(link["text"])), "href": link["href"], "region": link["region"]})
        elif tag in self.HEADINGS and self._heading:
            self.headings.append((self._heading[0], _norm(" ".join(self._heading[1])), self._region()))
            self._heading = None
        elif tag == "label" and self._label:
            self.labels[self._label[0]] = _norm(" ".join(self._label[1]))
            self._label = None
        elif tag == "option" and self._option is not None and self._select is not None:
            self._select["options"].append([self._option[0], _norm(" ".join(self._option[1]))])
            self._option = None
        elif tag == "select":
            self._select = None

    def handle_data(self, data):
        if self._in_title:
            self.title = _norm(self.title + " " + data)
            return
        if self._script_text is not None:
            self._script_text.append(data)
            return
        if self._hidden or self._in_head:
            return
        text = _norm(data)
        if not text:
            return
        self.chunks.append((text, self._region()))
        for link in self._anchors:
            link["text"].append(text)
        if self._heading:
            self._heading[1].append(text)
        if self._label:
            self._label[1].append(text)
        if self._option is not None:
            self._option[1].append(text)

    # 꺼내기
    def chunks_in(self, region="main"):
        return [t for t, r in self.chunks if r == region]

    def links_in(self, region="main"):
        return [[link["text"], link["href"]] for link in self.links if link["region"] == region]

    def images_in(self, *regions):
        return [url for url, r in self.images if not regions or r in regions]

    def after(self, label, region="main"):
        """label 글 바로 다음 글(예: 「Origin」 다음의 원산지). 없으면 None."""
        chunks = self.chunks_in(region)
        for i, text in enumerate(chunks[:-1]):
            if text == label:
                return chunks[i + 1]
        return None

    def between(self, start, end=None, region="main"):
        """start 글 다음부터 end 글 앞까지(end가 없으면 영역 끝까지)."""
        chunks = self.chunks_in(region)
        if start not in chunks:
            return None
        rest = chunks[chunks.index(start) + 1:]
        if end is not None and end in rest:
            rest = rest[:rest.index(end)]
        return rest

    def form_fields(self):
        """폼 칸을 화면의 라벨 글로 이름 붙인다: [{label, name, type, options}]"""
        out = []
        for field in self.fields:
            if field["name"] in (None, "csrfmiddlewaretoken") or field["type"] in ("submit", "hidden"):
                continue
            out.append({
                "label": self.labels.get(field["id"]),
                "name": field["name"],
                "type": field["type"],
                "options": field["options"],
            })
        return out


# ---------------------------------------------------------------- 자료 도우미

def model(label):
    return apps.get_model(label)


def model_named(class_name, field_name):
    """판을 올리며 앱이 옮겨 가도 찾을 수 있게, 클래스 이름과 필드 이름으로 모델을 찾는다."""
    for m in apps.get_models():
        if m.__name__ == class_name and any(f.name == field_name for f in m._meta.get_fields()):
            return m
    raise LookupError(f"{class_name}(필드 {field_name}) 모델을 찾지 못했다")


def page_at(url_path):
    return model("wagtailcore.Page").objects.get(url_path=url_path).specific


def publish_child(parent_url_path, model_label, **fields):
    """부모 페이지 아래에 새 페이지를 만들어 게시한다(편집자가 게시 단추를 누른 것과 같게)."""
    page = model(model_label)(**fields)
    page_at(parent_url_path).add_child(instance=page)
    page.save_revision().publish()
    return page


def static_file_exists(src):
    if not src.startswith(settings.STATIC_URL):
        return None
    return finders.find(unquote(src[len(settings.STATIC_URL):])) is not None


def image_sizes(urls):
    """그림 주소마다 실제 파일의 픽셀 크기 [가로, 세로]. 파일이 없으면 「없음」, 빈 주소는 「빈 주소」."""
    from PIL import Image as PILImage

    out = []
    for url in urls:
        if not url:
            out.append("빈 주소")
            continue
        path = urlparse(url).path
        if not path.startswith(settings.MEDIA_URL):
            out.append(["밖의 주소", url])
            continue
        file = Path(settings.MEDIA_ROOT) / unquote(path[len(settings.MEDIA_URL):])
        if not file.exists():
            out.append("없음")
            continue
        with PILImage.open(file) as im:
            out.append(list(im.size))
    return out


class FakeEmbedFinder:
    """네트워크 없이 영상 임베드를 돌려주는 finder(테스트 설정에서만 쓴다)."""

    def __init__(self, **options):
        pass

    def accept(self, url):
        return url.startswith("https://video.example/")

    def find_embed(self, url, max_width=None, **kwargs):
        return {
            "title": "Fake bakery video",
            "author_name": "Test",
            "provider_name": "Video Example",
            "type": "video",
            "thumbnail_url": "",
            "width": 640,
            "height": 360,
            "html": '<iframe src="https://video.example/embed/1" title="Fake bakery video"></iframe>',
        }


# ---------------------------------------------------------------- 시각 고정

@contextlib.contextmanager
def frozen_time(when):
    """when(서버 시각, 시간대 없음)으로 시각을 고정한다. 매장 영업 판정이 이 시각을 쓴다."""

    class _Fixed(_dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return when if tz is None else when.replace(tzinfo=_dt.timezone.utc).astimezone(tz)

    import bakerydemo.locations.models as locations_models

    with contextlib.ExitStack() as stack:
        if getattr(locations_models, "datetime", None) is _dt.datetime:
            stack.enter_context(mock.patch.object(locations_models, "datetime", _Fixed))
        stack.enter_context(mock.patch("django.utils.timezone.now", return_value=when.replace(tzinfo=_dt.timezone.utc)))
        yield


# ---------------------------------------------------------------- 테스트 바탕

class OriginalOutputTestCase(TestCase):
    """원본 서버와 같은 예제 데이터를 넣고, 원본이 낸 출력과 비교한다."""

    @classmethod
    def setUpClass(cls):
        cls._media_dir = tempfile.mkdtemp(prefix="bakery-media-")
        cls._settings = override_settings(
            MEDIA_ROOT=cls._media_dir,
            WAGTAILEMBEDS_FINDERS=[{"class": "tests.keep_support.FakeEmbedFinder"}],
        )
        cls._settings.enable()
        try:
            super().setUpClass()
        except Exception:
            cls._settings.disable()
            shutil.rmtree(cls._media_dir, ignore_errors=True)
            raise

    @classmethod
    def tearDownClass(cls):
        try:
            super().tearDownClass()
        finally:
            cls._settings.disable()
            shutil.rmtree(cls._media_dir, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        # 원본 서버가 데이터를 넣던 명령 그대로(그림은 임시 MEDIA 폴더로 복사된다)
        with contextlib.redirect_stdout(io.StringIO()):
            call_command("load_initial_data")

    def screen(self, url, **kwargs):
        response = self.client.get(url, follow=True, **kwargs)
        return Screen.of(response)

    def json_of(self, url):
        response = self.client.get(url)
        return {"상태": response.status_code, "본문": response.json() if response.status_code == 200 else None}

    def assertMatchesOriginal(self, key, actual):
        path = EXPECTED_DIR / f"{key}.json"
        if not path.exists():
            self.fail(f"기대값 파일이 없다: {path} — 원본(legacy-start · .venv)의 출력으로 만든 기대값이 있어야 한다")
        expected = json.loads(path.read_text(encoding="utf-8"))
        actual = json.loads(json.dumps(actual, ensure_ascii=False))
        self.maxDiff = None
        self.assertEqual(actual, expected, f"{key}: 원본(legacy-start)이 낸 출력과 다르다")
