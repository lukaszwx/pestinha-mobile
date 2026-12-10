// Build estático: preserva a aplicação desktop.
const fs=require("node:fs"),path=require("node:path");
const root=path.resolve(__dirname,".."),dist=path.join(root,"dist");
fs.rmSync(dist,{recursive:true,force:true});fs.mkdirSync(dist,{recursive:true});
for(const p of ["index.html","app.js","worker.js","adapter.py","creature.js"])fs.copyFileSync(path.join(__dirname,p),path.join(dist,p));
for(const p of ["pestinha/__init__.py","pestinha/core/__init__.py","pestinha/core/nervous_system.py","pestinha/core/emotion.py","pestinha/core/homeostasis.py","pestinha/core/conditioning.py","pestinha/core/episodic.py","pestinha/core/motor.py","pestinha/core/protesto.py","pestinha/ajustes.py","pestinha/log.py","pestinha/store.py","pestinha/mathutil.py","LICENSE"]){const dest=path.join(dist,p);fs.mkdirSync(path.dirname(dest),{recursive:true});fs.copyFileSync(path.join(root,p),dest)}
console.log("Mobile estático pronto:",dist);
