# Pestinha / mille-okws — GPL-3.0-or-later. Adaptação móvel.
import json, time, os, math, random
from pathlib import Path
from pestinha.core.nervous_system import LIFBrain, MotorDecoder
from pestinha.core.emotion import EmotionState
from pestinha.core.homeostasis import Drives
from pestinha.core.conditioning import Conditioning
from pestinha.core.episodic import EpisodicMemory

from pestinha.core.motor import MotorTone
from pestinha.core.protesto import Protesto, STAGE_NAMES

pasta=Path(os.environ.get("PESTINHA_MEMORY","/memory"))
pasta.mkdir(parents=True,exist_ok=True)
tom=MotorTone()
decodificador=MotorDecoder()
raiva=Protesto(pasta/"cartazes.txt",pasta/"protest.json")
tristeza=Protesto(pasta/"cartazes.txt",pasta/"sadness.json","tristeza")
# Frases autorais desta variante; não copiamos o conteúdo artístico original.
(pasta/"cartazes.txt").write_text("""[reclamacao]
A paciência é finita.
Reclamação protocolada.
[manifestacao]
FANTASMAS TAMBÉM TÊM DIREITOS.
[greve]
NÃO ASSOMBRO HOJE.
[revolucao]
O CELULAR AGORA É MEU.
[saudade]
Ainda está aí?
[chorando]
Até fantasmas ficam sozinhos.
[abandonado]
Vou ficar aqui no escuro.
[acordo]
Trégua. Por enquanto.
[volto]
Finalmente você voltou.
""",encoding="utf-8")
brain=LIFBrain(seed=23,temperament={"CURIOUS":1.4,"PLAYFUL":1.25,"DISMISS->FRUSTRATION":1.5,"TOY_TAKEN->GLOOM":1.4,"TOY_NEAR->PLAYFUL":1.3})
emotion=EmotionState()
drives=Drives()
cond=Conditioning(pasta/"conditioning.json")
episodios=EpisodicMemory(pasta/"episodes.jsonl",pasta/"preferences.json")
profile=dict(energy_span=900.,sleep_recover=90.,stim_decay=55.,contact_span=180.,emotion_tau=1.5,emotion_dwell=.6,grievance_up=90.,grievance_down=420.,stage_dwell=15.,stage_up=[.25,.5,.75,1.])
perfil_triste=dict(profile,grievance_up=120.,grievance_down=300.,stage_up=[.2,.5,.8,1.])
fugas=0
carga_fuga=0.
rancor=0.
receio=0.
ultima_fuga=-1e9
ultimo_cartaz=-1e9
ultimo_fogo=-1e9
sentado=False
ultimo_pedido=-1e9
ultimo_bilhete=None
inicio_bilhete=0.
sleeping=False
auto_sleep=False
preso=False
ultimo=0.
ultimo_protesto=0.
ultimo_tick=None

def restore(raw):
    if not raw:return
    try:
        data=json.loads(raw)
        for n in ("brain","drives","conditioning","preferences","protest","sadness","corner"):
            if n in data:(pasta/(n+".json")).write_text(json.dumps(data[n]))
        if isinstance(data.get("episodes"),str):(pasta/"episodes.jsonl").write_text(data["episodes"])
        brain.load(pasta/"brain.json")
        drives.load(pasta/"drives.json",profile)
        cond.load()
        episodios.load()
        raiva.load(profile);tristeza.load(perfil_triste)
        global fugas,rancor,receio
        corner=data.get('corner',{})
        fugas=max(0,int(corner.get('fugas',0)));rancor=max(0.,min(1.,float(corner.get('rancor',0))));receio=max(0.,min(1.,float(corner.get('receio',0))))
    except (ValueError,TypeError,OSError):pass

def save():
    brain.save(pasta/"brain.json")
    drives.save(pasta/"drives.json")
    cond.save()
    episodios.save()
    raiva.save();tristeza.save()
    (pasta/'corner.json').write_text(json.dumps(dict(fugas=fugas,rancor=rancor,receio=receio)))
    data={}
    for n in ("brain","drives","conditioning","preferences","protest","sadness","corner"):
        p=pasta/(n+".json")
        if p.exists():data[n]=json.loads(p.read_text())
    p=pasta/"episodes.jsonl"
    if p.exists():data["episodes"]="\n".join(p.read_text().splitlines()[-500:])
    return json.dumps(data)

def tick(raw):
    global sleeping,auto_sleep,preso,ultimo,ultimo_protesto,ultimo_tick
    global fugas,carga_fuga,rancor,receio,ultima_fuga,ultimo_cartaz,ultimo_fogo,sentado,ultimo_pedido,ultimo_bilhete,inicio_bilhete
    m=json.loads(raw);now=time.monotonic()
    dt=.1 if ultimo_tick is None else max(.05,min(.25,now-ultimo_tick))
    ultimo_tick=now
    a=m.get("action","");c=m.get("channels",{});ato=None;cartaz=None
    if a=="work":ultimo_pedido=now
    if a=="corner":
        if now-ultima_fuga<60:receio=min(1.,receio+.3);fugas=max(0,fugas-1)
        carga_fuga=0.
    if a=="dismiss":
        if raiva.stage and not preso:raiva.repressed();ultimo_cartaz=now-5
        if ultimo_bilhete is not None:
            episodios.on_dismiss(ultimo_bilhete,now-inicio_bilhete,4.);ultimo_bilhete=None
    if a=="sleep":
        sleeping=not sleeping;auto_sleep=False
        if sleeping:episodios.consolidate()
    if a=="corner":
        preso=True;episodios.punir(now,12);c["PLACA"]=1
    elif a=="release":
        preso=False
    elif a in ("poke","caress","drag","throw","dismiss"):
        drives.stimulate(a);drives.touched(a);sleeping=False
        if a=="caress":episodios.on_interaction()
        
    cond.set_cue("PRESS",bool(m.get("pressed")),now)
    if a in ("poke","drag","throw"):cond.outcome(now)
    cond.tick(now)
    if not sleeping and drives.sleepy():
        sleeping=auto_sleep=True;episodios.consolidate()
    elif sleeping and auto_sleep and drives.rested():
        sleeping=auto_sleep=False
    if preso:
        c["PRESO"]=1;c["LEMBRA_FUGA"]=min(1.,fugas*.2);c["RECEIO"]=receio;c["RANCOR"]=rancor
        rancor=min(1.,rancor+dt/120.)
    else:rancor=max(0.,rancor-dt/600.)
    receio=max(0.,receio-dt/1800.)
    if now-ultimo_pedido<60:c["PEDIDO"]=1.
    drives.update(dt,profile,sleeping,float(c.get("DRAG",0)),max(0.,emotion.arousal),bool(m.get("away")),engaged=sentado,preso=preso,visitado=bool(c.get("CARESS")))
    c.update(drives.channels());c["ANTICIPATE"]=cond.strength();c["SILENCE"]=.8 if sleeping else .15
    brain.stimulate(c);brain.step(dt*1000)
    brain.learn(1. if c.get("CARESS") else -.6 if c.get("DISMISS") else 0.,dt,.004)
    motors=brain.motor_activity();tom.update(motors,dt);decisao,mudou=decodificador.update(motors,now);mood=emotion.update(motors,dt,profile)
    if sleeping or preso or raiva.stage>=3:sentado=False
    elif motors.get("SENTAR",0)>6:sentado=True
    elif motors.get("SENTAR",0)<3:sentado=False
    if sleeping:mood="dormindo"
    elif c.get("CARESS"):mood="contente"
    episodios.tick(now,8,8)
    if not sleeping:
        carinho=bool(c.get("CARESS"))
        if not preso:
            mudanca=raiva.update(dt,tom.r["ANGRY"]+.5*tom.r["SAD"],profile,carinho,now)
            solidao=drives.channels()["LONELY"]
            mudanca_triste=tristeza.update(dt,tom.r["SAD"]+.5*solidao,perfil_triste,carinho,now)
            for estado,mudanca_atual in ((raiva,mudanca),(tristeza,mudanca_triste)):
                if mudanca_atual:
                    cartaz=estado.escolher_cartaz(fim_por_carinho=carinho) if estado.stage==0 else estado.escolher_cartaz()
                    cartaz["kind"]=estado.kind;ato="cartaz";ultimo_cartaz=now
            if not cartaz and (raiva.stage or tristeza.stage) and now-ultimo_cartaz>8:
                estado=raiva if raiva.stage else tristeza
                cartaz=estado.escolher_cartaz();cartaz["kind"]=estado.kind;ato="cartaz";ultimo_cartaz=now
            if raiva.stage==4 and random.random()<dt*min(1.,motors.get("PAPEL",0)*.05) and not ato:ato="papel"
            if not ato and tom.r["CHEER"]>.7 and now-ultimo_fogo>40:
                ato="fogos";ultimo_fogo=now
            if not ato and not raiva.stage and not tristeza.stage and not m.get("pressed") and now-ultimo>8 and random.random()<dt*motors.get("TRAVESSURA",0)*.012:
                ctx=episodios.context("FOCO" if c.get("WORK") else "MOBILE",mood)
                ato=episodios.choose(ctx,["bilhete","atravessar","meme","nada"],.25)
                if ato!="nada":
                    ultimo_bilhete=object() if ato!="atravessar" else None;inicio_bilhete=now
                    episodios.start(ctx,ato,ultimo_bilhete)
                ultimo=now
        elif not m.get("pressed"):
            carga_fuga=max(0.,carga_fuga+dt*(motors.get("FUGIR",0)-2.))
            if carinho and motors.get("ACEITAR",0)>6:
                preso=False;ato="perdao";carga_fuga=0.
            elif carga_fuga>70:
                preso=False;ato="fuga";fugas+=1;ultima_fuga=now;carga_fuga=0.
            elif now-ultimo_cartaz>8 and motors.get("CARTAZ",0)>3:
                ato="protesto";ultimo_cartaz=now
    return json.dumps(dict(mood=mood,energy=drives.energy,stimulation=drives.stimulation,contact=1-drives.contact,motors=motors,neurons=brain.N,learned=float(abs(brain.learned).sum()),ato=ato,preso=preso,memorias=episodios.preferences(),cartaz=cartaz,protesto=raiva.stage,tristeza=tristeza.stage,fugas=fugas,decisao=decisao,sentado=sentado,tom=tom.r,velocidade=tom.speed(),pulo=tom.hop_power(),chance_pulo=tom.hop_chance(),olhar=tom.watch(),tremor=tom.shake(),palpebra=tom.lid_droop()))
