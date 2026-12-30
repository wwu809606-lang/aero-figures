"""Compare the positions of visible local labels in their scientific reading order."""
import argparse
from pathlib import Path
import fitz

def check(page,labels,direction="right",crop=None):
    axis={"right":0,"down":1}[direction]
    if len(labels)<2:
        raise ValueError("Supply at least two ordered labels")
    region=page.rect
    if crop:
        x,y,u,v=crop
        if not (0<=x<u<=1 and 0<=y<v<=1):
            raise ValueError("Use a fractional view crop")
        region=fitz.Rect(x*region.width,y*region.height,u*region.width,v*region.height)
    positions=[]
    for label in labels:
        hits=page.search_for(label,clip=region)
        if len(hits)!=1:
            raise ValueError(f"{len(hits)} matches for {label!r}. Use a unique single-line phrase or specify --crop.")
        box=hits[0]
        positions.append((box[axis]+box[axis+2])/2)
    for i in range(1,len(labels)):
        if positions[i] <= positions[i-1]:
            raise ValueError(f"Inspect local order: {labels[i-1]} to {labels[i]} does not read {direction}")
    return [round(p*25.4/72,2) for p in positions]

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf',type=Path)
    parser.add_argument('labels',nargs='+')
    parser.add_argument('--direction',choices=['right','down'],default='right')
    parser.add_argument('--crop',nargs=4,type=float)
    args=parser.parse_args()
    try:
        with fitz.open(args.pdf) as doc:
            print('Label centres (mm):',check(doc[0],args.labels,args.direction,args.crop))
    except (ValueError,IndexError,OSError) as exc:
        parser.error(str(exc))
