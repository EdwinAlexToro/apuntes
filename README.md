# Apuntes

PWA instalable para capturar ideas musicales (o cualquier idea) y organizarlas progresivamente como mapa mental, pensada para usarse en el celular y sin conexión.

## Idea

- **Un solo espacio con varias raíces**: capturas ideas sueltas sin decidir antes en qué libreta van.
- **Árbol + vínculos laterales**: cada idea puede «colgar de» otra (esqueleto del mapa) y además estar «relacionada con» ideas de otras ramas sin duplicarse.
- **Progresivo**: primero un título; cuando quieras, nota, etiquetas, color, estado (`Idea` / `En proceso` / `Lista`) y conexiones.
- **Fecha y vistas**: cada tarjeta y cada nodo del mapa muestra abajo a la derecha la fecha de creación (`Martes 29 Dic 20:14`, en el color de la tarjeta) y cuántas veces se ha abierto la idea, para detectar conceptos que llevas tiempo sin repasar.
- **Leer o editar**: abrir una idea existente muestra su ficha en modo lectura; un toque en «Editar» (o en el título/la nota) habilita los campos. Las ideas nuevas nacen en edición.
- **Estética**: base oscura tipo VS Code Dark Modern con fondo en capas (marco más oscuro, lienzo de editor con guías sutiles y bordes nítidos), manteniendo los seis colores propios para cada tarjeta.

## Vistas

- **Ideas**: captura rápida, búsqueda, filtros por estado, raíces y etiquetas, y botón `+` en cada tarjeta para añadir una hija.
- **Mapa**: el mismo contenido como esquema contraíble, con líneas de conexión y vínculos laterales punteados.
- **Datos**: exportar/importar JSON, sincronización bajo petición con el PC (Tailscale), cargar un ejemplo musical y vaciar los apuntes.

Todo se guarda automáticamente en `localStorage` del dispositivo. No hay backend ni dependencias externas: funciona 100% offline tras la primera carga.

## Archivos

- `index.html`: aplicación completa (single-file, sin build).
- `manifest.webmanifest`: manifiesto PWA.
- `sw.js`: service worker para caché/offline.
- `icons/`: iconos para Android e iOS.
- `.nojekyll`: para publicar en GitHub Pages sin procesamiento de Jekyll.
- `sync_server.py` + `*.bat` + `LEER-SYNC.md`: sincronización opcional móvil ↔ PC por Tailscale, solo cuando se solicita. `apuntes-sync/` y `sync-config.json` se ignoran en `.gitignore`.

## Ejecutar localmente

El service worker requiere servir la carpeta por HTTP (no abrir como `file://`):

```bash
python -m http.server 8000
# o: npx serve .
```

Luego abre `http://localhost:8000`.

## Publicar en GitHub Pages

1. Crea un repositorio y sube el contenido de esta carpeta a la raíz.
2. En **Settings → Pages**: *Deploy from a branch*, rama `main`, carpeta `/ (root)`.
3. Los paths son relativos (`./`), así que también funciona en un subdirectorio de Pages.

## Instalar en el celular

- **Android (Chrome)**: abre la URL, menú de tres puntos → «Instalar app» o «Añadir a pantalla de inicio».
- **iPhone (Safari)**: abre la URL, botón Compartir → «Añadir a pantalla de inicio».

## Actualizar

Sube los archivos cambiados y aumenta la versión en `sw.js` (`apuntes-v1` → `apuntes-v2`).
