mechanism="In the dense ConvLEM, the upper forecast state produces a full velocity grid and supplies the next forecast step. Only a completed block of predicted grids becomes history for the next validation call."
choice="""How can the wavefield advance while the model returns a velocity grid at every step? Removing the inner branch would leave the next first-layer input unspecified. Removing the outer reuse would leave the next call without its history. Neither observation implies an accuracy difference.
The grey expansion shows one 30-to-30 call. Every call uses the same architecture. K1:179–214 uses six such calls and a seventh returning just 15. The whole previous block replaces the history, with no observed future frames or recurrent state carried across calls. The 195 predicted frames are concatenated before scoring. Training uses one 30-frame target, Huber and Adam (K1:122–125,155–166).
The three fields show the physical quantity at the two ends. Their leaders are correspondences of kind only. C(a) provides neither a model identifier nor a mapping of times to model steps. Earlier and later ground truth show the lower wavefront spreading and curving right. Its persistence is harder to trace in the third column. At 30.45 s the aligned prediction illustrates what a forecast represents. No assumption about component, run identity, input times, performance or sampling interval. The times are the original column labels. Spatial ticks are registered to C(a). The bar-only crop within the selected key replaces the tiny original type with editable tick labels. It retains the original signed colour scale.
AEConvLEM_dense is the default path in K1:25–36,75–86,101–116. K8:9–11,30–47 slices the input. The three-channel input crop is 344 by 224, sampled every other frame. K6:5–9,27–34 gives three stride-two convolutions with 36, 72 and 144 channels. The 43 by 28 memory maps have 144 channels per state. K3:8–71 and K5:44–83 implement two stacked layers per phase. The small loops represent recurrence of each pair. Each step uses input and previous y and z to gate an update of z, then uses updated z in the gates and candidate for y, retaining part of each prior state. Each current lower y feeds its upper cell. Copy the two final pairs to corresponding forecast layers once per call. A random tensor starts the first forecast step. Each further step takes upper y directly. Plain LEM adds a re-encoded prediction, absent here (K2:45–57). K6:63–67,96–102 and K3:8–54 decode by transposed convolution, PixelShuffle(4) and 3 by 3 projection to three channels. The grey mosaic symbolizes the random tensor. Its pattern is schematic. The stacks represent fields or feature maps, not numerical activations or literal channel counts unless specified."""
regions={
"EARLY":["C",[55,49,160,208],"C(a) ground truth column 1, 21.75 s. Complete wavefield. Shared X down and Y across in km."],
"LATE":["C",[161,49,266,208],"C(a) ground truth column 2, 30.45 s. Same axes and signed velocity key."],
"PRED":["C",[161,211,266,370],"C(a) prediction column 2, 30.45 s. Same axes, signed velocity key and time as LATE. Architecture unknown."],
"KEY":["C",[52,382,266,395],"C(a) shared diverging key for the snapshots. Signed velocity in m/s, ticks at minus 0.28, zero and plus 0.28." ]}
b=[]
def box(x,y,w,h,f="none",c="#52636B",t=1.3):
    b.append(["box",x,y,w,h,f,c,t])
def tx(x,y,w,t,s=19,bold=False,a="center"):
    b.append(["label",x,y,w,t,s,a,bold])
def line(x,y,u,v,c="black",w=1.9):
    b.append(["line",x,y,u,v,c,w])
def wire(*p):
    for i in range(len(p)-2):
        line(p[i][0],p[i][1],p[i+1][0],p[i+1][1])
    b.append(["arrow",p[-2][0],p[-2][1],p[-1][0],p[-1][1]])
def dot(x,y,r=3.4):
    b.append(["oval",x,y,r,r,"black","none",0])
def im(k,x,y,w,h):
    b.append(["image",k,x,y,w,h])
blue="#2D5778"
sky="#CCDDEB"
green="#116957"
mint="#C4E7DC"
amber="#923F0B"
sand="#F8C483"
slate="#536672"
mid="#8998A0"
pale="#F1F4F5"
def grid(x,y,w,h,n,m,c,f,t=1.3):
    box(x,y,w,h,f,c,t)
    for i in range(1,n):
        line(x+w*i/n,y,x+w*i/n,y+h,c,0.7)
    for j in range(1,m):
        line(x,y+h*j/m,x+w,y+h*j/m,c,0.7)
def stack(x,y,w,n,d,c,f,nx=4,ny=6):
    h=w*43/28
    for i in range(n-1,0,-1):
        box(x+d*i,y-d*i,w,h,f,c,1.45)
    grid(x,y,w,h,nx,ny,c,f,1.6)

box(12,12,976,644)
def field(x,k,role,t):
    tx(x-4,17,136,role,20,True)
    if k=="EARLY":
        tx(x-4,40,136,t,18)
    im(k,x,88,128,128*159/105)
    for v in (20,40,60):
        a=x+(v*1.535+1)*128/105
        line(a,84,a,88,slate,1.2)
        tx(a-14,61,28,str(v),16)
field(54,"EARLY","Reference","21.75 s")
field(703,"LATE","Reference","30.45 s")
field(844,"PRED","Prediction","30.45 s")
tx(793,40,89,"30.45 s",18)
line(704,50,790,50,mid,1.15)
line(885,50,971,50,mid,1.15)
for v in (20,60,100):
    a=88+v*1.51*128/105
    tx(15,a-11,31,str(v),16,False,"right")
    line(48,a,54,a,slate,1.2)
tx(201,19,234,"Ground velocity (m/s)",21,True)
im("KEY",453,24,215,13.1)
for x,t in ((464,"−0.28"),(560,"0"),(657,"0.28")):
    tx(x-26,39,52,t,17)
tx(207,46,223,"Y across, X down (km)",17)
tx(192,75,502,"Illustrative fields (model and step duration unknown)",17)
box(202,111,481,142)
tx(219,117,447,"Validation",21,True)

def block(x,y,w,num,hist):
    c,f=(blue,sky) if hist else (green,mint)
    for k in (4,2,0):
        box(x+k,y-k,w,30,f,c,1.25)
    tx(x-3,y+2,w+6,str(num),20,True)
for i in range(8):
    x=215+i*60
    block(x,179,36 if i<7 else 32,30 if i<7 else 15,i==0)
    if i<7:
        wire((x+41,193),(x+59,193))
tx(203,146,65,"History",17)
tx(329,146,290,"195 predicted frames",18)
line(278,157,383,157,green,1.3)
line(564,157,670,157,green,1.3)
tx(208,219,467,"Reuse each 30-frame forecast as history",19)
for x in (215,315):
    line(x,255,x,264,slate,1.6)
line(215,264,315,264,slate,1.6)
line(215,264,177,307,mid,1.35)
line(315,264,831,307,mid,1.35)
line(12,307,988,307,slate,1.4)

tx(157,316,208,"Encode history",21,True)
tx(371,316,258,"AEConvLEM_dense",22,True)
tx(608,316,277,"Predict frame by frame",21,True)
def state(x,y,t,c,f):
    for d in (6,3,0):
        box(x+d,y-d,40,56,f,c,1.4)
    tx(x+7,y+10,15,t[0],24,True)
    tx(x+22,y+23,11,t[1],16,True)
def cell(x,y,layer,enc):
    c,f=(blue,sky) if enc else (green,mint)
    box(x,y,138,81,"white",c,1.6)
    state(x+10,y+15,"z"+str(layer),c,f)
    q,r=(amber,sand) if layer==2 and not enc else (c,f)
    state(x+81,y+15,"y"+str(layer),q,r)
    wire((x+58,y+41),(x+79,y+41))
    wire((x+86,y),(x+86,y-18),(x+25,y-18),(x+25,y-1))
for x,e in ((288,True),(574,False)):
    cell(x,384,2,e)
    cell(x,523,1,e)
    wire((x+108,522),(x+108,466))
for y,layer in ((425,2),(564,1)):
    tx(434,y-31,132,"Layer "+str(layer),19,True)
    wire((428,y),(572,y))
    
tx(430,462,140,"Copy final\nstates",19)
line(118,282,118,358,mid,1.3)
line(908,282,908,358,mid,1.3)
stack(76,374,68,3,8,blue,sky)
stack(185,408,34,4,5,blue,sky)
stack(190,505,17,5,4,blue,sky,2,3)
stack(245,557,9,6,3,blue,sky,1,1)
wire((162,425),(183,425))
wire((207,462),(207,487))
wire((199,533),(199,564),(243,564))
wire((270,564),(287,564))
tx(27,492,155,"344 × 224 × 3",19)
tx(30,579,231,"Stride-2 convolutions",19)
tx(280,617,440,"Each gated state    43 × 28 × 144",19)
wire((714,425),(788,425))
dot(752,425)
stack(790,416,17,5,4,green,mint,2,3)
stack(866,374,68,3,8,green,mint)
wire((825,425),(864,425))
tx(740,378,55,"×2",19)
tx(821,378,42,"×4",19)
tx(833,491,143,"344 × 224 × 3",19)
wire((752,425),(752,505))
state(732,513,"y2",amber,sand)
wire((731,542),(714,542))
tx(794,525,178,"Later steps",20,True,"left")
tx(794,549,177,"Previous state",18,False,"left")
for d in (6,3,0):
    box(732+d,585-d,40,54,"white",slate,1.3)
for i in range(6):
    for j in range(8):
        f=["#C5CED3","#687B85","#DBE1E4","#FCFDFE","#96A2AB"][int((math.sin((i+3)*27.8+(j+8)*5.33)*3123)%5)]
        box(734+6*i,588+6*j,6,6,f,"none",0)
wire((731,590),(714,590))
tx(794,583,174,"First step",20,True,"left")
tx(794,607,177,"Random input",18,False,"left")
scene=["board",668,b]
