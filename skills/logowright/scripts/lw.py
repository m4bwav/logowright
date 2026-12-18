#!/usr/bin/env python3
"""logowright CLI: find, prompt, render, sheet, install and check logos for a repo or project.

Stdlib only, except Pillow for sheet/install/check (pip install pillow), vtracer for `vector`, and
torch + transformers 4.46 in a separate venv for `vector --engine unlimited-svg`.

harvest provenance: `vector` from harvestwright model harvest baidu-unlimited-svg (https://huggingface.co/baidu/Unlimited-SVG, MIT), 2026-12-17; written fresh from the card's documented call.
"""
import argparse, copy, json, os, pathlib, re, subprocess, sys, time, urllib.request

ART = re.compile(r"(logo|icon|favicon)[^/]*\.(png|svg|ico|jpg|jpeg|webp)$", re.I)
SKIP = re.compile(r"(^|/)(node_modules|\.git|venv|\.venv|dist|build|examples?|tests?)/", re.I)
TAIL = ", simple shapes, thick outlines, centered on a plain dark background, no text, no letters"
IMG = pathlib.Path(".github/images")

WORKFLOW = {
    "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "z_image_turbo_bf16.safetensors", "weight_dtype": "default"}},
    "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_4b.safetensors", "type": "lumina2"}},
    "3": {"class_type": "VAELoader", "inputs": {"vae_name": "ae.safetensors"}},
    "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": ""}},
    "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": ""}},
    "6": {"class_type": "EmptySD3LatentImage", "inputs": {"width": 1024, "height": 1024, "batch_size": 1}},
    "7": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "seed": 11, "steps": 9, "cfg": 1.0,
          "sampler_name": "res_multistep", "scheduler": "simple", "positive": ["4", 0],
          "negative": ["5", 0], "latent_image": ["6", 0], "denoise": 1.0}},
    "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["3", 0]}},
    "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": "logowright"}},
}
MODEL_NOTE = "Z-Image Turbo (z_image_turbo_bf16), qwen_3_4b, ae; 9 steps res_multistep cfg 1"


def pil():
    try:
        from PIL import Image, ImageDraw
        return Image, ImageDraw
    except ImportError:
        sys.exit("Pillow is needed for this command: pip install pillow")


def cmd_find(a):
    t = a.target
    if re.fullmatch(r"[\w.-]+/[\w.-]+", t) and not pathlib.Path(t).exists():
        out = subprocess.run(["gh", "api", f"repos/{t}/git/trees/HEAD?recursive=1", "--jq", ".tree[].path"],
                             capture_output=True, text=True)
        if out.returncode:
            sys.exit(out.stderr.strip())
        paths = out.stdout.split()
    else:
        root = pathlib.Path(t)
        paths = [p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()]
    hits = [p for p in paths if ART.search(p) and (a.all or not SKIP.search(p))]
    for p in hits:
        print(p)
    if not hits:
        print("no existing logo or icon art: safe to draw one", file=sys.stderr)
    return 0 if hits else 1


def build_prompt(subject, colors):
    return f"flat vector app icon, {subject}, {colors} colors{TAIL}"


def cmd_prompt(a):
    print(build_prompt(a.subject, a.colors))


def cmd_render(a):
    prompt = a.prompt or build_prompt(a.subject, a.colors)
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    host = a.host.rstrip("/")
    jobs = []
    for s in a.seeds:
        wf = copy.deepcopy(WORKFLOW)
        wf["4"]["inputs"]["text"] = prompt
        wf["7"]["inputs"]["seed"] = s
        wf["9"]["inputs"]["filename_prefix"] = f"logowright_{a.name}_{s}"
        req = urllib.request.Request(host + "/prompt", json.dumps({"prompt": wf}).encode(),
                                     {"Content-Type": "application/json"})
        jobs.append((s, json.load(urllib.request.urlopen(req))["prompt_id"]))
    deadline = time.time() + a.timeout
    for s, pid in jobs:
        while True:
            h = json.load(urllib.request.urlopen(f"{host}/history/{pid}"))
            if pid in h and h[pid].get("outputs"):
                img = h[pid]["outputs"]["9"]["images"][0]
                q = f"filename={img['filename']}&subfolder={img['subfolder']}&type=output"
                dest = out / f"{a.name}_{s}.png"
                dest.write_bytes(urllib.request.urlopen(f"{host}/view?{q}").read())
                print(dest)
                break
            if time.time() > deadline:
                sys.exit(f"timed out waiting for seed {s}")
            time.sleep(2)
    (out / f"{a.name}.prompt.json").write_text(json.dumps({"prompt": prompt, "seeds": a.seeds}, indent=1) + "\n", newline="\n")


def cmd_sheet(a):
    Image, ImageDraw = pil()
    files = [pathlib.Path(f) for f in a.images]
    cell, small = 256, 32
    sheet = Image.new("RGB", (len(files) * (cell + 16) + 16, cell + small + 48), (240, 240, 240))
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(files):
        im = Image.open(f).convert("RGB")
        x = 16 + i * (cell + 16)
        sheet.paste(im.resize((cell, cell), Image.LANCZOS), (x, 8))
        sheet.paste(im.resize((small, small), Image.LANCZOS), (x, cell + 14))
        d.text((x + small + 8, cell + 22), f.stem[-24:], fill=(0, 0, 0))
    sheet.save(a.out)
    print(a.out)


def cmd_install(a):
    Image, _ = pil()
    repo = pathlib.Path(a.repo)
    src = Image.open(a.image).convert("RGBA")
    w, h = src.size
    if w != h:
        side = min(w, h)
        src = src.crop(((w - side) // 2, (h - side) // 2, (w + side) // 2, (h + side) // 2))
    d = repo / IMG; d.mkdir(parents=True, exist_ok=True)
    logo = src.resize((512, 512), Image.LANCZOS)
    logo.save(d / "logo.png")
    logo.save(d / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    written = [d / "logo.png", d / "favicon.ico"]
    if a.plugin or (repo / ".claude-plugin").is_dir():
        icon = repo / ".claude-plugin" / "icon.png"
        if icon.exists() and not a.force and not a.exported:
            print(f"kept existing {icon} (use --force to replace)")
        elif not a.exported:
            icon.parent.mkdir(exist_ok=True)
            logo.save(icon); written.append(icon)
    recipe_path = d / "images.recipe.json"
    recipe = json.loads(recipe_path.read_text()) if recipe_path.exists() else {}
    entry = {"source": a.source or str(pathlib.Path(a.image).name), "size": "512x512", "favicon": "16/32/48 from logo",
             "date": time.strftime("%Y-%m-%d")}
    if a.prompt:
        entry.update(prompt=a.prompt, seed=a.seed, model=MODEL_NOTE)
    if a.exported:
        entry["exported_from"] = a.exported
    recipe["logo"] = entry
    recipe_path.write_text(json.dumps(recipe, indent=1) + "\n", newline="\n")
    written.append(recipe_path)
    for p in written:
        print(p)


def cmd_check(a):
    Image, _ = pil()
    repo = pathlib.Path(a.repo); bad = []
    logo, fav = repo / IMG / "logo.png", repo / IMG / "favicon.ico"
    if not logo.exists():
        bad.append("missing .github/images/logo.png")
    else:
        im = Image.open(logo)
        if im.size[0] != im.size[1]:
            bad.append(f"logo.png not square: {im.size}")
        elif im.size[0] < 256:
            bad.append(f"logo.png too small: {im.size}")
    if not fav.exists():
        bad.append("missing .github/images/favicon.ico")
    else:
        sizes = Image.open(fav).info.get("sizes", set())
        if not {(16, 16), (32, 32)} <= set(sizes):
            bad.append(f"favicon.ico lacks 16 and 32 px: {sorted(sizes)}")
    if (repo / ".claude-plugin").is_dir() and not (repo / ".claude-plugin" / "icon.png").exists():
        bad.append("plugin without .claude-plugin/icon.png")
    for b in bad:
        print("FAIL", b)
    if not bad:
        print("OK", repo)
    return 1 if bad else 0


# vector: written fresh from a harvestwright model harvest of baidu/Unlimited-SVG (MIT), 2026-12-17;
# only the call documented on its model card is followed, no code copied.
def svg_stats(svg):
    """Valid XML, byte size and drawing-element count of an SVG string."""
    import xml.etree.ElementTree as ET
    try:
        ET.fromstring(svg); ok = True
    except ET.ParseError:
        ok = False
    n = len(re.findall(r"<(path|rect|circle|ellipse|polygon|polyline|line)\b", svg))
    return {"valid": ok, "bytes": len(svg.encode()), "elements": n}


def usvg_convert(image, model_dir):
    """Redraw a logo PNG as SVG with baidu/Unlimited-SVG. Needs a CUDA GPU with ~13 GB free.
    Card's documented call: pad to 2048 on gray, prompt '<image> SVG:', greedy decoding."""
    import tempfile
    import torch
    from PIL import Image, ImageOps
    from safetensors.torch import load_file
    from transformers import AutoModel, AutoTokenizer
    md = pathlib.Path(model_dir)
    tok = AutoTokenizer.from_pretrained(str(md), trust_remote_code=True)
    weights = sorted(md.glob("model*.safetensors"))
    model = AutoModel.from_pretrained(str(md), trust_remote_code=True, use_safetensors=True,
                                      torch_dtype=torch.bfloat16, attn_implementation="eager",
                                      low_cpu_mem_usage=False, state_dict=load_file(str(weights[0]))).eval().cuda()
    gen = model.generate

    def greedy(*args, **kw):
        kw.pop("temperature", None)
        kw.update(max_new_tokens=30000, no_repeat_ngram_size=0, do_sample=False, repetition_penalty=1)
        return gen(*args, **kw)
    model.generate = greedy
    with tempfile.TemporaryDirectory() as d:
        prep = pathlib.Path(d) / "in.png"
        im = Image.open(image)
        if im.mode in ("RGBA", "LA", "P"):
            rgba = im.convert("RGBA"); bg = Image.new("RGB", rgba.size, "white")
            bg.paste(rgba, mask=rgba.getchannel("A")); im = bg
        ImageOps.pad(im.convert("RGB"), (2048, 2048), method=Image.Resampling.BICUBIC, color=(127, 127, 127)).save(prep)
        with torch.inference_mode():
            raw = model.infer(tok, prompt="<image> SVG:", image_file=str(prep), output_path=d, base_size=2048,
                              image_size=2048, crop_mode=False, eval_mode=True)
    m = re.search(r"<svg\b.*?</svg>", raw or "", re.S)
    if not m:
        raise RuntimeError("Unlimited-SVG returned no complete <svg> element")
    return m.group()


def cmd_vector(a):
    out = pathlib.Path(a.out) if a.out else pathlib.Path(a.repo) / IMG / "logo.svg"
    if out.exists() and not a.force:
        print(f"{out} exists; --force to replace"); return 1
    if not pathlib.Path(a.image).is_file():
        print("FAIL no such image:", a.image); return 2
    if a.engine == "unlimited-svg" and not a.worker:
        a.model = a.model or os.environ.get("LW_USVG_MODEL"); a.python = a.python or os.environ.get("LW_USVG_PYTHON")
        if not (a.model and pathlib.Path(a.model).is_dir()):
            print("FAIL unlimited-svg needs --model <local weights folder> (or LW_USVG_MODEL)"); return 2
    t = time.time()
    if a.engine == "vtracer":
        try:
            import vtracer
        except ImportError:
            sys.exit("vtracer is needed: pip install vtracer")
        if hasattr(vtracer, "convert_bytes"):
            svg = vtracer.convert_bytes(pathlib.Path(a.image).read_bytes())
        else:  # older wheel under the same version number; its raw-bytes call segfaults on Python 3.14, the file call works
            import tempfile
            with tempfile.TemporaryDirectory() as d:
                tmp = pathlib.Path(d) / "out.svg"
                vtracer.convert_image_to_svg_py(str(a.image), str(tmp))
                svg = tmp.read_text(encoding="utf-8")
    elif a.python and not a.worker:
        args = [a.python, str(pathlib.Path(__file__).resolve()), "vector", a.image, "--engine", a.engine,
                "--model", a.model, "--out", str(out), "--worker"] + (["--force"] if a.force else [])
        return subprocess.run(args).returncode
    else:
        svg = usvg_convert(a.image, a.model)
    secs = time.time() - t
    st = svg_stats(svg)
    if not st["valid"]:
        print("FAIL invalid SVG from", a.engine); return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg, encoding="utf-8", newline="\n")  # L-003
    print(f"{out} engine={a.engine} bytes={st['bytes']} elements={st['elements']} secs={secs:.1f}")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="lw.py", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("find", help="list existing logo/icon art in a folder or owner/repo")
    f.add_argument("target"); f.add_argument("--all", action="store_true", help="include examples/tests/build folders")
    f.set_defaults(fn=cmd_find)
    pr = sub.add_parser("prompt", help="print a logo prompt")
    pr.add_argument("--subject", required=True); pr.add_argument("--colors", required=True)
    pr.set_defaults(fn=cmd_prompt)
    r = sub.add_parser("render", help="render candidates on a ComfyUI host with Z-Image Turbo")
    r.add_argument("--name", required=True); r.add_argument("--prompt")
    r.add_argument("--subject"); r.add_argument("--colors", default="navy and amber")
    r.add_argument("--seeds", type=int, nargs="+", default=[11, 22, 33, 44])
    r.add_argument("--host", default="http://127.0.0.1:8188"); r.add_argument("--out", default="logo-candidates")
    r.add_argument("--timeout", type=int, default=1800)
    r.set_defaults(fn=cmd_render)
    s = sub.add_parser("sheet", help="contact sheet with a 32 px copy of each candidate")
    s.add_argument("images", nargs="+"); s.add_argument("--out", default="logo-sheet.png")
    s.set_defaults(fn=cmd_sheet)
    i = sub.add_parser("install", help="write logo.png, favicon.ico, plugin icon.png and the recipe")
    i.add_argument("image"); i.add_argument("--repo", default=".")
    i.add_argument("--plugin", action="store_true"); i.add_argument("--force", action="store_true")
    i.add_argument("--prompt"); i.add_argument("--seed", type=int); i.add_argument("--source")
    i.add_argument("--exported", help="path of existing art this logo was exported from")
    i.set_defaults(fn=cmd_install)
    v = sub.add_parser("vector", help="write logo.svg from the picked PNG (vtracer, or Unlimited-SVG on a GPU)")
    v.add_argument("image"); v.add_argument("--repo", default="."); v.add_argument("--out")
    v.add_argument("--engine", choices=["vtracer", "unlimited-svg"], default="vtracer")
    v.add_argument("--model", help="local folder of the Unlimited-SVG weights (or LW_USVG_MODEL)")
    v.add_argument("--python", help="venv python with torch + transformers 4.46 (or LW_USVG_PYTHON)")
    v.add_argument("--force", action="store_true")
    v.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    v.set_defaults(fn=cmd_vector)
    c = sub.add_parser("check", help="check a repo has a square logo, a favicon and a plugin icon")
    c.add_argument("--repo", default="."); c.set_defaults(fn=cmd_check)
    a = p.parse_args(argv)
    if a.cmd == "render" and not (a.prompt or a.subject):
        p.error("render needs --prompt or --subject")
    sys.exit(a.fn(a) or 0)


if __name__ == "__main__":
    main()
