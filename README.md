# Casa Palmera: demo 3D interactiva
- `web/` sitio listo para publicar (Three.js, sin compilación). Probar: `cd web && python3 -m http.server 8000`
- `blender/build.py` modela la casa; `bake.py` hornea luz de día/atardecer/noche; `run.sh 2048 96` rehace todo (unos 3-4 min en M4), `run.sh 1024 24` es borrador.
- `look.sh` saca capturas y `tools/nav.mjs` prueba la navegación.
- Muebles, texturas y cielos: Poly Haven (CC0). Mármol, césped y cuadros: generados con Codex.

## Rehacer desde cero
Requiere macOS con Blender 5.2+, Python 3 y Node.
```
python3 -m venv .venv && .venv/bin/pip install pillow numpy opencv-python-headless pyoidn
.venv/bin/python blender/fetch.py   # descarga modelos, texturas y cielos de Poly Haven
(cd tools && npm install)
./run.sh 2048 96
```
Proyecto ficticio de demostración.

Demo en línea: https://olivermendez.github.io/casa-3d-demo/
