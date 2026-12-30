"""Render a local editable scientific slide losslessly. Requires LibreOffice and PyMuPDF."""
import argparse, shutil, subprocess, tempfile
from pathlib import Path
import fitz

def render(pptx, output, width_mm, *, fonts=None, allow_deck=False):
    import os
    cmd = shutil.which("soffice") or shutil.which("libreoffice")
    if not cmd:
        raise RuntimeError("Install LibreOffice or export the actual PowerPoint to PDF with lossless images.")
    if not (0 < width_mm < 2000):
        raise ValueError("Expected a positive publication width in mm.")
    if output.suffix.lower() != '.pdf' or pptx.suffix.lower() != '.pptx':
        raise ValueError("Supply a PowerPoint source and a PDF destination.")
    env = os.environ.copy()
    if fonts:
        env.update(FONTCONFIG_PATH=str(fonts.resolve().parent), FONTCONFIG_FILE=str(fonts.resolve()))
    with tempfile.TemporaryDirectory(prefix='figure-export-') as d:
        tmp = Path(d)
        spec = 'pdf:impress_pdf_Export:{"UseLosslessCompression":{"type":"boolean","value":"true"},"ReduceImageResolution":{"type":"boolean","value":"false"},"UseTaggedPDF":{"type":"boolean","value":"false"}}'
        subprocess.run([cmd, '-env:UserInstallation=' + (tmp/'profile').as_uri(), '--headless',
                        '--convert-to',spec, '--outdir',str(tmp), str(pptx.resolve())],
                       env=env, check=True, timeout=120, capture_output=True)
        with fitz.open(tmp/(pptx.stem+'.pdf')) as src, fitz.open() as dest:
            if not len(src) or (not allow_deck and len(src)!=1):
                raise ValueError('Supply one figure per PowerPoint file.')
            w = width_mm * 72 / 25.4
            for n,slide in enumerate(src):
                p=dest.new_page(width=w,height=w*slide.rect.height/slide.rect.width)
                p.show_pdf_page(p.rect,src,n)
            output.parent.mkdir(parents=True,exist_ok=True)
            dest.save(output, garbage=4, deflate=True, no_new_id=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pptx',type=Path)
    ap.add_argument('output',type=Path)
    ap.add_argument('--width-mm',type=float,required=True)
    ap.add_argument('--fontconfig',type=Path)
    opts=ap.parse_args()
    render(opts.pptx, opts.output, opts.width_mm, fonts=opts.fontconfig)
