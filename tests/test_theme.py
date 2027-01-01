# tests/test_theme.py

import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

THEME = Path(__file__).resolve().parent.parent

POSTS = {
    "content/posts/first.md": "---\ntitle: First\ndate: 2026-01-01\ndescription: First description\n---\nText\n",
    "content/posts/second.md": "---\ntitle: Second\ndate: 2026-01-02\n---\nText\n",
    "content/posts/third.md": "---\ntitle: Third\ndate: 2026-01-03\n---\nText\n",
}


def build(params=None, files=None, **config):
    site_config = {
        "baseURL": "https://example.org/",
        "title": "Test Site",
        "theme": THEME.name,
        "params": {"mainSections": ["posts"], **(params or {})},
        **config,
    }
    with tempfile.TemporaryDirectory() as directory:
        site = Path(directory)
        (site / "hugo.json").write_text(json.dumps(site_config))
        for name, content in {**POSTS, **(files or {})}.items():
            path = site / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        result = subprocess.run(
            ["hugo", "--source", site, "--themesDir", THEME.parent, "--destination", site / "public", "--panicOnWarning"],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise AssertionError(f"hugo failed:\n{result.stdout}\n{result.stderr}")
        return {str(page.relative_to(site / "public")): page.read_text() for page in (site / "public").rglob("*.html")}


def build_post(body, **options):
    page = f"---\ntitle: Tested\ndate: 2026-01-04\n---\n{body}\n"
    return build(files={"content/posts/tested.md": page}, **options)["posts/tested/index.html"]


class DefaultsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = build()
        cls.home = cls.pages["index.html"]
        cls.post = cls.pages["posts/second/index.html"]

    def test_home_lists_the_posts_with_their_description(self):
        for title in ("First", "Second", "Third"):
            self.assertIn(f">{title}</a>", self.home)
        self.assertIn("<p>First description</p>", self.home)

    def test_optional_features_are_off(self):
        self.assertNotIn('id="social"', self.post)
        self.assertNotIn("This work is licensed under", self.post)
        self.assertNotIn('class="post-nav"', self.post)
        self.assertNotIn("Latest Posts", self.post)

    def test_there_is_no_javascript(self):
        for name, html in self.pages.items():
            with self.subTest(page=name):
                self.assertNotIn("<script", html)

    def test_nothing_is_loaded_from_other_sites(self):
        for name, html in self.pages.items():
            with self.subTest(page=name):
                self.assertNotRegex(html, r'<(script|img|iframe)[^>]*\ssrc="?(https?:)?//')
                self.assertNotRegex(html, r'<link[^>]*rel="stylesheet"[^>]*href="?(https?:)?//')


class SourceTest(unittest.TestCase):
    def test_the_nag_is_the_only_javascript(self):
        javascript = re.compile(r"<script|javascript:|\son[a-z]+\s*=\s*[\"']", re.IGNORECASE)
        templates = [path for path in (THEME / "layouts").rglob("*.html") if javascript.search(path.read_text())]
        self.assertEqual([path.name for path in templates], ["disablejs.html"])
        self.assertEqual(list((THEME / "static").rglob("*.js")), [])


class ParametersTest(unittest.TestCase):
    def test_locale(self):
        self.assertIn('<html lang="de-DE">', build(locale="de-DE")["index.html"])

    def test_social(self):
        html = build({"social": [{"name": "GitHub", "url": "https://github.com/example"}]})["index.html"]
        self.assertIn('id="social"', html)
        self.assertIn('href="https://github.com/example"', html)

    def test_license(self):
        html = build({"license": {"name": "MIT", "url": "https://example.org/license"}})["index.html"]
        self.assertIn('href="https://example.org/license"', html)

    def test_brand_icon(self):
        html = build({"brandIconFile": "images/logo.svg"})["index.html"]
        self.assertIn('src="/images/logo.svg"', html)
        self.assertIn('<link rel="icon" type="image/svg+xml" href="/images/logo.svg">', html)

    def test_custom_stylesheets(self):
        html = build({"customStylesheets": ["css/custom.css"]})["index.html"]
        self.assertIn('href="/css/custom.css"', html)

    def test_date_format(self):
        html = build({"dateFmt": "02.01.2006"})["posts/second/index.html"]
        self.assertIn("<time>02.01.2026</time>", html)

    def test_time_is_shown_only_for_posts_with_a_time(self):
        page = "---\ntitle: Timed\ndate: 2026-01-04T20:43:33-03:00\n---\nText\n"
        pages = build({"dateFmt": "2006-01-02", "timeFmt": "15:04"}, {"content/posts/timed.md": page})
        self.assertIn("<time>2026-01-04 20:43</time>", pages["posts/timed/index.html"])
        self.assertIn("<time>2026-01-02</time>", pages["posts/second/index.html"])
        self.assertIn("<time>2026-01-04 20:43</time>", pages["index.html"])
        self.assertIn("<time>2026-01-02</time>", pages["index.html"])

    def test_post_navigation(self):
        html = build({"post_nav": {"enabled": True}})["posts/second/index.html"]
        self.assertIn("Previous Post</a>", html)
        self.assertIn("Next Post", html)

    def test_post_navigation_with_titles(self):
        html = build({"post_nav": {"enabled": True, "show_title": True}})["posts/second/index.html"]
        self.assertNotIn("Previous Post", html)
        self.assertRegex(html, r'href="/posts/(first|third)/">&#8612; (First|Third)</a>')

    def test_latest_posts(self):
        html = build({"latest": {"enabled": True, "count": 1}})["posts/second/index.html"]
        self.assertIn("Latest Posts", html)
        self.assertEqual(len(re.findall(r"<li><a href=", html)), 1)

    def test_javascript_nag(self):
        wiki = {"content/cheatsheets/_index.md": "---\ntitle: Cheatsheets\ntype: wiki\n---\n"}
        pages = build({"javascriptNag": {"enabled": True}}, wiki)
        for name in ("index.html", "posts/second/index.html", "cheatsheets/index.html"):
            with self.subTest(page=name):
                self.assertIn('id="disablejs-msg"', pages[name])
                self.assertEqual(pages[name].count("<script"), 1)

    def test_javascript_nag_message(self):
        html = build(
            {"javascriptNag": {"enabled": True, "messageFile": "message.html"}},
            {"message.html": "<p>Custom message</p>"},
        )["index.html"]
        self.assertIn("<p>Custom message</p>", html)

    def test_pagination(self):
        pages = build(pagination={"pagerSize": 2})
        self.assertIn("1 of 2", pages["index.html"])
        self.assertIn("Next Page", pages["index.html"])
        self.assertIn("2 of 2", pages["page/2/index.html"])


class ShortcodesTest(unittest.TestCase):
    def test_big_text(self):
        html = build_post("Channel {{< big_text >}}128{{< /big_text >}}, next")
        self.assertRegex(html, r'Channel <span style="[^"]*font-size: 2em[^"]*">128</span>, next')

    def test_notice(self):
        html = build_post("{{< notice >}}Some **bold** text{{< /notice >}}")
        self.assertRegex(html, r'<aside class="notice">\s*Some <strong>bold</strong> text\s*</aside>')

    def test_image(self):
        html = build_post('{{< image src="/images/a.png" alt="An image" position="center" >}}')
        self.assertRegex(html, r'<img src="/images/a.png"\s+alt="An image"\s+class="center"')

    def test_image_is_left_aligned_by_default(self):
        self.assertRegex(build_post('{{< image src="/images/a.png" >}}'), r'<img src="/images/a.png"\s+class="\s*left\s*"')

    def test_image_without_source_is_skipped(self):
        self.assertNotIn('alt="No source"', build_post('{{< image alt="No source" >}}'))

    def test_youtube_is_a_link_and_not_an_embedded_player(self):
        html = build_post('{{< youtube id="abc123" title="A video" >}}')
        self.assertIn('href="https://www.youtube.com/watch?v=abc123"', html)
        self.assertNotIn("<iframe", html)


class PagesTest(unittest.TestCase):
    def test_table_of_contents(self):
        html = build_post("## One\n\n### Inside\n\n## Two")
        self.assertIn('├── <a href="#one">One</a>', html)
        self.assertIn('│   └── <a href="#inside">Inside</a>', html)
        self.assertIn('└── <a href="#two">Two</a>', html)

    def test_other_sections_use_the_generic_template(self):
        files = {
            "content/projects/_index.md": "---\ntitle: Projects\n---\nAll projects\n",
            "content/projects/one.md": "---\ntitle: One\n---\nProject one\n",
        }
        pages = build(files=files)
        self.assertIn("<p>All projects</p>", pages["projects/index.html"])
        self.assertIn('<a href="/projects/one/">One</a>', pages["projects/index.html"])
        self.assertIn("<p>Project one</p>", pages["projects/one/index.html"])

    def test_link_preview(self):
        page = (
            "---\ntitle: Shared\ndate: 2026-01-04\ndescription: Shared description\n"
            'images: ["/images/banner.png"]\n---\nText\n'
        )
        html = build(files={"content/posts/shared.md": page})["posts/shared/index.html"]
        self.assertIn('<meta property="og:title" content="Shared">', html)
        self.assertIn('<meta property="og:description" content="Shared description">', html)
        self.assertIn('<meta property="og:image" content="https://example.org/images/banner.png">', html)
        self.assertIn('<meta name="twitter:card" content="summary_large_image">', html)

    def test_wiki(self):
        files = {
            "content/cheatsheets/_index.md": "---\ntitle: Cheatsheets\ntype: wiki\ndescription: All of them\n---\n",
            "content/cheatsheets/commands.md": "---\ntitle: Commands\ntype: wiki\ndescription: Useful commands\n---\nText\n",
        }
        pages = build(files=files, locale="en-GB")
        for name, description in (("cheatsheets", "All of them"), ("cheatsheets/commands", "Useful commands")):
            with self.subTest(page=name):
                html = pages[f"{name}/index.html"]
                self.assertIn('<html lang="en-GB">', html)
                self.assertIn(f"<p>{description}</p>", html)
                self.assertIn('class="sidebar"', html)


if __name__ == "__main__":
    unittest.main()

# eof
