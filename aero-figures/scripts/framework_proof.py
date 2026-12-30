"""Render a pair of studies or one editable framework and its reading proofs.

Use a new destination per iteration. Inputs are authored JSON and source images.
This does not run project code or assert scientific or reader approval.
"""
import argparse
import hashlib
import json
import tempfile
from pathlib import Path

import fitz
from framework_draft import build, write
from framework_options import compare
from framework_regions import stage, snapshot
from framework_trace import trace


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def produce(spec, destination, fonts=None):
    src = Path(spec).resolve(strict=True)
    dest = Path(destination).absolute()
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(dest)
    raw = src.read_bytes()
    data = json.loads(raw)
    pair = "options" in data
    if pair == ("scene" in data) or (pair and len(data["options"]) != 2):
        raise ValueError("Supply two options or one scene")
    for field in (["mechanism"] if pair else ["mechanism", "choice"]):
        if not isinstance(data.get(field), str) or not data[field].strip():
            raise ValueError("Explain " + field + " in the figure notes")
    paths = {k:(src.parent / v).resolve(strict=True) for k,v in data.get("assets",{}).items()}
    hashes = {k:digest(p) for k,p in paths.items()}
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as folder:
        work = Path(folder).resolve()
        regions = data.get("regions", {})
        existing = paths.keys() & regions.keys()
        if regions and not existing:
            paths.update(stage(work/"regions", paths, regions))
        elif existing != regions.keys():
            raise ValueError("Region assets must all be registered or all be generated here")
        data["assets"] = {k:str(p) for k,p in paths.items()}
        config = work/"input.json"
        write(config, data)
        output = work/"render"
        if pair:
            evidence = {}
            for key,board in zip(("left","right"),data["options"]):
                inputs = work/key
                inputs.mkdir()
                _,evidence[key] = snapshot(data,work,inputs,board)
            compare(config,output,fontconfig=fonts)
            write(output/"source-records.json",evidence)
            flags = json.loads((output/"comparison.json").read_text())
        else:
            build(config,output,fontconfig=fonts)
            pdf = output/"publication.pdf"
            with fitz.open(pdf) as doc:
                doc[0].get_pixmap(matrix=fitz.Matrix(2.5,2.5)).save(output/"page.png")
            trace([pdf],output/"structure.png")
            flags = json.loads((output/"placement.json").read_text())["inspect"]
        if raw != src.read_bytes() or any(digest(paths[k])!=value for k,value in hashes.items()):
            raise ValueError("Inputs changed during rendering")
        report = dict(mode="studies" if pair else "figure", spec_sha256=digest(src),
                      assets=hashes, files={str(p.relative_to(output)):digest(p)
                      for p in sorted(output.rglob("*")) if p.is_file()})
        write(output/"render.json",report)
        if dest.exists() or dest.is_symlink():
            raise FileExistsError(dest)
        output.rename(dest)
    return dict(mode=report["mode"], inspect=flags, proof=str(dest))


def verify(spec, dest):
    src = Path(spec).resolve(strict=True)
    root = Path(dest).resolve(strict=True)
    record = json.loads((root/"render.json").read_text())
    if digest(src)!=record["spec_sha256"]:
        raise ValueError("Changed specification")
    data = json.loads(src.read_bytes())
    if {k:digest(src.parent/v) for k,v in data.get("assets",{}).items()}!=record["assets"]:
        raise ValueError("Changed asset")
    expected = ({"left.png","right.png","structure.png","comparison.json","source-records.json"}
                if "options" in data else
                {"publication.pdf","editable.pptx","structure.png","page.png","placement.json",
                 "source-records.json","receipt.json","editability.json"})
    if not expected.issubset(record["files"]):
        raise ValueError("Incomplete render manifest")
    for f in record["files"]:
        p = (root/f).resolve(strict=True)
        if root not in p.parents or digest(p)!=record["files"][f]:
            raise ValueError("Changed proof file " + f)
    return dict(mode=record["mode"], matching_files=len(record["files"]),
                manifest_sha256=digest(root/"render.json"))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("spec",type=Path)
    p.add_argument("dest",type=Path)
    p.add_argument("--fontconfig",type=Path)
    p.add_argument("--verify",action="store_true")
    args=p.parse_args()
    result=verify(args.spec,args.dest) if args.verify else produce(args.spec,args.dest,args.fontconfig)
    print(json.dumps(result,ensure_ascii=False))
