// GPL-3.0-or-later
let py;
const sources=["pestinha/__init__.py","pestinha/core/__init__.py","pestinha/core/nervous_system.py","pestinha/core/emotion.py","pestinha/core/homeostasis.py","pestinha/core/conditioning.py","pestinha/core/episodic.py","pestinha/core/motor.py","pestinha/core/protesto.py","pestinha/ajustes.py","pestinha/log.py","pestinha/store.py","pestinha/mathutil.py","adapter.py"];
self.onmessage=async({data:m})=>{try{
if(m.type==="init"){const base=self.location.hostname==="appassets.androidplatform.net"?self.location.origin+"/pyodide/":"https://cdn.jsdelivr.net/pyodide/v0.27.7/full/";importScripts(base+"pyodide.js");py=await loadPyodide({indexURL:base});postMessage({type:"progress",message:"Carregando NumPy…"});await py.loadPackage("numpy");py.FS.mkdirTree("/pestinha/core");py.FS.mkdirTree("/memory");await Promise.all(sources.map(async p=>{const r=await fetch("/"+p);if(!r.ok)throw Error(p);py.FS.writeFile("/"+p,await r.text())}));py.runPython("import sys; sys.path.insert(0,'/'); import adapter");py.globals.set("raw",m.memory||"");py.runPython("adapter.restore(raw)");postMessage({type:"ready"})}
if(m.type==="tick"){py.globals.set("raw",JSON.stringify(m.payload));postMessage({type:"state",state:JSON.parse(py.runPython("adapter.tick(raw)"))})}
if(m.type==="save")postMessage({type:"memory",memory:py.runPython("adapter.save()")})
}catch(e){postMessage({type:"error",message:String(e)})}};
