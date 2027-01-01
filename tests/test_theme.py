# tests/test_theme.py

import json
import re
import subprocess
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

THEME = Path(__file__).resolve().parent.parent

POSTS = {
    "content/posts/first.md": "---\ntitle: First\ndate: 2026-01-01\ndescription: First description\n---\nText\n",
    "content/posts/second.md": "---\ntitle: Second\ndate: 2026-01-02\n---\nText\n",
    "content/posts/third.md": "---\ntitle: Third\ndate: 2026-01-03\n---\nText\n",
}


def build(params=None, files=None, minify=False, **config):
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
            path.write_bytes(content if isinstance(content, bytes) else content.encode())
        result = subprocess.run(
            ["hugo", "--source", site, "--themesDir", THEME.parent, "--destination", site / "public", "--panicOnWarning", f"--minify={str(minify).lower()}"],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise AssertionError(f"hugo failed:\n{result.stdout}\n{result.stderr}")
        return {str(page.relative_to(site / "public")): page.read_text() for page in (site / "public").rglob("*.html")}


def build_post(body, **options):
    page = f"---\ntitle: Tested\ndate: 2026-01-04\n---\n{body}\n"
    return build(files={"content/posts/tested.md": page}, **options)["posts/tested/index.html"]


def png(width=8, height=8):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    pixels = (b"\x00" + b"\xff\x80\x00" * width) * height
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b"")


def build_terminal(body, prompt="me@host:~$", files=None, **options):
    page = f'---\ntitle: Tested\n---\n{{{{< terminal prompt="{prompt}" >}}}}\n{body}\n{{{{< /terminal >}}}}\n'
    html = build(files={"content/posts/tested.md": page, "assets/photo.png": png(), **(files or {})}, **options)
    return html["posts/tested/index.html"]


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

    def test_meta_description(self):
        pages = build()
        self.assertIn('<meta name="description" content="First description" />', pages["posts/first/index.html"])
        self.assertRegex(pages["posts/second/index.html"], r'<meta name="description" content="Text\s*" />')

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


class TerminalTest(unittest.TestCase):
    def test_commands_and_output(self):
        html = build_terminal("$ whoami\nme\n\n$ id")
        self.assertRegex(html, r'me@host:~\$</span> <span class="terminal-command"[^>]*>whoami</span>')
        self.assertRegex(html, r'<span class="terminal-line terminal-output"[^>]*>me</span><br>')
        self.assertEqual(html.count('class="terminal-command"'), 2)
        self.assertEqual(html.count('class="terminal-cursor"'), 1)

    def test_commands_wait_for_the_previous_ones(self):
        html = build_terminal("$ whoami\nme\n$ id")
        starts = [float(start) for start in re.findall(r"--start: ([\d.]+)s", html)]
        self.assertEqual(starts, sorted(starts))
        self.assertIn("--typing: 0.30s; --length: 6", html)

    def test_long_lists_break_after_a_comma(self):
        self.assertIn("one,<wbr>two,<wbr>three</span>", build_terminal("one,two,three"))

    def test_long_lists_continue_in_their_column(self):
        html = build_terminal("cloud  2 aws,azure\nText, with a comma")
        self.assertRegex(html, r'--indent: 9">cloud  2 aws,<wbr>azure</span>')
        self.assertRegex(html, r'--indent: 0">Text,<wbr> with a comma</span>')

    def test_columns_survive_minify(self):
        image = '{{< terminal_image src="photo.png" alt="" >}}\nA: one\n   two\n{{< /terminal_image >}}'
        html = build_terminal(f"cloud    2  aws\n{image}", minify=True)
        self.assertIn("cloud    2  aws", html)
        self.assertIn("<br>   two", html)

    def test_text_is_never_html(self):
        attack = "<script>alert(1)</script><img src=x onerror=alert(1)>"
        html = build_terminal(
            f"$ {attack}\n{attack}\n"
            f"{{{{< terminal_image src=\"photo.png\" alt=`\"><script>alert(1)</script>` >}}}}\n"
            f"{attack}\nKey{attack}: {attack}\n{{{{< /terminal_image >}}}}",
            prompt="<script>alert(1)</script>",
        )
        self.assertNotIn("<script", html)
        self.assertNotIn("<img src=x", html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)

    def test_image_is_processed_and_the_original_is_not_published(self):
        html = build_terminal('{{< terminal_image src="photo.png" alt="A photo" >}}\nOS: Linux\n{{< /terminal_image >}}')
        self.assertRegex(html, r'<img src="/photo_hu_?[^"]+\.png" width="368" height="368" alt="A photo">')
        self.assertNotIn('"/photo.png"', html)
        self.assertIn('<span class="terminal-prompt">me@host</span><br>-------<br>', html)
        self.assertIn('<span class="terminal-prompt">OS:</span> Linux', html)

    def test_image_accepts_colors(self):
        build_terminal('{{< terminal_image src="photo.png" alt="" colors="000000, ff8000" >}}{{< /terminal_image >}}')

    def test_bad_image_parameters_are_refused(self):
        bad = {
            "is not a color": 'src="photo.png" colors="000000,red;}"',
            "needs at least 2 colors": 'src="photo.png" colors="000000"',
            "is not in assets": 'src="../hugo.json"',
            "is not a gif, jpeg, png or webp": 'src="photo.svg"',
        }
        for message, parameters in bad.items():
            with self.subTest(parameters=parameters), self.assertRaisesRegex(AssertionError, message):
                build_terminal(
                    f"{{{{< terminal_image {parameters} >}}}}{{{{< /terminal_image >}}}}",
                    files={"assets/photo.svg": '<svg xmlns="http://www.w3.org/2000/svg"/>'},
                )

    def test_image_outside_a_terminal_is_refused(self):
        with self.assertRaisesRegex(AssertionError, "must be inside terminal"):
            build_post('{{< terminal_image src="photo.png" >}}{{< /terminal_image >}}')


if __name__ == "__main__":
    unittest.main()

# eof
