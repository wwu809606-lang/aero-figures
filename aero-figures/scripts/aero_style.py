"""Small, optional Matplotlib helpers. All dimensions refer to the placed figure."""
import os, warnings
from pathlib import Path
import matplotlib as mpl
from matplotlib import font_manager as fm
from matplotlib.ft2font import FT2Font
from matplotlib.colors import LinearSegmentedColormap

INK='#000000'
NAVY='#113B79'
RUST='#A32319'
TEAL='#005B56'
GRAY='#1A1A1A'
LIGHT='#242424'
MM=1/25.4
VIOLET='#632276'
OCHRE='#813B00'
# Adapted for white paper, independent of physical field scales.
PAIRS={
    'primary':(NAVY,RUST),
    'secondary':(TEAL,VIOLET),
    'experiment':(INK,OCHRE),
    'statistics':('#005288','#991339'),
    'control':('#113B79','#A32319'),
}
def series_colours(n,role='primary'):
    """Assign once per comparison. Keep identities fixed in every linked view."""
    if type(n) is not int or n<1:raise ValueError('Expected a positive series count')
    if role not in PAIRS:raise ValueError('Unknown comparison role: '+str(role))
    if n==1:return (INK,)
    colours=tuple(dict.fromkeys((*PAIRS[role],TEAL,VIOLET,OCHRE,NAVY,RUST)))
    if n>min(len(colours),5):
        raise ValueError('Use a split view, a calibrated scale or an explicit reviewed palette for more series')
    return colours[:n]

def setup():
    """Resolve installed fonts, reject substitutions, and preserve real text."""
    roots=[Path('/System/Library/Fonts/Supplemental'),Path.home()/'.local/share/fonts',Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts']
    if os.getenv('TNR_DIR'): roots.insert(0,Path(os.environ['TNR_DIR']))
    for root in roots:
        if root.is_dir():
            for f in root.rglob('*.ttf'):
                if f.name.lower().startswith(('times','tnr')) or str(root)==os.getenv('TNR_DIR'):
                    fm.fontManager.addfont(f)
    family='Times New Roman'
    files=[]
    for style,weight,label in [('normal','normal','Regular'),('italic','normal','Italic'),('normal','bold','Bold'),('italic','bold','Bold Italic')]:
        path=fm.findfont(fm.FontProperties(family=family,style=style,weight=weight),fallback_to_default=False)
        f=FT2Font(path)
        if f.family_name!=family or f.style_name.lower()!=label.lower():
            raise RuntimeError(f'Need genuine {family} {label}, resolved {path}. Set TNR_DIR.')
        files.append(path)
    warnings.filterwarnings('error',message=r'Glyph .*missing from font.*')
    mpl.rcParams.update({'font.family':[family],'font.serif':[family],'font.size':9,
        'axes.labelsize':10.5,'axes.titlesize':10,'xtick.labelsize':8,'ytick.labelsize':8,
        'legend.fontsize':8,'axes.linewidth':.65,'lines.linewidth':1.15,
        'lines.color':INK,'axes.titlecolor':INK,'legend.labelcolor':INK,
        'axes.edgecolor':INK,'text.color':INK,'xtick.color':INK,'ytick.color':INK,
        'axes.labelcolor':INK,'figure.facecolor':'white','axes.facecolor':'white',
        'xtick.direction':'in','ytick.direction':'in','xtick.major.size':3,'ytick.major.size':3,
        'xtick.major.width':.6,'ytick.major.width':.6,'legend.frameon':False,
        'pdf.fonttype':42,'pdf.use14corefonts':False,'pdf.compression':6,
        'text.usetex':False,'mathtext.fontset':'custom','mathtext.fallback':None,
        'mathtext.rm':family,'mathtext.it':family+':italic','mathtext.bf':family+':bold',
        'mathtext.sf':family,'mathtext.tt':family,'mathtext.cal':family,
        'mathtext.bfit':family+':bold:italic','savefig.bbox':None,'image.composite_image':False,
        'path.simplify':False, 'axes.prop_cycle':mpl.cycler(color=[INK,NAVY,RUST,TEAL,VIOLET,OCHRE])})
    return files

def canvas(width_mm,height_mm):
    from matplotlib import pyplot as plt
    return plt.figure(figsize=(width_mm*MM,height_mm*MM),layout='none')
def panel(fig,x,y,w,h):
    """Place axes in mm from the bottom left."""
    W,H=fig.get_size_inches()/MM
    return fig.add_axes([x/W,y/H,w/W,h/H])
def export(fig,path):
    """Write deterministic PDF. Run audit_pdf.py and inspect the result separately."""
    from matplotlib.text import Text
    if Path(path).suffix.lower()!='.pdf': raise ValueError('Use a PDF master.')
    fig.canvas.draw()
    for item in fig.findobj():
        if hasattr(item,'get_rasterized') and item.get_rasterized():
            raise ValueError('Rasterized artist: '+str(item))
        if isinstance(item,Text) and item.get_visible() and item.get_text().strip():
            if FT2Font(fm.findfont(item.get_fontproperties(),fallback_to_default=False)).family_name!='Times New Roman':
                raise ValueError('Non-Times text: '+item.get_text())
    fig.savefig(path,format='pdf',metadata={'CreationDate':None,'ModDate':None})
