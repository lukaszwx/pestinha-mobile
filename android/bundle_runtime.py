"""Copia o frontend e o runtime Python para o APK, sem depender de CDN em execução."""
import json, shutil, urllib.request
from pathlib import Path
root=Path(__file__).resolve().parent.parent
assets=root/"android/app/src/main/assets"
shutil.copytree(root/"dist",assets,dirs_exist_ok=True)
runtime=assets/"pyodide"; runtime.mkdir(exist_ok=True)
base="https://cdn.jsdelivr.net/pyodide/v0.27.7/full/"
def download(name):
    p=runtime/name
    if not p.exists():
        print("Baixando",name,flush=True)
        with urllib.request.urlopen(base+name,timeout=120) as r:p.write_bytes(r.read())
    return p
for name in ["pyodide.js","pyodide.asm.js","pyodide.asm.wasm","python_stdlib.zip","pyodide-lock.json"]:
    download(name)
packages=json.loads((runtime/"pyodide-lock.json").read_text())["packages"]
done=set()
def package(name):
    if name in done:return
    done.add(name)
    meta=packages[name]
    for dep in meta.get("depends",[]):package(dep)
    download(meta["file_name"])
package("numpy")
