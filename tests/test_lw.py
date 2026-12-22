# harvest provenance: `vector` from harvestwright model harvest baidu-unlimited-svg (https://huggingface.co/baidu/Unlimited-SVG, MIT), 2026-12-17; written fresh from the card's documented call.
import pathlib, subprocess, sys, tempfile, unittest

from test_comfy_queue import Server, done, failed

LW = pathlib.Path(__file__).resolve().parents[1] / "skills" / "logowright" / "scripts" / "lw.py"


def run(*args):
    return subprocess.run([sys.executable, str(LW), *args], capture_output=True, text=True)


class LwTests(unittest.TestCase):
    def test_prompt(self):
        r = run("prompt", "--subject", "a red pencil", "--colors", "crimson and cream")
        self.assertEqual(r.returncode, 0)
        self.assertIn("a red pencil", r.stdout)
        self.assertIn("no text, no letters", r.stdout)

    def test_render_keeps_the_good_seeds_and_names_the_bad_one(self):
        entries = [done("a.png"), failed(node_type="KSampler", exception_message="Allocation on device"), done("c.png")]
        s = Server(entry=lambda n: entries[n], files={"a.png": b"one", "c.png": b"three"})
        self.addCleanup(s.close)
        with tempfile.TemporaryDirectory() as d:
            r = run("render", "--name", "x", "--subject", "a pencil", "--seeds", "1", "2", "3", "--host", s.url, "--out", d)
            self.assertEqual(r.returncode, 1)
            self.assertIn("seed 2: ComfyUI stopped job", r.stderr)
            self.assertIn("KSampler: Allocation on device", r.stderr)
            self.assertEqual({p.name: p.read_bytes() for p in pathlib.Path(d).glob("*.png")}, {"x_1.png": b"one", "x_3.png": b"three"})
            self.assertIn("a pencil", (pathlib.Path(d) / "x.prompt.json").read_text())
        self.assertEqual([g["7"]["inputs"]["seed"] for g in s.graphs], [1, 2, 3])

    def test_render_does_not_wait_behind_a_seed_that_ran_out_of_time(self):
        s = Server(phase="running")
        self.addCleanup(s.close)
        with tempfile.TemporaryDirectory() as d:
            r = run("render", "--name", "x", "--subject", "a pencil", "--seeds", "1", "2", "--host", s.url, "--out", d, "--timeout", "1")
        self.assertEqual(r.returncode, 1)
        self.assertRegex(r.stderr, r"seed 1: job \S+ was not done after")
        self.assertRegex(r.stderr, r"seed 2: job \S+ is behind job \S+, which did not finish")

    def test_render_shows_why_the_graph_was_refused(self):
        s = Server(refuse={"error": {"message": "Prompt outputs failed validation"}, "node_errors": {
            "1": {"class_type": "UNETLoader", "errors": [{"message": "Value not in list", "details": "unet_name"}]}}})
        self.addCleanup(s.close)
        with tempfile.TemporaryDirectory() as d:
            r = run("render", "--name", "x", "--subject", "a pencil", "--host", s.url, "--out", d)
        self.assertEqual(r.returncode, 1)
        self.assertIn("node 1 (UNETLoader): Value not in list", r.stderr)

    def test_find_local(self):
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            self.assertEqual(run("find", d).returncode, 1)
            (root / "assets").mkdir()
            (root / "assets" / "logo.svg").write_text("<svg/>")
            (root / "examples").mkdir()
            (root / "examples" / "icon.png").write_bytes(b"x")
            r = run("find", d)
            self.assertEqual(r.returncode, 0)
            self.assertIn("assets/logo.svg", r.stdout)
            self.assertNotIn("examples", r.stdout)

    def test_install_and_check(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow missing")
        with tempfile.TemporaryDirectory() as d:
            repo = pathlib.Path(d)
            (repo / ".claude-plugin").mkdir()
            src = repo / "pick.png"
            Image.new("RGB", (1024, 768), (20, 40, 200)).save(src)
            self.assertEqual(run("check", "--repo", d).returncode, 1)
            r = run("install", str(src), "--repo", d, "--prompt", "p", "--seed", "22")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(Image.open(repo / ".github/images/logo.png").size, (512, 512))
            self.assertTrue((repo / ".claude-plugin/icon.png").exists())
            self.assertIn('"seed": 22', (repo / ".github/images/images.recipe.json").read_text())
            r = run("check", "--repo", d)
            self.assertEqual(r.returncode, 0, r.stdout)

    def test_install_keeps_existing_icon(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow missing")
        with tempfile.TemporaryDirectory() as d:
            repo = pathlib.Path(d)
            (repo / ".claude-plugin").mkdir()
            icon = repo / ".claude-plugin/icon.png"
            Image.new("RGB", (64, 64), (1, 2, 3)).save(icon)
            before = icon.read_bytes()
            src = repo / "pick.png"
            Image.new("RGB", (600, 600), (9, 9, 9)).save(src)
            run("install", str(src), "--repo", d)
            self.assertEqual(icon.read_bytes(), before)

    def test_sheet(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow missing")
        with tempfile.TemporaryDirectory() as d:
            a = pathlib.Path(d) / "a.png"; b = pathlib.Path(d) / "b.png"
            Image.new("RGB", (100, 100)).save(a); Image.new("RGB", (100, 100)).save(b)
            out = pathlib.Path(d) / "s.png"
            self.assertEqual(run("sheet", str(a), str(b), "--out", str(out)).returncode, 0)
            self.assertTrue(out.exists())

    # vector tests: added with the Unlimited-SVG harvest (2026-12-17)
    def test_svg_stats(self):
        sys.path.insert(0, str(LW.parent))
        import lw
        self.assertEqual(lw.svg_stats('<svg><path d="M0 0"/><rect/></svg>'), {"valid": True, "bytes": 34, "elements": 2})
        self.assertFalse(lw.svg_stats("<svg><path></svg>")["valid"])

    def test_vector_vtracer(self):
        try:
            from PIL import Image, ImageDraw
            import vtracer  # noqa: F401
        except ImportError:
            self.skipTest("Pillow and vtracer needed")
        with tempfile.TemporaryDirectory() as d:
            src = pathlib.Path(d) / "logo.png"
            im = Image.new("RGB", (128, 128), "navy"); ImageDraw.Draw(im).ellipse((32, 32, 96, 96), fill="gold"); im.save(src)
            r = run("vector", str(src), "--repo", d)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            svg = pathlib.Path(d) / ".github" / "images" / "logo.svg"
            self.assertTrue(svg.read_text().rstrip().endswith("</svg>"))
            self.assertEqual(run("vector", str(src), "--repo", d).returncode, 1)  # exists, no --force
            self.assertEqual(run("vector", str(pathlib.Path(d) / "nope.png"), "--out", str(pathlib.Path(d) / "x.svg")).returncode, 2)

    def test_skill_header_is_plain_yaml(self):
        """An unquoted colon and space is not valid YAML: agents with a strict parser drop the skill (L-008)."""
        text = (pathlib.Path(__file__).resolve().parents[1] / "skills" / "logowright" / "SKILL.md").read_text(encoding="utf-8")
        head = dict(line.split(": ", 1) for line in text.split("---\n")[1].splitlines())
        self.assertEqual(head["name"], "logowright")
        self.assertRegex(head["description"], r'^"[^"\\]+"$')
        self.assertLessEqual(len(head["description"]) - 2, 1024)  # Copilot CLI drops a longer one


if __name__ == "__main__":
    unittest.main()
