"""Extract and verify individual approved technology tiles; no network or new artwork."""
from __future__ import annotations

import argparse
import base64
import copy
import html
import json
import re
import struct
import stat
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets" / "profile" / "tech-rows"
DEST = ROOT / "assets" / "profile" / "tech-icons"
README = ROOT / "README.md"
NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
Q = lambda n: f"{{{NS}}}{n}"
START = "<!-- TECH_ICONS:START -->"
END = "<!-- TECH_ICONS:END -->"
ROW_SIZES = (14, 12, 13, 10, 12, 11, 13, 10)
TAG_ALLOW = {"svg", "title", "rect", "path", "stop", "linearGradient", "radialGradient", "text", "defs", "g", "image", "circle", "ellipse", "feColorMatrix", "feBlend", "filter", "feFlood", "feOffset", "feGaussianBlur"}

def slug(label):
    if label in {"Next.js", "Node.js", "Tailwind CSS"}:
        return {"Next.js": "nextjs", "Node.js": "nodejs", "Tailwind CSS": "tailwindcss"}[label]
    n = re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")
    if not n or len(n) > 64:
        raise ValueError("Invalid icon label")
    return n

def assert_local_path(path):
    """Reject symlinks/reparse points and paths outside the checkout."""
    relative = path.relative_to(ROOT)
    current = ROOT
    for part in relative.parts:
        current = current / part
        try:
            info = current.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0):
            raise ValueError(f"Symlink or reparse point: {current.name}")


def validate_svg(icon):
    ids = [el.attrib["id"] for el in icon.iter() if "id" in el.attrib]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate SVG ID")
    refs = set(ids)
    for el in icon.iter():
        if not el.tag.startswith("{"+NS+"}") or el.tag.split("}")[-1] not in TAG_ALLOW:
            raise ValueError("Unexpected element")
        for k, v in el.attrib.items():
            attr = k.split("}")[-1].lower()
            if attr.startswith("on") or "@import" in v.lower() or "javascript:" in v.lower() or (attr == "style" and ("\\" in v or "expression(" in v.lower())):
                raise ValueError("Unexpected active content")
            if attr == "href":
                if v.startswith("#") and v[1:] in refs:
                    pass
                elif el.tag == Q("image") and v.startswith("data:image/png;base64,"):
                    b = base64.b64decode(v.split(",",1)[1], validate=True)
                    if not 24 <= len(b) <= 64_000 or b[:8] != b"\x89PNG\r\n\x1a\n" or b[12:16] != b"IHDR":
                        raise ValueError("Invalid embedded image")
                    w,h = struct.unpack(">II", b[16:24])
                    if not 0 < w <= 512 or not 0 < h <= 512:
                        raise ValueError("Embedded image too large")
                else:
                    raise ValueError("External or dangling SVG reference")
            for ref in re.findall(r"url\(\s*['\"]?([^)'\"]+)['\"]?\s*\)", v, flags=re.I):
                if not ref.startswith("#") or ref[1:] not in refs:
                    raise ValueError("Unresolved SVG local reference")

def build():
    files, rows, used = {}, [], set()
    assert_local_path(SOURCE)
    sources = sorted(SOURCE.glob("row-*.svg"))
    if [p.name for p in sources] != [f"row-{i:02}.svg" for i in range(1,9)]:
        raise ValueError("Unexpected row files")
    for number, (path, expected) in enumerate(zip(sources,ROW_SIZES),1):
        assert_local_path(path)
        source = path.read_text(encoding="utf-8")
        if re.search(r"<!\s*(?:DOCTYPE|ENTITY)",source,re.I):
            raise ValueError("Unexpected XML declaration")
        root = ET.fromstring(source)
        if root.tag != Q("svg") or root.attrib.get("viewBox") != "0 0 820 61":
            raise ValueError("Unexpected row geometry")
        tiles=[el for el in root if el.tag==Q("svg")]
        labels=root.findtext(Q("title"), "").split(" / ")
        if len(tiles)!=expected or len(labels)!=expected or len(root)!=expected+1:
            raise ValueError("Unexpected row count or shared output")
        xs=[int(e.attrib["x"]) for e in tiles]
        gaps=[i for i in range(1,len(xs)) if xs[i]-xs[i-1]>48]
        if xs[0]!=0 or xs[-1]!=777 or len(gaps)!=1 or any(xs[i]-xs[i-1]<48 for i in range(1,len(xs))):
            raise ValueError("Unexpected layout/group boundary")
        split=gaps[0]; groups=[[],[]]
        for index,(label,el) in enumerate(zip(labels,tiles)):
            label=label.strip()
            name=slug(label)+".svg"
            if name in used or not label:
                raise ValueError("Duplicate/missing name")
            used.add(name)
            if (el.attrib.get("viewBox"),el.attrib.get("width"),el.attrib.get("height"),el.attrib.get("y"))!=("0 0 48 48","43","43","5"):
                raise ValueError("Unexpected tile geometry")
            icon=copy.deepcopy(el)
            before=[ET.tostring(c,encoding="unicode") for c in el if c.tag!=Q("title")]
            symbolic=icon.find(Q("title")) is None
            title=icon.find(Q("title"))
            if title is None:
                title=ET.Element(Q("title"));icon.insert(0,title)
            title.text=label
            icon.attrib.pop("x");icon.attrib.pop("y")
            icon.attrib.update({"width":"48","height":"48","role":"img"})
            validate_svg(icon)
            content=ET.tostring(icon,encoding="utf-8",xml_declaration=True)+b"\n"
            parsed=ET.fromstring(content)
            if [ET.tostring(c,encoding="unicode") for c in parsed if c.tag!=Q("title")]!=before:
                raise ValueError("Artwork changed")
            files[name]=content
            groups[0 if index<split else 1].append({"label":label,"file":name,"symbolic":symbolic,"source_x":xs[index]})
        rows.append({"row":number,"source":path.name,"groups":groups})
    if len(files)!=95:
        raise ValueError("Unexpected total")
    files["manifest.json"]=(json.dumps({"count":len(used),"rows":rows},indent=2,ensure_ascii=False)+"\n").encode()
    index=["# RootSLK technology icon catalog","","95 independent 48×48 SVG files extracted from the eight original approved rows. Tiles retain the original vector/raster artwork, colors and backgrounds. Some are symbolic placeholders (not official logos); see [credits](../ICON-CREDITS.md). Original composite sources remain in the repository.","","| Row | Left group | Right group |","| --- | --- | --- |"]
    for row in rows:
        cols=[]
        for group in row["groups"]:
            cols.append(", ".join(f"[{i['label']}]({i['file']})"+(" (symbolic)" if i["symbolic"] else "") for i in group))
        index.append(f"| {row['row']} | {cols[0]} | {cols[1]} |")
    files["INDEX.md"]=("\n".join(index)+"\n").encode()
    return files,rows

def markup(rows):
    # GitHub's markup sanitizer does not reliably preserve custom flex/grid CSS.
    # Native inline images plus breakable inter-group spacing preserve the
    # original desktop grouping without a table's borders or horizontal overflow.
    out=[START]
    def images(group):
        return " ".join(f'<img src="./assets/profile/tech-icons/{i["file"]}" width="43" height="43" alt="{html.escape(i["label"],quote=True)}" title="{html.escape(i["label"],quote=True)}">' for i in group)
    for row in rows:
        left,right=row["groups"]
        gap=right[0]["source_x"]-(left[-1]["source_x"]+43)
        # A normal space after each NBSP is an intentional wrapping opportunity.
        # Approximate the source placement at GitHub's default 16px text size.
        if not 5 < gap < 400:
            raise ValueError("Unexpected inter-group gap")
        spacing="&nbsp; " * max(1,round(gap/9))
        out.append('<p align="center">')
        out.append(images(left)+" "+spacing+images(right))
        out.append("</p>")
    out.append(END)
    return "\n".join(out)


def intended_readme(text,rows):
    expected=markup(rows)
    if text.count(START)==text.count(END)==1:
        start=text.index(START);end=text.index(END)+len(END)
        if end<=start:
            raise ValueError("Malformed icon markers")
        return text[:start]+expected+text[end:]
    if START in text or END in text:
        raise ValueError("Malformed icon markers")
    start=text.index("<h2>Tech Stack</h2>")+len("<h2>Tech Stack</h2>")
    end=text.index("<h2>GitHub Analytics",start)
    old=text[start:end]
    if len(re.findall(r'assets/profile/tech-rows/row-0[1-8]\.svg',old))!=8:
        raise ValueError("Unknown legacy icon section")
    return text[:start]+"\n"+expected+"\n"+text[end:]

def run(write=False):
    files,rows=build()
    assert_local_path(DEST)
    assert_local_path(README)
    for name in files:
        assert_local_path(DEST/name)
    target=intended_readme(README.read_text(encoding="utf-8"),rows)
    if DEST.exists() and set(p.name for p in DEST.iterdir())-set(files):
        raise ValueError("Unexpected files in icon directory; no automatic deletions")
    if write:
        DEST.mkdir(parents=True,exist_ok=True)
        for name,data in files.items():
            (DEST/name).write_bytes(data)
        README.write_text(target,encoding="utf-8",newline="\n")
    else:
        if not DEST.is_dir() or set(p.name for p in DEST.iterdir())!=set(files):
            raise ValueError("Incomplete icon directory")
        for name,data in files.items():
            # Git may translate line endings for textual files in Windows checkouts.
            if (DEST/name).read_bytes().replace(b"\r\n",b"\n")!=data:
                raise ValueError(f"Icon content mismatch: {name}")
        if README.read_text(encoding="utf-8")!=target:
            raise ValueError("README icon section differs from generated markup")
    return len(files)-2

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true",help="Explicitly regenerate reviewed icon assets and README section")
    args=parser.parse_args()
    print(f"Verified {run(args.write)} individual icons across 8 rows.")
