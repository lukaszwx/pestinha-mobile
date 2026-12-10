# Adaptação móvel do Pestinha / mille-okws — GPL-3.0-or-later.
import json,time
from pathlib import Path
from pestinha.core.nervous_system import LIFBrain
from pestinha.core.emotion import EmotionState
from pestinha.core.homeostasis import Drives
from pestinha.core.conditioning import Conditioning
brain=LIFBrain(seed=23,temperament={"CURIOUS":1.4,"PLAYFUL":1.2})
emotion=EmotionState()
drives=Drives()
cond=Conditioning("/memory/conditioning.json")
profile=dict(energy_span=900.,sleep_recover=90.,stim_decay=55.,contact_span=180.,emotion_tau=1.5,emotion_dwell=.6)
sleeping=False
def restore(raw):
    if not raw:return
    try:
        data=json.loads(raw)
        for n in ("brain","drives","conditioning"):
            if n in data:Path("/memory/"+n+".json").write_text(json.dumps(data[n]))
        brain.load("/memory/brain.json")
        drives.load("/memory/drives.json",profile)
        cond.load()
    except (ValueError,TypeError,OSError):pass
def save():
    brain.save("/memory/brain.json");drives.save("/memory/drives.json");cond.save()
    return json.dumps({n:json.loads(Path("/memory/"+n+".json").read_text()) for n in ("brain","drives","conditioning")})
def tick(raw):
    global sleeping
    m=json.loads(raw);dt=.1;a=m.get("action","");c=m.get("channels",{});now=time.monotonic()
    if a=="sleep":sleeping=not sleeping
    if a in ("poke","caress","drag","throw"):
        drives.stimulate(a);drives.touched(a);sleeping=False
    cond.set_cue("PRESS",bool(m.get("pressed")),now)
    if a in ("poke","drag","throw"):cond.outcome(now)
    cond.tick(now)
    if drives.sleepy():sleeping=True
    drives.update(dt,profile,sleeping,float(c.get("DRAG",0)),max(0.,emotion.arousal),False,engaged=bool(c.get("WORK")))
    c.update(drives.channels());c["ANTICIPATE"]=cond.strength();c["SILENCE"]=.8 if sleeping else .15
    brain.stimulate(c);brain.step(dt*1000);brain.learn(1. if c.get("CARESS") else 0.,dt,.004)
    motors=brain.motor_activity();mood=emotion.update(motors,dt,profile)
    if sleeping:mood="dormindo"
    elif c.get("CARESS"):mood="contente"
    return json.dumps(dict(mood=mood,energy=drives.energy,stimulation=drives.stimulation,contact=1-drives.contact,motors=motors,neurons=brain.N,learned=float(abs(brain.learned).sum())))
