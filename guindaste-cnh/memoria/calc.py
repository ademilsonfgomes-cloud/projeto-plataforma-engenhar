import math, json
g=9.80665
R={}
# ações (kgf / m)
Q=1000; Ht=100; psi=1.15; lanca=350; xl=2.6; cab=200; xc=0.3; tot=1412; col=tot-lanca-cab
R.update(col=col)
Mk_s=(Q+Ht)*5.0+lanca*xl+cab*xc          # kgf.m estático
Mk_d=(Q+Ht)*psi*5.0+lanca*xl+cab*xc
Mt_test=(1.25*Q+Ht)*5.0+lanca*xl+cab*xc
Nk=tot+Q+Ht; Nk_d=tot+(Q+Ht)*psi
R.update(Mk_s=Mk_s,Mk_d=Mk_d,Mtest=Mt_test,Nk=Nk,Nk_d=Nk_d)
kN=lambda kgf: kgf*g/1000
M=kN(Mk_d); N=kN(Nk_d)
a=2*math.pi*1/60*... if False else None
H=0.05*(Q+Ht+lanca)*g/1000; MH=H*5.0
Mres=math.hypot(M,MH)
Mt=(Q+Ht)*g/1000*0.026*5.0+0.5   # aprox
R.update(M=M,N=N,H=H,MH=MH,Mres=Mres,Md=1.4*Mres,Nd=1.4*N)
# chumbadores
S=6*0.45**2; dcorner=0.45*math.sqrt(2)
c_axis=0.45/S; c_diag=dcorner/S
R.update(S=S,c_axis=c_axis,c_diag=c_diag)
R['T_s']=c_diag*kN(Mk_s)-kN(Nk)/8; R['T_d']=c_diag*Mres-N/8; R['T_ELU']=c_diag*1.4*Mres-N/8
Ab=math.pi*3.0**2/4; R['Ab']=Ab; R['FtRd']=0.75*Ab*40/1.35*10/10*1  # kN (fub 400 MPa = 40 kN/cm2)
# arrancamento cone (CEN/TS, fissurado) por chumbador isolado
hef=650; R['NRk']=7.7*math.sqrt(25)*hef**1.5/1000; R['NRd']=R['NRk']/1.5
# fundação
gc=25; Ab_=1.2**3*gc; Af=math.pi*0.4**2*2.0*gc; A=math.pi*0.4**2
Nb=N+Ab_+Af; sig=Nb/A
R.update(Wb=Ab_,Wf=Af,Nb=Nb,A=A,sig=sig,sigk=sig/98.0665)
# tombamento — elemento curto e rígido (bloco + fuste) girando em torno de um ponto z0, sem cortante na base
phi=math.radians(28); Kp=math.tan(math.pi/4+phi/2)**2; Ka=1/Kp; K=Kp-Ka; gs=18
bw=lambda z: 1.2 if z<1.2 else .8
def solve(pu_fn,L,H,M0,n=3200):
    dz=L/n; zs=[(i+.5)*dz for i in range(n)]; pu=[pu_fn(z) for z in zs]
    def res(z0):
        F1=sum(p*dz for z,p in zip(zs,pu) if z<z0); F2=sum(p*dz for z,p in zip(zs,pu) if z>=z0)
        m1=sum(p*z*dz for z,p in zip(zs,pu) if z<z0); m2=sum(p*z*dz for z,p in zip(zs,pu) if z>=z0)
        F=(m2-m1)/M0; return F*H-(F1-F2), F
    lo,hi=0.3*L,0.99*L
    for _ in range(50):
        m=(lo+hi)/2
        if res(m)[0]>0: lo=m
        else: hi=m
    return res(lo)[1], lo
L=3.2
pR=lambda z: K*gs*z*bw(z)            # Rankine líquido (estado plano, limite inferior)
pB=lambda z: 3*Kp*gs*z*bw(z)         # Broms (solo não coesivo, efeito 3D)
FSr,z0=solve(pR,L,H,Mres); FSb,_=solve(pB,L,H,Mres)
R.update(Kp=Kp,Ka=Ka,K=K,FS=FSb,FSr=FSr,z0=z0,Mbase=Mres,Mu=FSb*Mres,Mur=FSr*Mres)
R['dep']=[(Lx,)+tuple(round(v,3) for v in (solve(pR,Lx,H,Mres)[0],solve(pB,Lx,H,Mres)[0])) for Lx in [2.0+0.1*i for i in range(17)]]
R['FStest']=solve(pB,L,H,kN(Mt_test))[0]; R['FSr_test']=solve(pR,L,H,kN(Mt_test))[0]
# diagramas de serviço ao longo da profundidade (pressão mobilizada = pu/FS, mesma forma nos dois métodos)
n=320; dz=L/n; zz=[]; pp=[]; VV=[]; MM=[]; V=H; Mz=Mres; Fs=0; Ms=0
for i in range(n+1):
    z=i*dz; zz.append(round(z,4))
    p=pR(z)/FSr*(1 if z<z0 else -1); pp.append(p)
    VV.append(V); MM.append(Mz)
    if i<n:
        zm=z+dz/2; pm=pR(zm)/FSr*(1 if zm<z0 else -1)
        Mz+= V*dz - pm*dz*dz/2; V-= pm*dz
R.update(zz=zz,pp=pp,VV=VV,MM=MM)
iF=[i for i,z in enumerate(zz) if z>=1.2]
R['M_fuste_top']=MM[iF[0]]; R['Vmax_f']=max(abs(VV[i]) for i in iF); R['Vbase_check']=VV[-1]; R['Mbase_check']=MM[-1]
# fuste flexão (seção circular, retângulo equivalente)
D=0.8;c=0.06;fcd=25e3/1.4;fyd=500e3/1.15;Es=210e6
def MRd(nb,phi_,Nd=0):
    As1=math.pi*phi_**2/4; rs=D/2-c; bars=[rs*math.cos(2*math.pi*i/nb) for i in range(nb)]
    def F(x):
        a_=0.8*x; yt=D/2; yc=yt-a_; n=400; Ar=0; Sm=0
        for kk in range(n):
            y=yc+(yt-yc)*(kk+.5)/n
            if abs(y)>=D/2: continue
            w=2*math.sqrt((D/2)**2-y**2); dA=w*(yt-yc)/n; Ar+=dA; Sm+=dA*y
        Fs=Ms=0
        for y in bars:
            e=0.0035*(x-(yt-y))/x; s_=max(-fyd,min(fyd,e*Es)); Fs+=s_*As1; Ms+=s_*As1*y
        return 0.85*fcd*Ar+Fs-Nd, 0.85*fcd*Sm+Ms
    lo,hi=.01,D
    for _ in range(80):
        m=(lo+hi)/2
        if F(m)[0]>0: hi=m
        else: lo=m
    return F(lo)[1], lo
mr,x=MRd(10,0.0125); R.update(MRd=mr,xLN=x,As=10*math.pi*1.25**2/4, rho=10*math.pi*1.25**2/4/(math.pi*40**2))
fctd=0.7*0.3*25**(2/3)/1.4; R['fctd']=fctd
Vk=R['Vmax_f']; Vd=1.4*Vk; bw_=0.8; d=0.72*D
Vc=0.6*fctd*1000*bw_*d; VRd2=0.27*(1-25/250)*fcd*bw_*d
R.update(Vk=Vk,Vd=Vd,Vc=Vc,VRd2=VRd2)
# bloco
R['h_rig']=(1.2-0.8)/3
Tface=3*(0.45/S*R['Md']-N/8); R['Tface']=Tface; R['As_susp']=Tface/(fyd/10)  # cm2 (fyd kN/cm2 = 43.48)
R['As_susp']=Tface/43.48; R['As_legs']=8*math.pi*1.0**2/4
fbd=2.25*fctd; lb=1.25/4*434.8/fbd*10; R.update(fbd=fbd,lb=lb)
R['sig_plate']=(N/1.0+Mres/(1/6))/1000
# aço
# chumbador CH1 em J (gancho 180°): arrancamento por apoio do gancho (ACI 318-19, 17.6.3.2.2b)
da=30; eh=4.5*da; R.update(da=da,eh=eh)
R['Np']=0.9*25*eh*da/1000; R['NpRd']=0.70*R['Np']          # kN, concreto fissurado (psi_c,P = 1,0)
R['CH_L']=160+650+math.pi*(90+15)+135; R['CH_kg']=math.pi*3.0**2/4*R['CH_L']/10*7.85/1000
# N3 em U + N6 (U invertido), traspasse com N3
fctm=0.3*25**(2/3); fbd_=2.25*0.7*fctm/1.4; lb10=10/4*434.8/fbd_; R['lb10']=lb10
R['lbnec_N6']=max(lb10*R['As_susp']/R['As_legs'],0.3*lb10,100); R['l0t_N6']=max(2.0*R['lbnec_N6'],0.3*2.0*lb10,150,200)
tot_={6.3:37.5,8:31.92,10:16*3.28+16*2.38+4.70,12.5:33.5}; KGM={6.3:.245,8:.395,10:.617,12.5:.963}
R['kg']={k:v*KGM[k] for k,v in tot_.items()}; R['kgT']=sum(R['kg'].values())*1.1
R['vol']=1.2**3+math.pi*.16*2.0
print(json.dumps({k:(round(v,4) if isinstance(v,float) else v) for k,v in R.items()},indent=0))
json.dump(R,open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'R.json'),'w'))
