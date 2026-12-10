# Pestinha / mille-okws — GPL-3.0-or-later. Adaptação móvel.
import json, time
from pathlib import Path
from pestinha.core.nervous_system import LIFBrain
from pestinha.core.emotion import EmotionState
from pestinha.core.homeostasis import Drives
from pestinha.core.conditioning import Conditioning
from pestinha.core.episodic import EpisodicMemory

pasta=Path("/memory")
brain=LIFBrain(seed=23,temperament={"CURIOUS":1.4,"PLAYFUL":1.25,"DISMISS->FRUSTRATION":1.5,"TOY_TAKEN->GLOOM":1.4,"TOY_NEAR->PLAYFUL":1.3})
emotion=EmotionState()
drives=Drives()
cond=Conditioning(pasta/"conditioning.json")
episodios=EpisodicMemory(pasta/"episodes.jsonl",pasta/"preferences.json")
profile=dict(energy_span=900.,sleep_recover=90.,stim_decay=55.,contact_span=180.,emotion_tau=1.5,emotion_dwell=.6)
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
        for n in ("brain","drives","conditioning","preferences"):
            if n in data:(pasta/(n+".json")).write_text(json.dumps(data[n]))
        if isinstance(data.get("episodes"),str):(pasta/"episodes.jsonl").write_text(data["episodes"])
        brain.load(pasta/"brain.json")
        drives.load(pasta/"drives.json",profile)
        cond.load()
        episodios.load()
    except (ValueError,TypeError,OSError):pass

def save():
    brain.save(pasta/"brain.json")
    drives.save(pasta/"drives.json")
    cond.save()
    episodios.save()
    data={}
    for n in ("brain","drives","conditioning","preferences"):
        p=pasta/(n+".json")
        if p.exists():data[n]=json.loads(p.read_text())
    p=pasta/"episodes.jsonl"
    if p.exists():data["episodes"]="\n".join(p.read_text().splitlines()[-500:])
    return json.dumps(data)

def tick(raw):
    global sleeping,auto_sleep,preso,ultimo,ultimo_protesto,ultimo_tick
    m=json.loads(raw);now=time.monotonic()
    dt=.1 if ultimo_tick is None else max(.05,min(.25,now-ultimo_tick))
    ultimo_tick=now
    a=m.get("action","");c=m.get("channels",{});ato=None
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
        elif a=="dismiss":episodios.on_dismiss(episodios.ultima_acao.get("thing") if episodios.ultima_acao else None,0.5,4.)
    cond.set_cue("PRESS",bool(m.get("pressed")),now)
    if a in ("poke","drag","throw"):cond.outcome(now)
    cond.tick(now)
    if not sleeping and drives.sleepy():
        sleeping=auto_sleep=True;episodios.consolidate()
    elif sleeping and auto_sleep and drives.rested():
        sleeping=auto_sleep=False
    if preso:c["PRESO"]=1
    drives.update(dt,profile,sleeping,float(c.get("DRAG",0)),max(0.,emotion.arousal),False,engaged=bool(c.get("WORK")),preso=preso,visitado=bool(c.get("CARESS")))
    c.update(drives.channels());c["ANTICIPATE"]=cond.strength();c["SILENCE"]=.8 if sleeping else .15
    brain.stimulate(c);brain.step(dt*1000)
    brain.learn(1. if c.get("CARESS") else -.6 if c.get("DISMISS") else 0.,dt,.004)
    motors=brain.motor_activity();mood=emotion.update(motors,dt,profile)
    if sleeping:mood="dormindo"
    elif c.get("CARESS"):mood="contente"
    episodios.tick(now,8,8)
    if not sleeping and not m.get("pressed"):
        if preso:
            if motors.get("FUGIR",0)>4 and now-ultimo_protesto>12:
                preso=False;ato="fuga";ultimo_protesto=now
            elif motors.get("ACEITAR",0)>5 and now-ultimo_protesto>12:
                preso=False;ato="perdao";ultimo_protesto=now
            elif now-ultimo_protesto>12 and max(motors.get("CARTAZ",0),motors.get("ANGRY",0))>3:
                ato="protesto";ultimo_protesto=now
        elif now-ultimo>10 and motors.get("TRAVESSURA",0)>2:
            ctx=episodios.context("FOCO" if c.get("WORK") else "MOBILE",mood)
            ato=episodios.choose(ctx,["bilhete","atravessar","meme","nada"],.25)
            if ato!="nada":episodios.start(ctx,ato,object())
            ultimo=now
    return json.dumps(dict(mood=mood,energy=drives.energy,stimulation=drives.stimulation,contact=1-drives.contact,motors=motors,neurons=brain.N,learned=float(abs(brain.learned).sum()),ato=ato,preso=preso,memorias=episodios.preferences()))
