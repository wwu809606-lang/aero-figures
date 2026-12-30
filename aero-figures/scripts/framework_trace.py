"""Make diagnostic views of an authored native proof, without touching its sources."""
from pathlib import Path
import argparse
import fitz


def trace(pdfs,output,*,require_difference=False):
    """Compare silhouettes at equal physical width. Use only our native proofs."""
    output=Path(output)
    if output.exists():raise FileExistsError(output)
    if not 1<=len(pdfs)<=2:raise ValueError('Supply one proof or a pair')
    width=605 if len(pdfs)==2 else 835
    gap=22
    with fitz.open() as dest:
        heights=[]
        for source in pdfs:
            with fitz.open(source) as test:
                r=test[0].rect
                heights.append(r.height*width/r.width)
        canvas=fitz.IRect(0,0,width*len(pdfs)+gap*(len(pdfs)-1),int(max(heights)+.9999999))
        pixels=fitz.Pixmap(fitz.csRGB,canvas,0)
        pixels.clear_with(255)
        for i,source in enumerate(pdfs):
            with fitz.open(source) as doc:
                if len(doc)!=1:raise ValueError('Use a single native study per file')
                page=doc[0]
                original=len(page.get_image_info())
                page.add_redact_annot(page.rect,fill=False,cross_out=False)
                page.apply_redactions(images=0,graphics=0,text=0)
                page=doc.reload_page(page)
                if page.get_text().strip() or len(page.get_image_info())!=original:
                    raise ValueError('Cannot isolate the native geometry on this proof')
                height=page.rect.height*width/page.rect.width
                x=i*(width+gap)
                # Render both pages at the same local origin. Only then offset the proof.
                target=dest.new_page(width=width,height=height)
                target.show_pdf_page(fitz.Rect(0,0,width,height),doc,0)
                tile=target.get_pixmap()
                tile.set_origin(x,0)
                pixels.copy(tile,tile.irect)
        if require_difference and len(pdfs)==2:
            rows=pixels.samples_mv
            stride=pixels.stride
            start=(width+gap)*pixels.n
            end=width*pixels.n
            if all(rows[i:i+end]==rows[i+start:i+start+end]
                   for i in range(0,pixels.height*stride,stride)):
                raise ValueError('The two studies have identical visible structure at print width')
        with output.open('xb') as f:f.write(pixels.tobytes('png'))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('pdfs',type=Path,nargs='+')
    a=parser.parse_args()
    trace(a.pdfs,a.output)
