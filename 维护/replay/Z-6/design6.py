mechanism="With the same initial history, successive draws start each forecast step from new spherical noise. The conditions and noise scale guide a shared learned denoiser. The solver uses its first estimate to construct an intermediate state, then mixes the second estimate with the original noisy state. A terminal step returns the first estimate. A forecast advances only its own history."
regions={
"ONE":["A",[122,146,208,232],"A.h GenCast sample 1, 700 hPa specific humidity at 15 days. Entire coastal and offshore scene inside panel borders."],
"TWO":["A",[214,146,300,232],"A.i GenCast sample 2, same date, lead, extent, variable and scale."],
"THREE":["A",[305,146,391,232],"A.j GenCast sample 3, same date, lead, extent, variable and scale."],
"KEY":["A",[117,254,581,263],"Original common specific humidity scale. Source ticks 182,248,314,380,446,512 px reconstructed separately." ]}
ink="#193848"
edge="#607987"
hair="#94ACB4"
teal="#086773"
warm="#AF471B"
sand="#FFEDCA"
pale="#F4F8F8"
def box(x,y,w,h,f="none",s=edge,t=1.25):return ["box",x,y,w,h,f,s,t]
def text(x,y,w,s,z=19,b=False,a="center"):return ["label",x,y,w,s,z,a,b]
def big(x,y,w,s,z=21):return text(x,y,w,s,z,True)
def line(x,y,u,v,c=ink,t=1.5):return ["line",x,y,u,v,c,t]
def arr(x,y,u,v):return ["arrow",x,y,u,v]
def dot(x,y,r,f=ink,s="none",t=1.25):return ["oval",x,y,r,r,f,s,t]
def img(n,x,y,w,h):return ["image",n,x,y,w,h]
def grp(x,y,c):return ["group",x,y,c]
def shape(p,f,s="none",t=1):return ["path",f,s,t,"M "+" L ".join(str(round(i,3))+" "+str(round(j,3)) for i,j in p)+" Z"]
def bend(*pt):
    return [line(*a,*b,"black",1.65) for a,b in zip(pt[:-2],pt[1:-1])]+[arr(*pt[-2],*pt[-1])]
def patch(cx,cy,w,h,mode,member=0):
    palette=["#FBF9EF","#EEE7C9","#DFDCB4","#C9D7B6","#A3CABA","#73B2AD","#409499","#197581","#09576B","#0B344E"]
    nx=24 if w>100 else 18
    ny=18 if w>100 else 11
    a=[]
    for i in range(nx):
        for j in range(ny):
            x=(i+.5)/nx
            y=(j+.5)/ny
            def band(b):
                u=x-.58
                v=.78*(y-.54)
                r=math.sqrt(u*u+v*v)
                q=math.atan2(v,u)
                z=.12+.61*math.exp(-4.2*r)+.53*math.cos(16*r-2*q+b)*math.exp(-2*r)+.29*math.exp(-120*(v+.55*u+.19)**2)
                return min(.99,max(.01,z))
            n=(math.sin(i*13.34+j*25.83+.6+member*12.61)*45732.613)%1
            first=band(.12)
            again=band(.44)
            current=.79*n+.21*first
            middle=.6*current+.4*first
            nxt=.36*current+.64*again
            val=[n,current,first,middle,again,nxt,band(.63+member*1.2)][mode]
            a.append(box(i*w/nx,j*h/ny,w/nx+.1,h/ny+.1,palette[int(val*10)],"none",0))
    colour=teal if mode==1 else warm if mode==2 or mode==4 else ink
    weight=3 if mode in [1,2,4] else 1.15
    return grp(cx-w/2,cy-h/2,a+[box(0,0,w,h,"none",colour,weight)])
def history(x,y):
    a=[]
    for k in range(3):
        page=[shape([(0,9),(80,0),(92,61),(12,70)],"#F5F2E3",ink,1.3),
        ["path","#8CC1BA","none",0,"M 4 27 C 47 65 50 11 81 7 L 84 21 C 49 30 55 69 7 43 Z"],
        ["path","none",teal,2,"M 10 47 C 51 72 55 29 86 28"]]
        for i in range(1,6):
            page.extend([line(i*80/6,9-1.5*i,i*80/6+12,70-1.5*i,"#72989C",.8),line(2*i,9+61*i/6,80+2*i,61*i/6,"#72989C",.8)])
        a.append(grp(k*8,-k*13,page))
    return grp(x,y,a)
def shortarrow(x,y,u,v):
    d=math.sqrt((u-x)**2+(v-y)**2)
    return arr(x+5*(u-x)/d,y+5*(v-y)/d,u+7*(x-u)/d,v+7*(y-v)/d)
def grid(cx,cy,read=False):
    a=[]
    tri=[(-45,-19),(40,-19),(-14,43)]
    if read:a.append(shape(tri,sand))
    else:a.append(dot(15,-15,37,sand,warm,1.4))
    for i in range(-2,3):
        a.extend([line(i*30,-60,i*30,60,hair,1),line(-60,i*30,60,i*30,hair,1)])
    for i in range(-2,3):
        for j in range(-2,3):a.append(dot(i*30,j*30,3.3,teal))
    if read:
        a.append(shape(tri,"none",warm,2))
        for u,v in tri:a.extend([dot(u,v,5.3,warm),shortarrow(u,v,0,0)])
        a.append(dot(0,0,5.2,teal))
    else:
        for i in [0,30]:
            for j in [-30,0]:
                a.append(shortarrow(i,j,15,-15))
        a.append(dot(15,-15,5.3,warm))
    return grp(cx,cy,a)
def sphere(x,y,r):
    def at(i,j):
        a=(i+.5*(j%2))*math.pi/8
        b=j*math.pi/10
        return (r*math.cos(b)*math.sin(a),r*math.sin(b))
    def sel(i,j):
        return (i+.5*(j%2))**2+j*j<1.4
    a=[dot(0,0,r,"white",ink,1.45)]
    for j in range(-4,5):
        for i in range(-4,5-j%2):
            for k,l in [(i+1,j),(i,j+1),(i-1+2*(j%2),j+1)]:
                if k< -4 or k>4-l%2 or l>4:continue
                near=sel(i,j) and sel(k,l)
                a.append(line(*at(i,j),*at(k,l),warm if near else hair,2 if near else 1))
            if j in [-4,4]:a.append(line(*at(i,j),0,r*j/4,hair,1))
    for j in range(-4,5):
        for i in range(-4,5-j%2):
            a.append(dot(*at(i,j),4.5 if sel(i,j) else 1.7,warm if sel(i,j) else ink))
    return grp(x,y,a)
def blend(x,y,p):
    a=[dot(0,0,18,teal)]
    arc=[(18*math.sin(i*2*math.pi*p/24),-18*math.cos(i*2*math.pi*p/24)) for i in range(25)]
    a.extend([shape([(0,0)]+arc,warm,"white",1.1),dot(0,0,18,"none",ink,1.3)])
    return grp(x,y,a)
c=[["path","none",edge,1.25,"M 117 314 L 10 314 L 10 10 L 990 10 L 990 314 L 462 314"],big(22,16,400,"Repeat for each forecast step",22),
   text(89,41,275,"Update each history",18),
   history(26,142),big(11,219,141,"History",19),text(10,242,142,"+ forcings",18),
   box(165,77,262,192,pale,edge,1.4),arr(136,177,162,177),
   big(169,80,125,"Fresh noise",18),big(306,80,117,"Forecast",18)]
c+=bend((366,75),(366,66),(79,66),(79,107))
for k in range(3):
    y=129+k*54
    c.extend([patch(226,y,87,45,0,k),patch(366,y,87,45,6,k),arr(276,y,316,y),line(410,y,448,y,edge,1.35)])
c.extend([line(448,129,448,254,edge,1.4),line(448,254,898.5,254,edge,1.4),
    big(447,15,538,"GenCast specific humidity at 700 hPa",22),
    text(459,42,521,"15-day lead, valid 12 Oct 2019 at 06:00 UTC",18)])
for k,n in enumerate(["ONE","TWO","THREE"]):
    x=474+172*k
    c.extend([big(x,62,161,"Draw "+str(k+1),18),img(n,x,87,161,159),line(x+80.5,246,x+80.5,254,edge,1.4),dot(x+80.5,254,2.5,edge)])
c.extend([img("KEY",465,266,438,9),big(902,262,80,"kg/kg",18)])
for i,s in enumerate(["0.002","0.004","0.006","0.008","0.010","0.012"]):
    x=465+(65+66*i)*438/464
    c.extend([line(x,275,x,281),text(x-29,282,58,s,17)])
c.extend([shape([(165,269),(427,269),(462,314),(613,336),(10,336),(117,314)],pale,edge,1.2),
          big(158,272,274,"Denoise at a fixed time",20),text(174,297,244,"DPM-Solver++ 2S (schematic)",18),
          box(10,336,603,531,"white"),box(637,336,353,531,"white"),
          big(19,350,191,"Start",20),text(16,379,195,"Scaled white noise",18),arr(113,406,113,445),
          patch(112,498,121,91,1),big(34,553,155,"Current x",19),
          arr(178,498,228,498),big(178,466,50,"D",22),
          patch(294,498,120,91,2),big(215,553,158,"D(x)",20),
          arr(294,446,294,410),big(211,350,154,"Return D(x)",20),text(204,379,168,"if next noise = 0",18),
          arr(360,498,396,498),blend(418,498,.4),arr(440,498,467,498),
          big(337,391,162,"Blend",20),text(338,417,160,"if next noise > 0",18),line(418,445,418,476,edge,1.2),
          patch(533,498,120,91,3),big(465,553,136,"Midpoint m",19),
          patch(533,756,120,91,4),big(454,812,158,"D(m)",20),
          arr(533,581,533,705),
          patch(112,756,121,91,5),big(23,812,176,"Next x",19),
          blend(294,756,.64),arr(467,756,316,756),arr(271,756,179,756),big(230,784,128,"Blend",19)])
c+=bend((112,585),(112,608),(418,608),(418,521))
c+=bend((294,608),(294,734))
c.extend([dot(294,608,3,"black"),dot(332,639,7,teal),text(349,626,144,"Current x",18,False,"left"),dot(332,670,7,warm),text(349,657,144,"Estimate",18,False,"left")])
c+=bend((47,756),(27,756),(27,498),(46,498))
c.extend([text(39,628,227,"Lower the noise",19),text(39,655,227,"(extra noise optional)",17),
          shape([(545,586),(613,586),(637,336),(637,867),(613,696),(545,696)],pale,"none",0),
          big(548,626,57,"D",23),line(545,586,613,586,edge,1.3),line(613,586,637,336,edge,1.3),line(545,696,613,696,edge,1.3),line(613,696,637,867,edge,1.3),
          big(645,348,337,"Learned denoiser D",22),text(644,378,340,"History, forcings and noise level",18),
          grid(719,477),arr(719,545,719,569),sphere(719,638,64),arr(719,708,719,724),grid(719,791,True),
          big(785,449,204,"Nearby grid points\nfeed a mesh node",19),
          big(790,592,194,"Sparse Transformer",19),text(790,622,194,"Mesh nodes share\ninformation",18),
          big(785,761,204,"Three vertices feed\na grid point",19)])
scene=["board",877,c]
choice="How can repeated draws give different weather at the same valid time? Separate histories advance from a common start as fresh noise enters each step. Without the new random inputs, identical conditions and deterministic updates would have no source of spread here. On the left each row depicts one step in a different draw. The undirected link joins their physical forecast role to the long-lead fields. These synthetic tiles and the example below them illustrate a possible update without reconstructing stored draws. The h, i and j maps are three separate reported endpoint fields, not intermediate states or verified outputs of this code. Their offshore bands differ more visibly than b, c and d. A.a is the verifying analysis. For the final artwork i and j are trimmed one pixel per side to keep the same 86-pixel width as h. The shared key is trimmed to the bar and calibrated at x = 182, 248, 314, 380, 446 and 512. K4:48–71 and K5:68–87 support per-draw rollout and sample identity. K3:17–53 and K10:156–170 initialize from scaled spherical white noise. Optional churn may add noise before each update. At effective level s and next t > 0 set r = sqrt(t/s). The intermediate level is rs. For the illustrative r = 0.60, m = 0.60x + 0.40D(x,s) and x_next = 0.36x + 0.64D(m,rs). Orange sectors indicate the estimate contribution. At t = 0 the selection returns D(x,s) even though the source computes both candidate branches. The diagram draws only the dependencies of the selected result. The two key colours give the contributions of x and the estimate within each blend. D(x) and D(m) omit the noise argument for readability. The solver keeps history and forcings fixed for both calls. Tiles show schematic values and preserve these blends before colour quantization. Each D combines a scaled skip with the scaled network result. Noise encoding conditions normalization. Radius lookup, sparse mesh attention and containing triangle lookup are shown schematically. Retained grid features also enter readout (K1:48–105, K2:70–134,166–200, K7:236–248). The terminal sample may still need the wrapper in K11:54–87 to restore units and add the latest input for shared variables. The illustrated noisy target starts from template-shaped noise. The history and separate future forcings condition the sampler. No clean future target is an inference input. Training instead adds noise to known targets and evaluates weighted squared error (K1:48–105, K9:18–25). A history update retains the required predicted and forced channels. No step duration, checkpoint, preprocessing, training run or causal spread claim can be established from these assets."
