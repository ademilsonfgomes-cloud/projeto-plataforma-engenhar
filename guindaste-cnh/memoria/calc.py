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
# tombamento
phi=math.radians(28); Kp=math.tan(math.pi/4+phi/2)**2; Ka=1/Kp; K=Kp-Ka; gs=18
def Mu(L,n=4000):
    s=0
    for i in range(n):
        z=(i+.5)*L/n; b=1.2 if z<1.2 else .8
        s+=K*gs*z*b*(L-z)*L/n
    return s
L=3.2; Mbase=Mres+H*L; mu=Mu(L)
R.update(Kp=Kp,Ka=Ka,K=K,Mbase=Mbase,Mu=mu,FS=mu/Mbase,Mu28=Mu(2.8),FS28=Mu(2.8)/(Mres+H*2.8))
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
Vk=1.5*Mbase/L; Vd=1.4*Vk; bw=0.8; d=0.72*D
Vc=0.6*fctd*1000*bw*d; VRd2=0.27*(1-25/250)*fcd*bw*d
R.update(Vk=Vk,Vd=Vd,Vc=Vc,VRd2=VRd2)
# bloco
R['h_rig']=(1.2-0.8)/3
Tface=3*(0.45/S*R['Md']-N/8); R['Tface']=Tface; R['As_susp']=Tface/(fyd/10)  # cm2 (fyd kN/cm2 = 43.48)
R['As_susp']=Tface/43.48; R['As_legs']=8*math.pi*1.0**2/4
fbd=2.25*fctd; lb=1.25/4*434.8/fbd*10; R.update(fbd=fbd,lb=lb)
R['sig_plate']=(N/1.0+Mres/(1/6))/1000
# aço
tot_={6.3:37.5,8:31.92,10:72.96,12.5:33.5}; KGM={6.3:.245,8:.395,10:.617,12.5:.963}
R['kg']={k:v*KGM[k] for k,v in tot_.items()}; R['kgT']=sum(R['kg'].values())*1.1
R['vol']=1.2**3+math.pi*.16*2.0
print(json.dumps({k:(round(v,4) if isinstance(v,float) else v) for k,v in R.items()},indent=0))
json.dump(R,open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'R.json'),'w'))
