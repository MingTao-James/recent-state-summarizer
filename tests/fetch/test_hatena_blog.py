import json

import pytest
import respx
from httpx import Response

from recent_state_summarizer.fetch import http_client
from recent_state_summarizer.fetch.cli import _main


@pytest.mark.parametrize(
    "host", ["example.hatenablog.com", "example.hateblo.jp"]
)
@respx.mock
def test_fetch_recent_posts_from_rss(host, tmp_path):
    base_url = f"https://{host}"
    url = f"{base_url}/rss"
    items = "".join(
        f"<item><title>記事 {n} &amp; RSS</title>"
        f"<link>{base_url}/entry/{n}</link></item>"
        for n in range(31, 0, -1)
    )
    respx.get(url).mock(
        return_value=Response(
            200,
            text=f'<rss version="2.0"><channel>{items}</channel></rss>',
            headers={"Content-Type": "application/rss+xml"},
        )
    )
    output = tmp_path / "articles.jsonl"

    _main(url, output, save_as_title_list=False)

    assert [
        json.loads(line)
        for line in output.read_text(encoding="utf8").splitlines()
    ] == [
        {"title": f"記事 {n} & RSS", "url": f"{base_url}/entry/{n}"}
        for n in range(31, 1, -1)
    ]


@respx.mock
def test_fetch_as_bullet_list(tmp_path):
    base_url = "https://example.hatenablog.com"

    respx.get(f"{base_url}/archive/2025/06").mock(
        return_value=Response(
            200,
            text=f"""\
<!DOCTYPE html>
<html>
  <head><title>Archive</title></head>
  <body>
    <h1>Archive</h1>
    <div id="content">
      <div id="content-inner">
        <div id="wrapper">
          <div id="main">
            <div id="main-inner">
              <div class="archive-entries">
                <section class="archive-entry">
                  <a class="entry-title-link" href="{base_url}/archive/2025/06/03">Title 3</a>
                </section>
                <section class="archive-entry">
                  <a class="entry-title-link" href="{base_url}/archive/2025/06/02">Title 2</a>
                </section>
                <section class="archive-entry">
                  <a class="entry-title-link" href="{base_url}/archive/2025/06/01">Title 1</a>
                </section>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </body>
</html>""",
        )
    )

    _main(
        f"{base_url}/archive/2025/06",
        tmp_path / "titles.txt",
        save_as_title_list=True,
    )

    expected = """\
- Title 3
- Title 2
- Title 1"""
    assert (tmp_path / "titles.txt").read_text(encoding="utf8") == expected


@respx.mock
def test_fetch_as_json(tmp_path):
    base_url = "https://example.hatenablog.com"

    respx.get(f"{base_url}/archive/2025/06").mock(
        return_value=Response(
            200,
            text=f"""\
<!DOCTYPE html>
<html>
  <head><title>Archive</title></head>
  <body>
    <h1>Archive</h1>
    <div id="content">
      <div id="content-inner">
        <div id="wrapper">
          <div id="main">
            <div id="main-inner">
              <div class="archive-entries">
                <section class="archive-entry">
                  <a class="entry-title-link" href="{base_url}/archive/2025/06/03">Title 3</a>
                </section>
                <section class="archive-entry">
                  <a class="entry-title-link" href="{base_url}/archive/2025/06/02">Title 2</a>
                </section>
                <section class="archive-entry">
                  <a class="entry-title-link" href="{base_url}/archive/2025/06/01">Title 1</a>
                </section>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </body>
</html>""",
        )
    )

    _main(
        f"{base_url}/archive/2025/06",
        tmp_path / "titles.jsonl",
        save_as_title_list=False,
    )

    expected = f"""\
{{"title": "Title 3", "url": "{base_url}/archive/2025/06/03"}}
{{"title": "Title 2", "url": "{base_url}/archive/2025/06/02"}}
{{"title": "Title 1", "url": "{base_url}/archive/2025/06/01"}}"""
    assert (tmp_path / "titles.jsonl").read_text(encoding="utf8") == expected


@respx.mock
def test_fetch_multiple_archive_page(tmp_path):
    base_url = "https://example.hatenablog.com"

    respx.get(f"{base_url}/archive/2025/07", params="page=2").mock(
        return_value=Response(
            200,
            text=f"""\
<!DOCTYPE html>
<html>
  <head><title>Archive (Page 2)</title></head>
  <body>
    <h1>Archive</h1>
    <div id="content">
      <div id="content-inner">
        <div id="wrapper">
          <div id="main">
            <div id="main-inner">
              <div class="archive-entries">
                <section class="archive-entry">
                  <a class="entry-title-link" href="{base_url}/archive/2025/07/01">Title 1</a>
                </section>
              </div>
              <div class="pager">
                <span class="pager-prev">
                  <a href="{base_url}/archive/2025/07" class="test-pager-prev" rel="prev">前のページ</a>
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </body>
</html>""",
        )
    )

    respx.get(f"{base_url}/archive/2025/07").mock(
        return_value=Response(
            200,
            text=f"""\
<!DOCTYPE html>
<html>
  <head><title>Archive</title></head>
  <body>
    <h1>Archive</h1>
    <div id="content">
      <div id="content-inner">
        <div id="wrapper">
          <div id="main">
            <div id="main-inner">
              <div class="archive-entries">
                <section class="archive-entry">
                  <a class="entry-title-link" href="{base_url}/archive/2025/07/03">Title 3</a>
                </section>
                <section class="archive-entry">
                  <a class="entry-title-link" href="{base_url}/archive/2025/07/02">Title 2</a>
                </section>
              </div>
            </div>
            <div class="pager">
              <span class="pager-next">
                <a href="{base_url}/archive/2025/07?page=2" class="test-pager-next" rel="next">次のページ</a>
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </body>
</html>""",
        )
    )

    _main(
        f"{base_url}/archive/2025/07",
        tmp_path / "titles.txt",
        save_as_title_list=True,
    )

    expected = """- Title 3
- Title 2
- Title 1"""
    assert (tmp_path / "titles.txt").read_text(encoding="utf8") == expected


@respx.mock
def test_fetch_retries_after_429_on_paginated_request(tmp_path, monkeypatch):
    sleeps = []
    monkeypatch.setattr(http_client, "_sleep", sleeps.append)

    base_url = "https://example.hatenablog.com"

    respx.get(f"{base_url}/archive/2025/07", params="page=2").mock(
        side_effect=[
            Response(429, headers={"Retry-After": "30"}),
            Response(
                200,
                text=f"""\
<!DOCTYPE html>
<html>
  <head><title>Archive (Page 2)</title></head>
  <body>
    <h1>Archive</h1>
    <div id="content">
      <div id="content-inner">
        <div id="wrapper">
          <div id="main">
            <div id="main-inner">
              <div class="archive-entries">
                <section class="archive-entry">
                  <a class="entry-title-link" href="{base_url}/archive/2025/07/01">Title 1</a>
                </section>
              </div>
              <div class="pager">
                <span class="pager-prev">
                  <a href="{base_url}/archive/2025/07" class="test-pager-prev" rel="prev">前のページ</a>
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </body>
</html>""",
            ),
        ]
    )

    respx.get(f"{base_url}/archive/2025/07").mock(
        return_value=Response(
            200,
            text=f"""\
<!DOCTYPE html>
<html>
  <head><title>Archive</title></head>
  <body>
    <h1>Archive</h1>
    <div id="content">
      <div id="content-inner">
        <div id="wrapper">
          <div id="main">
            <div id="main-inner">
              <div class="archive-entries">
                <section class="archive-entry">
                  <a class="entry-title-link" href="{base_url}/archive/2025/07/03">Title 3</a>
                </section>
                <section class="archive-entry">
                  <a class="entry-title-link" href="{base_url}/archive/2025/07/02">Title 2</a>
                </section>
              </div>
            </div>
            <div class="pager">
              <span class="pager-next">
                <a href="{base_url}/archive/2025/07?page=2" class="test-pager-next" rel="next">次のページ</a>
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </body>
</html>""",
        )
    )

    _main(
        f"{base_url}/archive/2025/07",
        tmp_path / "titles.txt",
        save_as_title_list=True,
    )

    expected = """- Title 3
- Title 2
- Title 1"""
    assert (tmp_path / "titles.txt").read_text(encoding="utf8") == expected
    assert sleeps == [30.0]
