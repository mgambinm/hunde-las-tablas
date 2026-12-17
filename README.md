# Hunde las Tablas — v0.3.5

Juego educativo de batalla naval para dos jugadores. Incluye salas online con códigos de sala de 4–8 caracteres (6 aleatorios por defecto), mira compartida, cambio directo de objetivo y recompensas obligatorias. **No está publicado todavía.** No contiene claves ni cuentas de terceros.

## 1. Prueba rápida en Windows (sin Supabase)

Requisitos: Node.js 22 o posterior. No hay dependencias npm que instalar. Descomprime el ZIP y abre PowerShell dentro de la carpeta `hunde-las-tablas` (la que contiene `package.json`).

```powershell
npm run build
npm test
npm start
```

Abre `http://localhost:5173` en el ordenador. Para probar dos jugadores en el mismo PC, abre otra ventana de incógnito u otro navegador. Para probar en dos dispositivos conectados a la misma Wi-Fi, ejecuta `ipconfig` en PowerShell, busca la IPv4 de tu adaptador Wi-Fi (por ejemplo, `192.168.1.34`), y abre `http://192.168.1.34:5173` en el móvil (sustituye la IP de ejemplo por la tuya). Si Windows pregunta por el firewall, autoriza Node.js solo en redes privadas de confianza. No abras puertos del router ni expongas este servidor de pruebas a internet. Si la red aísla dispositivos, la conexión entre ellos no funcionará.

1. El profesor pulsa **Crear sala online**, introduce un alias, elige operaciones y diseña la flota común.
2. Comparte el código de sala; el segundo jugador pulsa **Unirse a una sala**, introduce su alias y código.
3. Cada jugador coloca su propia flota en secreto y pulsa **Flota lista**. Si confirman a la vez y aparece un aviso de sincronización, vuelve a pulsar tras actualizarse la sala.
4. Jugad por turnos. Las operaciones, ataques y habilidades se validan en el servidor. El rival ve la mira provisional, los disparos y los cambios de turno automáticamente. Puedes cambiar de objetivo tocando otra casilla. La tirada de dado bloquea el combate hasta que el defensor confirma el barco hundido, lanza el dado y pulsa Continuar después de que el rival haya visto el resultado. Si hay disparos adicionales pendientes, se conservan.
5. Al recargar, la aplicación intenta recuperar automáticamente la sala desde sessionStorage o localStorage. También puedes volver al inicio y recuperar manualmente la sala, o abandonarla definitivamente y avisar al rival. El borrador de colocación se conserva en localStorage. Usa el mismo navegador, perfil y dirección web; los datos privados se pueden borrar al cerrar una ventana de incógnito. Si el servidor local se cierra, las salas en memoria desaparecen.

El HTML `dist/index.html` también se abre sin servidor, para el modo local en un mismo dispositivo (sin conexión). El modo online requiere el servidor. Los navegadores deben ser modernos; se recomienda Chrome/Edge.

## 2. Publicar en internet (Netlify + Supabase)

Usa un proyecto independiente del de Pasaporte Gambín. No compartas la clave secreta con el niño, ni en GitHub ni en el HTML.

1. Crea un nuevo proyecto en [Supabase](https://supabase.com/dashboard). En SQL Editor, ejecuta el contenido de `supabase/schema.sql`. Esto crea una tabla de salas con RLS y sin acceso para los roles anónimo/autenticado. Solo el servidor con clave secreta puede acceder.
2. En la configuración del proyecto Supabase, copia la URL del proyecto (`https://<referencia>.supabase.co`) y una **Secret key** (`sb_secret_...`). El adaptador también admite la antigua `service_role`, pero se recomienda la nueva clave secreta.
3. Crea un repositorio privado en GitHub y sube esta carpeta completa (no únicamente `dist`). Si tienes Git instalado, desde la raíz:

```powershell
git init
git add .
git commit -m "Hunde las Tablas v0.3.5"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/hunde-las-tablas.git
git push -u origin main
```

4. En [Netlify](https://app.netlify.com/), importa el repositorio como proyecto nuevo. `netlify.toml` define build `npm run build`, carpeta de publicación `dist` y la función `netlify/functions/room.mjs`. No uses un despliegue estático de solo el HTML: no funcionaría el backend.
5. En Netlify añade variables de entorno `SUPABASE_URL` y `SUPABASE_SECRET_KEY`, disponibles para Functions. No uses prefijos de variables públicas como `VITE_`. Si añadiste variables después del primer despliegue, vuelve a desplegar.
6. Abre la URL HTTPS de Netlify en dos navegadores y repite la prueba de partida. Si aparece «Servidor no configurado o no disponible», verifica las variables, los logs de Functions y que se ejecutó el SQL. El adaptador de producción está implementado, pero no se ha probado contra cuentas reales.

Documentación: https://docs.netlify.com/build/functions/configuration/ · https://supabase.com/docs/guides/api · https://supabase.com/docs/guides/getting-started/api-keys

## 3. Implementación

- `src/engine.js`: motor compartido local/servidor (20 pruebas del motor).
- `src/rooms.js`: API autoritativa, autenticación sin cuentas mediante token aleatorio de 256 bits (hash almacenado en servidor), validación de flotas/turnos/operaciones/habilidades, vistas filtradas, control de concurrencia por revisión, almacenes local y Supabase.
- `src/app.js` / `src/online.js`: pantallas, modo local y cliente online. Polling aproximadamente cada 0,75 s mientras esperas al rival o está pendiente el dado, y cada 2,5 s en el resto de situaciones, cuando la pestaña está visible; no utiliza Supabase Realtime ni WebSockets. Se detiene al terminar o salir. Puede omitir animaciones intermedias si varios eventos ocurren entre sincronizaciones, aunque el estado final permanece correcto.
- `netlify/functions/room.mjs`: API de producción, `supabase/schema.sql`: almacenamiento, `server.js`: servidor de desarrollo con memoria, `build.js`: genera HTML autocontenido.
- Las salas caducan tras 24 h sin cambios. La caducidad impide acceso, pero no elimina automáticamente las filas. Limpieza manual en SQL Editor: `delete from public.naval_rooms where expires_at < now();`. Para uso público más amplio, añadir rate limiting, limpieza programada y revisar cuota de funciones/polling. Usar alias, sin nombres completos del menor. No hay historial de usuarios ni cuentas.
- Reglas: tablero 10×10, flota común 1–6 barcos, 1–8 celdas por barco, máximo 32 celdas; rotación, colocación aleatoria, multiplicación/división/mixto, reintentos, dado obligatorio tras hundimiento (salvo último barco, que termina la partida) y seis habilidades (triple, encadenado, bloqueo, escudo, radar, reparación). Una habilidad por turno; cada disparo adicional requiere una operación.

## 4. Verificación y límites

- `npm test`: 35 pruebas (21 motor + 14 online), cubre privacidad, turno, errores, dado, victoria, concurrencia, flotas inválidas, caducidad y recuperación por token.
- `python tests/browser_smoke.py`: partida local completa en Chromium, vista móvil simulada y escritorio.
- `python tests/browser_online.py`: prueba opcional de dos contextos Chromium independientes con servidor HTTP. El entorno de desarrollo bloquea navegación directa a localhost desde Chromium; se ejecutó satisfactoriamente con `HUNDE_BROWSER_BRIDGE=1`, que usa un puente Playwright/Python para llevar peticiones al servidor HTTP real y simula almacenamiento de sesión al reconstruir la página. **No equivale a verificar una conexión de navegador normal, una recarga nativa, dos móviles físicos o un despliegue real.** Requiere Python Playwright y Chromium en `/usr/bin/chromium` (ajustar ruta en Windows).
- No se ha desplegado en Netlify, ni ejecutado el esquema en Supabase ni probado Safari/iPhone. El diseño actual incorpora maquetas navales y las mejoras descritas en el historial de versiones.

## 5. Cambios v0.2.1

- Mira provisional visible solo en el tablero propio del defensor; no se comparte la operación ni su respuesta. Puede haber un pequeño retraso debido al polling.
- Último disparo recibido marcado en el tablero, con pulso inicial; si hunde un barco se marcan todas sus casillas.
- Recompensa obligatoria en dos pasos (aviso con forma del barco y lanzamiento del dado). El servidor impide saltársela; persiste al recuperar la sala. El último barco no genera dado porque termina la partida.
- Triple ataque conserva el contador incluso si se interrumpe por el dado de un rival. Encadenado también conserva su estado. Las cartas se activan manualmente antes de elegir objetivo.
- Pruebas añadidas de cambio de mira, pausa del triple, bloqueo con recompensa y último disparo. Las pruebas de navegador comprueban cambio de objetivo, marca recibida, confirmación y recuperación de la pantalla de dado. La prueba local fuerza un 1 para comprobar los tres disparos en la interfaz; la API online también comprueba determinísticamente la habilidad.
- Actualizar los dos clientes y el servidor juntos. Iniciar una sala nueva: no se migran partidas en curso de v0.2.0. No hay cambios en el esquema SQL.

## Cambios v0.3.0

- Dirección artística de maquetas navales: mesa de madera, cartas, tablero enmarcado, miniaturas SVG modulares, dado dibujado y portada ilustrada. Sin recursos externos.
- Cambio directo de objetivo sin autofocus del campo de respuesta; las pulsaciones rápidas se conservan en una cola que prioriza el último objetivo. El disparo espera a que el servidor confirme la selección.
- Conserva las reglas, el modo local, el servidor y el esquema de base de datos. No hay migración SQL adicional. Crear una sala nueva para probar.
- Regresiones de navegador: cambio directo tras introducir una respuesta, cambio rápido durante una petición retrasada y actualización de mira en el defensor.
- Los efectos de combate anteriores se mantienen; las miniaturas son vectores 2D con volumen simulado, no modelos 3D reales.

## Cambios v0.3.2 — Combate cinematográfico

- Dado con resultado público y persistente: después de lanzar, el servidor espera la confirmación automática de visualización del rival y el botón Continuar del beneficiario. Si el rival está desconectado hay que recuperar su sala; no se pierde el resultado ni se puede volver a tirar.
- Inventarios públicos, anuncio de habilidades para ambos y registro de los últimos 40 eventos públicos. Radar conserva en privado su zona y su respuesta, escudo conserva su ubicación privada. El modo local muestra el aviso al activar y el resumen de la última habilidad.
- Cinemática de unos 3 segundos: vuelo, pausa y revelación del impacto, con sacudida visual y vibración física si el navegador la soporta. El resultado se calcula en el servidor al responder correctamente; la interfaz lo revela al terminar el vuelo. Por la sincronización por polling las animaciones pueden empezar con cierto desfase entre dispositivos.
- Cuatro miniaturas SVG originales para la flota predefinida, con rotación y recorte por casillas; barcos creados o editados manualmente mantienen colores. Son dibujos 2D, no modelos 3D.
- Banda sonora original sintetizada de aire marinero, gaviotas sintetizadas periódicas, sonidos de lanzamiento, vuelo, agua, impacto, hundimiento/bocina, escudo, dado, habilidad, error, victoria y derrota. Audio se desbloquea con interacción del usuario, y el botón del altavoz lo silencia. No hay ficheros de música externos ni grabaciones reales; comprobar volumen en cada dispositivo.
- Actualizar los dos clientes y servidor juntos, crear sala nueva. No cambia el esquema SQL.

## v0.3.2 — Mar en calma

- La música sintetizada anterior se ha retirado. Ambiente de mar y gaviotas, controles separados para efectos, ambiente y música. El menú Audio permite elegir un fichero de música propio; no se sube ni se comparte, y se pierde al recargar.
- Cinemática de ataque a pantalla completa. El defensor conserva su tablero: la bomba desciende a la casilla concreta antes de revelar el impacto. Las animaciones se reducen si el navegador solicita movimiento reducido.
- Movimiento suave de las miniaturas predefinidas, sin alterar coordenadas ni reglas. Se conservan las casillas de barcos personalizados.

## Cambios v0.3.3

- Recuperación automática online, token en localStorage y sessionStorage, borradores de colocación, salida reversible y abandono comunicado al rival. No guarda partidas locales ni perfiles históricos; las salas del servidor de desarrollo se pierden al reiniciarlo.
- Códigos automáticos de seis caracteres o personalizados de 4–8 letras/números. La identidad sigue protegida por token de 256 bits; un código corto no es una contraseña robusta. No usar datos personales. Para producción, añadir límites de intentos y de solicitudes; ejecutar el SQL actualizado para migrar el formato de códigos.
- Cuatro escenarios compartidos (tropical, atardecer, nocturno, hielo), movimiento más perceptible de miniaturas, humo en casillas dañadas propias y animación de hundimiento en tablero del defensor online. Los barcos personalizados siguen siendo casillas.
- Sin música ni ambiente sintetizado por defecto; se conserva la opción de ambiente y música local, y todos los efectos. No se distribuye música de terceros todavía.
- `tests/browser_recovery.py`: prueba de recuperación mediante almacenamiento simulado y puente HTTP en Chromium; la navegación nativa a un origen de prueba también está bloqueada por el entorno.

## Cambios v0.3.4 — Cuatro mares

- Cuatro vistas previas seleccionables con cambio inmediato del tema de toda la aplicación, incluso en la configuración. Los campos y reglas no se reinician. Los dos jugadores reciben el escenario desde la sala.
- Paletas completas para fondos, paneles, formularios, botones, inventarios, avisos y tableros; luces nocturnas solo en barcos propios y en colocación, reflejos cálidos y detalles de hielo. Se mantienen los estados de combate.
- `python tests/browser_themes.py` comprueba las cuatro paletas con estilos computados, preservación de formularios, luces propias y ancho móvil.
- Sin cambios SQL respecto a v0.3.3. Si es un proyecto nuevo, ejecuta el esquema incluido. Para uso por dos personas, prueba primero el plan de alojamiento sin comprometer gastos; el polling consume invocaciones y tráfico, por lo que hay que vigilar las cuotas. No se ha realizado el despliegue en cuentas reales.

### v0.3.5 — Radar visible
Resultado privado con confirmación manual, aviso y casillas marcadas durante el turno. Se conserva al recuperar la sala. No requiere migraciones SQL.
