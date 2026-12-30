mechanism = "Learned slopes change the Navier–Stokes rate, then a history-dependent adjustment moves the tip of the velocity increment before the next step."
regions={
"EARLY":["J",[250,117,464,331],"Double shear layer, column 2 row 1, t = 0. Complete field with both bands. Key SIGNED."],
"LATE":["J",[250,370,464,584],"Double shear layer, column 2 row 2, t = 4. Same domain, reference view over a longer interval. Key SIGNED."],
"SIGNED":["J",[269,853,445,870],"Column 2 signed scale from J including the terminal points. Labels and centre reset in type."]}
g=[]
def txt(x,y,w,t,s=19,b=False,a="center"):
    g.append(["label",x,y,w,t,s,a,b])
def box(x,y,w,h,c="none",edge="#384F5A",lw=1.35):
    g.append(["box",x,y,w,h,c,edge,lw])
def line(x,y,u,v,c="#344A54",w=1.5):
    g.append(["line",x,y,u,v,c,w])
def arrow(x,y,u,v):
    g.append(["arrow",x,y,u,v])
def mark(x,y,r=4,c="#192F3B",fill="white",w=1.6):
    g.append(["oval",x,y,r,r,fill,c,w])
def field(n,x,y,a,h):
    g.append(["image",n,x,y,a,h])
def poly(points,fill,stroke="none",w=0):
    d="M %s %s"%points[0]
    for p in points[1:]:
        d+=" L %s %s"%p
    g.append(["path",fill,stroke,w,d+" Z"])
def vec(x,y,u,v,c,w=3,h=10):
    l=((u-x)**2+(v-y)**2)**0.5
    dx,dy=h*(u-x)/l,h*(v-y)/l
    line(x,y,u-.72*dx,v-.72*dy,c,w)
    poly([(u,v),(u-dx+.4*dy,v-dy-.4*dx),(u-dx-.4*dy,v-dy+.4*dx)],c)
ink="#152E3C"
blue="#125C8C"
muted="#92A7B0"
warm="#AC4B24"
learn="#007567"
tint="#DDF1EB"
# A short interval in a sequence. Registration stops outside the images.
for y in (159,643):
    line(238,y,273,y,muted,1.5)
for y1,y2 in ((159,307),(307,495),(495,643)):
    m=(y1+y2)/2
    if y2-y1<160:
        arrow(273,y1+8,273,m-22)
        for i in (-1,0,1):
            mark(273,m+i*10,1.5,ink,ink,1)
        arrow(273,m+22,273,y2-9)
    else:
        arrow(273,y1+9,273,y2-10)
for y,t in ((307,16),(495,790)):
    line(273,y,328,t,muted,1.45)
for y,c in ((159,ink),(307,blue),(495,learn),(643,ink)):
    mark(273,y,6,c,c)
field("EARLY",14,47,224,224)
field("LATE",14,531,224,224)
txt(10,12,232,"Reference   t = 0",22)
txt(10,762,232,"Reference   t = 4",22)
txt(14,296,224,"Double shear layer",22,True)
txt(9,336,234,"Vorticity (assumed)",19)
field("SIGNED",38,371,176,17)
for x,t in ((39,"−6.5"),(126,"0"),(213,"+6.5")):
    txt(x-26,391,52,t,19)
txt(9,455,234,"Repeated steps",21,True)
txt(235,291,30,"u",23,True)
txt(231,479,33,"u′",23,True)
txt(277,388,41,"Δt",21)
# The sampled row, projection and slopes share the same three numbers.
box(328,16,656,222)
txt(336,28,162,"Velocity u",22,True)
txt(496,28,219,"Spatial slopes",21)
txt(727,28,248,"Learned slope D",22,True)
box(345,62,153,133,"none",muted,1.15)
box(346,107,151,41,"#EFF4F6","none",0)
for i in range(3):
    line(357+i*47,65,357+i*47,191,muted,1)
    line(347,85+i*44,495,85+i*44,muted,1)
for j in range(3):
    for i in range(3):
        x=357+47*i
        y=85+44*j
        p=[[28,21,15],[7,14,42],[31,28,17]][j][i]
        z=[[-12,-11,-16],[-17,-18,-14],[9,12,5]][j][i]
        if j==1:
            line(x,y,x+p,y,warm,4.2)
            line(x+p,y,x+p,y+z,muted,1.15)
        vec(x,y,x+p,y+z,blue,3.5 if i==1 and j==1 else 2.4,8)
        if i==1 and j==1:
            mark(x,y,4,blue,blue,1)
        else:
            mark(x,y,2,ink,ink,1)
line(345,216,368,216,warm,4)
txt(375,203,126,"x component",18,False,"left")
line(498,107,521,65,muted,1.2)
line(498,148,521,191,muted,1.2)
line(521,191,686,191,muted,1.2)
line(521,65,521,191,muted,1.2)
for x,y in ((532,170),(604,149),(676,65)):
    line(x,y,x,191,muted,1.3)
line(532,170,604,149,muted,2)
line(604,149,676,65,warm,3.5)
line(532,170,676,65,blue,3.5)
for x,y in ((532,170),(604,149),(676,65)):
    mark(x,y,4.8)
txt(521,70,117,"Centered H",19)
line(573,99,585,131,blue,1.4)
txt(560,202,130,"Forward F",19)
line(634,199,644,102,warm,1.4)
txt(681,67,126,"CNN + grid\nattention",18)
arrow(692,129,803,129)
x,y,u=784,195,897
f,h,d,lo=(y-(u-x)*v/72 for v in (84,52.5,36.75,21))
poly([(x,y),(u,f),(u,lo)],tint)
for v,c,t,w in ((f,warm,"F",2.2),(h,blue,"H",2.7),(d,learn,"D",4.5),(lo,muted,"2H − F",1.7)):
    line(x,y,u,v,c,w)
    txt(907,v-12,73,t,19,t=="D","left")
mark(u,d,4.5,learn,learn)
mark(x,y,4.2)
txt(722,202,253,"Limits omit ε",18)
arrow(842,238,842,264)
# Fixed law. Pressure gradient stays numerical.
box(328,264,656,85,"#F1F5F6")
txt(340,273,261,"Navier–Stokes rate",22,True)
txt(606,274,362,"D for velocity, H for pressure",19)
def nabla(x):
    poly([(x,316),(x+15,316),(x+7.5,331)],"none",ink,1.75)
txt(432,307,119,"R = −(u ·",23,False,"right")
nabla(555)
txt(573,307,48,")u −",23,False,"left")
nabla(621)
txt(640,307,41,"p +",23,False,"left")
nabla(683)
txt(700,301,14,"2",16)
txt(712,307,64,"u / Re",23,False,"right")
txt(777,318,16,"λ",16,False,"left")
txt(795,307,54,"+ f",23,False,"left")
# R goes both to the learned branch and to the signed residual.
arrow(607,349,607,397)
arrow(903,349,903,395)
box(328,378,656,196)
txt(337,388,183,"Past velocity",20,True)
for i in range(3):
    x=343+10*i
    y=429+9*i
    if i<2:
        line(x,y,x+74,y,blue,1.25)
        line(x+74,y,x+74,y+9,blue,1.25)
        line(x,y,x,y+64,blue,1.25)
        line(x,y+64,x+10,y+64,blue,1.25)
        for j in range(3):
            line(x+5,y+14+17*j,x+10,y+13+18*j,blue,2)
    else:
        box(x,y,74,64,"none",blue,1.2)
        for j in range(3):
            vec(x+9,y+14+j*17,x+45+j*7,y+7+21*j,blue,2.3,8)
txt(437,432,111,"ConvLSTM",19)
arrow(446,478,537,478)
txt(518,399,177,"CNN on R",21,True)
arrow(607,432,607,455)
txt(541,464,132,"Attention",21,True)
arrow(607,513,607,494)
txt(507,514,194,"Δt, parameters",19)
txt(654,431,116,"Learned q",20,True)
arrow(671,478,754,478)
for x in (774,903):
    mark(x,478,19,ink,"white",1.8)
line(765,469,783,487,ink,2.6)
line(783,469,765,487,ink,2.6)
line(892,478,914,478,ink,2.6)
line(903,467,903,489,ink,2.6)
arrow(794,478,883,478)
txt(816,432,46,"δ",22,True)
txt(862,397,82,"R",22,True)
arrow(903,428,903,458)
arrow(774,513,774,498)
txt(703,514,145,"sign(R − r)",20)
txt(905,514,63,"R*",22,True)
txt(610,542,287,"r from history, then prior R*",19)

# Corrected velocity increment at the highlighted node.
box(328,602,656,188)
arrow(903,498,903,602)
txt(335,615,242,"Scaled step (sketch)",21,True)
txt(335,657,242,"u′ = u + Δt R*",24,True)
txt(335,709,242,"Return u′ and\ncurrent pressure p",20)
a,b,c,d=(606,758),(704,632),(895,632),(936,715)
vec(*a,*b,blue,4,14)
vec(*b,*c,muted,3,12)
vec(*c,*d,learn,3.7,14)
line(*b,*d,learn,4.4)
vec(*a,*d,ink,4,14)
mark(*d,4.3,learn,learn,1)
mark(*a,4,ink,ink)
txt(604,656,82,"u",23,True)
txt(726,604,103,"Δt R",20)
txt(913,633,62,"Δt δ",19)
txt(704,682,101,"Δt R*",20,True)
txt(775,741,96,"u′",23,True)

scene=["board",803,g]
choice="""How does learning change the velocity step as a double shear layer bends? A learned correction changes the slope of the flow, and a second correction moves the tip of the velocity increment. Remove these operations and the centered slope and raw equation rate drive the step. No change in performance follows from this argument.

J, column 2, rows 1 and 2 at t = 0 and t = 4, remains my independent choice. The roll-out rail separates an illustrative step from two views of the whole physical interval. Both sheets can be followed across the entire width, in both directions. The crop includes their original outlines and key. J does not name the variable or method. K(b) double shear layer supports interpreting the colors as vorticity and time as dimensionless, but uses a different scale. Reference means visual context, with no matched prediction, unique run or step count established.

K1:85–139 rescales velocity, grid, time and forcing. Use the constrained implementation, not a claimed run (K6:133–153). The single illustrative x row contains component lengths 7, 14 and 42. Its center velocity points 14 right and 18 up. The lower sketch enlarges that vector sevenfold. Blue and green dots on the selected interval correspond to the current and next velocity. The pale vector depicts the rate from the momentum law with the learned spatial derivatives already in place. The green edge adds the temporal correction and the diagonal gives the corrected increment. The black resultant is the next velocity. Slopes use three vertical units per horizontal component unit with equal spacing. At the middle point the centered and forward differences are proportional to 52.5 and 84 in this display. K2:133–166,182–202,243–251 uses both differences in a shared convolution branch with grid attention. D is shown proportional to 36.75 within the limits of 21 and 84, symmetric around 52.5. Here H and F are drawn at precisely the same slopes as the two secants. The exact adjustment about H is the product of a sigmoid offset from one half and 2(F − H) + 1e−7. The illustration drops this stabilizer. The operator applies to both components and both directions twice to form first and second derivatives. K1:24–45 and K4:208–212 use a numerical pressure gradient, supplied force f and Taylor Reynolds number. Pressure is supplied or found with a Poisson solver (K1:161–183).

K2:96–120 applies ConvLSTM and attentions with grids, history time intervals and parameters. K2:266–304 computes q from R with attention conditioned first on current Δt and parameters, then on this history. The learned q can have either sign. A component matching prior rate r gets zero correction. The vector sketch shows one legal displacement, not a universal direction. In K1:85–139,161–175 the first r is derived from the last history frame with zero forcing and nearby pressure. Continuous inference carries R* to the next r. The head adds the scaled increment (K2:310–311). Method restores the velocity and pressure scales. Current pressure is returned separately. K8:516–571 can refresh history from the dataset, insert the predicted frame for the next call and request filtering. Training in K6:361–372 uses independent calls with a next-frame loss. No result screenshot is asserted to be the training target or produced by the selected path."""

