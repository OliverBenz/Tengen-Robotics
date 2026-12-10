"""Every relative link in the Markdown documents and HTML guides points at a file that exists, and no file names an
absolute path on someone's machine (cross-references survive moves and renames)."""
import os
import re
import sys
import subprocess
import unittest

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
MD_LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
HTML_REF = re.compile(r'(?:src|href)="([^"]+)"')
SKIP = ("http://", "https://", "mailto:", "#", "data:", "javascript:")


def tracked():
    out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=REPO, capture_output=True, text=True).stdout
    return [f for f in out.split("\n") if f and os.path.exists(os.path.join(REPO, f))]


def broken(path, refs):
    miss = []
    for r in refs:
        r = r.split("#")[0].split("?")[0]
        if not r or r.startswith(SKIP):
            continue
        if not os.path.exists(os.path.normpath(os.path.join(REPO, os.path.dirname(path), r))):
            miss.append(r)
    return miss


class TestLinks(unittest.TestCase):
    def test_markdown_links(self):
        bad = {f: m for f in tracked() if f.endswith(".md") for m in [broken(f, MD_LINK.findall(open(os.path.join(REPO, f)).read()))] if m}
        self.assertEqual(bad, {}, "broken Markdown links")

    def test_html_links(self):
        bad = {f: m for f in tracked() if f.endswith(".html") for m in [broken(f, HTML_REF.findall(open(os.path.join(REPO, f)).read()))] if m}
        self.assertEqual(bad, {}, "broken links in the HTML guides")

    def test_no_absolute_home_paths(self):
        bad = []
        for f in tracked():
            if f.endswith((".py", ".md", ".sh", ".tex", ".html", ".json", ".txt", ".toml")):
                if re.search(r"/home/[a-z]|C:\\\\Users", open(os.path.join(REPO, f), errors="replace").read()):
                    bad.append(f)
        self.assertEqual(bad, [], "absolute paths of a local machine")

    def test_no_png_metadata(self):
        """FreeCAD writes the local file path into every screenshot (Title); the render scripts strip it
        (hardware/lib/pngmeta.py). A committed PNG must carry no text fields."""
        sys.path.insert(0, os.path.join(REPO, "arm", "hardware", "lib"))
        import pngmeta
        bad = {f: pngmeta.text_fields(os.path.join(REPO, f)) for f in tracked() if f.endswith(".png")}
        self.assertEqual({f: t for f, t in bad.items() if t}, {}, "PNG text fields (python3 hardware/lib/pngmeta.py <file>)")

    def test_no_system_paths_in_code(self):
        """Code must run on any OS: no /usr/ or /opt/ paths (FreeCAD's own modules: App.getHomePath()). Allowed: the
        shebang, and the font search list in cadlib/shapes.py."""
        bad = []
        for f in tracked():
            if f.endswith(".py") and not f.endswith("cadlib/shapes.py"):
                for i, ln in enumerate(open(os.path.join(REPO, f), errors="replace").read().splitlines()):
                    if re.search(r"[\"'](/usr/|/opt/)", ln) and not (i == 0 and ln.startswith("#!")):
                        bad.append(f"{f}:{i + 1}")
        self.assertEqual(bad, [], "system paths that exist on one OS only")


if __name__ == "__main__":
    unittest.main()
