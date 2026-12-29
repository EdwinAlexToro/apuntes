# Sincronización entre móvil y PC (Tailscale + Windows)

Solo se sincroniza **cuando lo pides**: con el botón «Sincronizar ahora» en el móvil, o desde el PC con `Pedir sincronización.bat`. No hay sincronización automática al guardar.

## 1. Preparación (una sola vez)

1. Tailscale instalado e iniciado **en el PC y en el móvil**, con la misma cuenta (MagicDNS y HTTPS activados, viene por defecto). Si **Tailscale Serve no está activado en tu tailnet**, actívalo una vez en `https://login.tailscale.com/f/serve` (Tailscale te muestra el enlace exacto al intentarlo). Sin este paso la URL HTTPS no se genera.
2. En el PC, doble clic en **`Iniciar Apuntes.bat`**. La primera vez genera un PIN en `sync-config.json` y lo muestra en la consola, junto con la URL `https://TU-PC.tailXXXX.ts.net/`.
3. En el móvil, abre esa **misma URL con Tailscale conectado** y **instálala como PWA** (menú del navegador → «Añadir a pantalla de inicio»). Esa instalación reemplaza a la de GitHub para los apuntes.
4. Si ya tenías apuntes en la versión anterior: **Datos → Exportar JSON** allí, y **Datos → Importar JSON** en la nueva instalación. Es el único paso manual.
5. En **Datos → Sincronización**, pega la URL (`https://TU-PC.tailXXXX.ts.net/`) y el PIN. Se guardan solo en el móvil y no salen en el JSON exportado.

> Los archivos `apuntes-sync/` (con `apuntes.json` y su copia `.bak`) y `sync-config.json` están en `.gitignore`: nunca se suben a GitHub.

## 2. Uso diario

| Quién lo pide | Acción | Resultado |
|---|---|---|
| **Móvil** | Datos → **Sincronizar ahora** | Se fusionan móvil y PC al instante |
| **PC, app abierta en el móvil** | Doble clic en **`Pedir sincronización.bat`** | En ~10 s el móvil responde y se actualiza `apuntes.json` |
| **PC, app cerrada en el móvil** | Doble clic en **`Pedir sincronización.bat`** | Queda una petición pendiente; al abrir la app se sincroniza sola |

La fusión es **por idea** (`id` + fecha de edición): gana la versión más reciente de cada ficha, y las ideas eliminadas quedan marcadas para no reaparecer. Si el PC está apagado o el móvil no tiene Tailscale, la app sigue funcionando offline y muestra «Servidor no disponible».

## 3. Detener / comprobar

- **`Detener Apuntes.bat`**: apaga Tailscale Serve. Cierra también la ventana negra de `Iniciar Apuntes.bat`.
- `python sync_server.py estado`: muestra si el servidor está activo, cuántas ideas hay y si hay petición pendiente.
- El archivo `apuntes-sync/apuntes.json` se puede abrir con cualquier editor; antes de cada escritura se guarda `apuntes.json.bak`.

## 4. Si algo no conecta

- Comprueba que Tailscale esté **activo en ambos dispositivos** y que el móvil vea al PC en la lista de máquinas.
- Comprueba que `Iniciar Apuntes.bat` siga abierto en el PC (no lo cierres mientras quieras sincronizar).
- Verifica que la URL y el PIN en **Datos → Sincronización** sean exactamente los de la consola del PC.
- Si al abrir la app aparece vacía, es que se instaló desde otra URL distinta (cada URL tiene su propio almacenamiento): importa el JSON exportado una vez.
