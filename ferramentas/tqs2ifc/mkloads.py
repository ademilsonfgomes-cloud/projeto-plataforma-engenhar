"""cargas de piso por laje (proposta) + paredes -> /tmp/claude-0/est/loads.json para o montador do projeto"""
import json,re
W=json.load(open('/tmp/claude-0/est/walls.json'))
R=lambda *a:list(a)
def rng(p,a,b):return [f'{p}{i:02d}' if p!='L10' else f'L10{i:02d}' for i in range(a,b+1)]
# classes: (uso, q, g_revest, descrição)
C={'res':('res',1.5,1.0,'apartamento (dorm./sala/coz./banho)'),
   'cor':('cor',3.0,1.0,'circulação / hall de uso comum'),
   'sac':('out',2.5,1.0,'sacada / varanda'),
   'ter':('ter',3.0,2.0,'terraço com acesso (impermeabilização + proteção)'),
   'gar':('gar',3.0,1.0,'garagem / estacionamento'),
   'com':('cor',3.0,1.0,'área comum'),
   'maq':('maq',7.5,1.0,'casa de máquinas'),
   'agua':('out',0.0,36.0,'fundo do reservatório: água 3,50 m (35 kN/m²) + 1,0 revest.'),
   'cob':('cob',1.0,1.0,'cobertura sem acesso (impermeabilização)')}
LV={
 'Térreo':{'*':'gar'},
 'Mezanino':{'*':'com'},
 'Estacionamento':{'*':'gar'},
 'Tipo-1':{'*':'res',**{n:'ter' for n in ['L401','L402','L403','L404','L406','L421']},**{n:'cor' for n in ['L410','L411','L412','L413','L414']},**{n:'sac' for n in ['L419','L420','L422','L423']}},
 'Tipo':{'*':'res',**{n:'cor' for n in ['L507','L508','L509']},**{n:'sac' for n in ['L501','L502','L514','L515','L516','L517']}},
 '9º Pavimento':{'*':'res',**{n:'cor' for n in ['L607','L608','L609']},**{n:'sac' for n in ['L601','L602','L614','L615','L616','L617']}},
 '10º Pavimento':{'*':'res',**{n:'cor' for n in ['L706','L707','L708']},**{n:'sac' for n in ['L701','L715','L716','L717','L718']}},
 'Cobertura':{'*':'ter'},
 'Casa de Máquina':{'*':'maq'},
 "Caixa d'Água":{'*':'agua'},
 "Cobertura Caixa d'Água":{'*':'cob'}}
OUT={}
for lv,rules in LV.items():
    OUT[lv]={'rules':{k:list(C[v][:3])+[C[v][3]] for k,v in rules.items()},'walls':W.get(lv,[])}
json.dump(OUT,open('/tmp/claude-0/est/loads.json','w'),ensure_ascii=False,indent=0)
print({k:len(v['walls']) for k,v in OUT.items()})
