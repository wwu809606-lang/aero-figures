# Starting points

Use the scripts directory of the skill on PYTHONPATH while developing. Copy the helper into the final source package. Replace the inputs with actual arrays and labels. In the first function, x and the two ordinates must have the same units across runs. 

```python
import numpy as np
from aero_style import setup, canvas, panel, export, NAVY, RUST, GRAY

def traces(x, u, v, labels, output):
    setup()
    f = canvas(89, 62)
    a = panel(f, 16, 13, 69, 44)
    for y, name, colour, ls in zip((u,v), labels[2:], (NAVY,RUST), ('-','--')):
        assert len(y) == len(x) and np.isfinite(y).all()
        a.plot(x, y, color=colour, ls=ls, label=name)
    a.set(xlabel=labels[0], ylabel=labels[1])
    a.spines[['right','top']].set_visible(False)
    a.legend(loc='best')
    export(f, output)

```

Check for occluded lines and legend collisions at final size. Include units and the interpretation of each style. This starting point is for traces only. Design diagrams from their scientific operations as described in mechanisms.md.
