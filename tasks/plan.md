# Plan de desarrollo · regla de sonidos densos sin efecto con la ICA identificada (D-F6-341)

**Alineado hasta D-F6-341 y su precisión de las 20:08.** Escrito el lun 30 nov a las 20:20; rehecho a las 20:35 con la precisión. **Aprobado con respuestas (D-F6-343), 30 nov. Integrado el 30 nov a las 20:38 (`6d1a65d`, D-F6-347): `pg_dump` `…_2035_pre_dense_rule.dump`, pytest en el contenedor 590 pasan y 4 se saltan, Vitest 179, backend recreado. `backend/scripts/dense_compare.py` rehace el análisis con las dos reglas.**

**Cuándo:** el cambio y los datos para EEG, esta noche. **La integración, solo después de que EEG valide los datos** y antes de las 12:30 del mar 1 (P02 V2, multimodal, a las 13:00), nunca con una sesión en curso: esta noche, el mar 1 antes de las 9:30, o entre el export de P04 y las 12:30. Si EEG no ha validado a las 12:30, P02 corre con la regla actual (D-F6-341 (3) y precisión de las 20:08).

**Lo que no pude leer:** el Registro de EEG del 30 nov a las 19:10. `Planteamiento_Tecnico_F4.md` del espejo es del 27 nov. Trabajo con lo que dice el tablero; del caso límite de P04 solo sé que son S7-004 y S7-005.

El plan anterior (alto de Events, vie 27) está en `tasks/archive/viernes_27nov_alto_events_plan.md`, con todas sus casillas hechas. `tasks/todo.md` no se toca: tiene casillas de otro trabajo. Las casillas de este plan están al final.

## Qué cambia

Con la regla (3) (`EEG_LIVE_RULE=ica`) **y la ICA identificada**, la marca de ventana densa en sonidos no se aplica: el EEG puede confirmar, vetar y liderar en esas ventanas. Con el respaldo (2), nada cambia. Umbrales, ventanas y el resto del motor no cambian.

**Cuándo sigue aplicando la marca (respaldo (2)):**
- `EEG_LIVE_RULE=nosound`;
- regla `ica` con la ICA no identificada (o todavía sin ajustar);
- regla `ica` después de que un canal salga y la sesión pase a la (2) (`switched_to_nosound_at`): desde ese momento hasta el final.

Es la misma condición que ya usa `live` para decidir con qué regla corta las épocas (`Buffer.effective_rule`).

## Cómo está hoy (leído en el código)

| Pieza | Dónde | Qué hace |
| --- | --- | --- |
| La marca | `backend/app/eeg/window.py`, `evaluate(..., sounds)` | Si recibe `sounds`, añade `sounds_per_s` y `dense` (≥ 1,5 × S6) |
| El efecto | `backend/app/eeg/concordance.py`, `effect()` | Con `dense` y estado `UNDERCHALLENGED` o `STABLE` devuelve UNAVAILABLE |
| En vivo | `backend/app/api/routes/websocket.py`, `_eeg_source` | Pasa `sounds` siempre que la regla es `nosound` o `ica`; **no lee el estado de la ICA** |
| `replay` | `backend/app/adaptation/replay.py`, `xdf_source` | Pasa `sounds` siempre que la regla no es `current` |

## Decisiones de diseño

1. **`dense` y los sonidos por segundo se siguen calculando y se guardan como dato, con un campo que dice si la regla se aplicó** (D-F6-343 (1)(a)). El bloque `eeg` de cada decisión lleva `sounds_per_s`, `dense` y `dense_applies`. `effect()` solo devuelve UNAVAILABLE por densidad cuando `dense` y `dense_applies` son ciertos. Un bloque antiguo sin `dense_applies` se lee como «aplica», así que las sesiones ya guardadas se reconstruyen igual.
2. **Una sola función decide,** `window.density_applies(rule, ica)`, usada por los dos sitios, para que en vivo y `replay` no puedan separarse.
3. **En vivo hay que leer la ICA:** `_eeg_source` añade la columna `ica` a la consulta de `eeg_sessions` que ya hace. Sin fila o sin ICA todavía, la marca aplica (lado prudente).
4. **`replay` respeta el momento del cambio a la (2):** si la sesión cambió a mitad, las ventanas decididas antes van sin la regla y las de después con ella. El momento se pasa de tiempo LSL a ms de sesión como ya hace `research.py`.
5. **`sounds_per_s` es un campo nuevo del bloque guardado** (hasta hoy solo se guardaba `dense`). Nada lee esos campos fuera de `effect()`: ni el monitor ni el resto del backend.
6. **Sin migración, sin `.env`, sin página.** Solo backend: `dist` no se reconstruye.

## Tareas

### T0 · Dejar `git status` limpio · XS
El plan nuevo y el archivado van en un commit `docs(tasks)` en la rama de trabajo. Si no hay OK esta noche, va igual antes de las 9:30, porque `preflight` falla con cambios sin commit.
- **Hecho cuando:** `git status` limpio; mensaje mostrado antes del commit.

### T1 · El cambio y su test · S (4 archivos)
Rama `feature/dense-off-with-ica` en un worktree. Primero los tests, en rojo.
- **Archivos:** `backend/app/eeg/window.py` (la función y el campo), `backend/app/eeg/concordance.py` (el bloque guarda los tres campos; `effect()` mira `dense_applies`), `backend/app/api/routes/websocket.py` (leer `ica`), `backend/app/adaptation/replay.py` (con el momento del cambio), y los tests.
- **Tests nuevos o cambiados:**
  - `test_eeg_option2.py`: `density_applies` en sus cinco casos (`current`, `nosound`, `ica` identificada, `ica` no identificada o sin ajustar, `ica` cambiada a la (2));
  - `test_eeg_live_read.py`: el test actual (`…the_window_carries_the_sound_density`) se parte en dos: la ventana lleva siempre `sounds_per_s` y `dense`; con la ICA identificada en `eeg_sessions`, `dense_applies` es falso; con la ICA no identificada, o con `switched_to_nosound_at`, cierto;
  - `test_replay_xdf.py`: una sesión con cambio a mitad: sin marca antes y con marca después.
- **Hecho cuando:** los tests nuevos fallan antes del cambio y pasan después; `test_a_dense_window_neither_confirms_underchallenged_nor_leads` pasa sin tocarlo (el respaldo (2) no cambia); pytest completo sin fallos nuevos (hoy 576 pasan y 4 se saltan).

### T2 · Datos para EEG: `replay --rule ica` con la regla actual y con la nueva · solo lectura, sin sesión en curso

**Sesiones (las siete tienen XDF, la ICA identificada y ningún cambio a la (2)):**

| | Sesión | Condición |
| --- | --- | --- |
| Multimodales | P08 V1 `61216312` · P03 V1 `9b0de1c3` · P07 V2 `070fd8bd` | `MULTIMODAL_ADAPTIVE` |
| Caso límite | P04 V1 `2d1037a0` (S7-004 y S7-005) | `STATIC` |
| Apoyo | P06 V1 `641bfced` · P07 V1 `e0c8918a` · P02 V1 `e5f484bd` | `STATIC`, `BEHAVIOR_ADAPTIVE`, `BEHAVIOR_ADAPTIVE` |

**Cómo:**
- Un guion de solo lectura, `dense_compare.py`, guardado en la carpeta del export (como `hitches.py`). Llama a las mismas funciones que `replay --xdf --rule ica` y anota además lo que devuelve cada ventana, porque `replay` no imprime `sounds_per_s`.
- Se corre dos veces por sesión con el venv de la PC (`POSTGRES_HOST=127.0.0.1`): desde el código actual (regla actual) y desde el worktree (regla nueva). Solo lee la base y el XDF; el XDF no sale de la PC.
- Antes de correrlo: ninguna sesión en curso ni grabador abierto.

**Qué se entrega, en `Claude outputs/eeg_export_30nov_replay_dense/`:**
- **Un CSV por sesión, ensayo por ensayo (20 filas):** ensayo; estado y causa; acción con sus niveles y razón; `sounds_per_s` de la ventana y la densidad de S6; `dense`; z del Engagement Index y de theta; **efecto del EEG con la regla actual y con la nueva**; si la acción cambia. En las tres multimodales, también la decisión que se tomó en vivo.
- **`resumen.md`:** una tabla por sesión con los conteos por efecto en cada regla, las ventanas con EEG, las acciones distintas y las filas de los VETO; y aparte S7-004 y S7-005 de P04.
- **`README.md`**, con cómo se hizo y los commits de cada corrida.
- El borrador lleva el resumen y remite al export.

**Lo que se espera (tablero, D-F6-341 (2)):** en las tres multimodales, **60 de 60 ventanas con EEG, 0 acciones distintas y los 2 VETO de P07 V2 sin efecto.**
- «Con EEG» = ninguna ventana UNAVAILABLE con la regla nueva.
- «0 acciones distintas» = las 20 decisiones de cada sesión con la misma acción, niveles y razón con las dos reglas, y las mismas que en vivo.
- **Control:** con la regla actual, el guion tiene que reproducir lo de en vivo (UNAVAILABLE: P07 V2 12 y P03 V1 10).
- En P04 y las tres de apoyo no hay número esperado en el tablero: se entregan los datos.

**Si algo sale distinto de lo esperado: aviso a Sebas y no se integra.**

### Parada 1 · datos a EEG
- //review del diff (revisor aparte).
- Resumen para Sebas: diff, tests, y el mensaje para EEG con la ruta del export.
- **Espero dos cosas, las dos: que EEG valide los datos (con su entrada en el tablero) y el «OK integrar» de Sebas.**

### T3 · Integración · solo con EEG validado · sin sesión en curso
1. Comprobar que no hay sesión en curso ni grabador abierto.
2. `pg_dump` en `Respaldos_DB\`.
3. Mostrar el mensaje y unir la rama en `phase/4-eeg-aura` (un commit por cambio; nada en `main`).
4. pytest completo en el contenedor.
5. `docker compose up -d --force-recreate backend` (D-F6-343 (1)(b)) y comprobar: hora de arranque del proceso posterior a la unión, `/health/db` 200, `printenv` con los cuatro interruptores en `true` y `EEG_LIVE_RULE=ica`.
6. `replay --rule ica` de P07 V2 **dentro del contenedor**: tiene que dar lo mismo que la regla nueva de T2.
7. `git status` limpio; `graphify update .`.
- **Hecho cuando:** los siete pasos están anotados en el borrador con su hora, y el aviso «PC lista» dice con qué regla corre P02.

### Parada 2 · cierre
- Borrador: qué se integró, el commit, y la frase para el registro de P02 V2 («primera visita multimodal con la regla nueva», D-F6-341 (4)–(5)).
- Lista de cambios de la spec para PM: D-F6-147 (2) y D-F6-317 (4) solo aplican con el respaldo (2).

## Riesgos

| Riesgo | Efecto | Qué se hace |
| --- | --- | --- |
| **El camino en vivo solo queda probado con tests, no con una sesión.** `replay` prueba el motor y la función, no la lectura de `ica` en `_eeg_source` | Medio | El test de `test_eeg_live_read.py` usa la base real de tests y los tres estados de la ICA. La primera sesión real es P02 V2; EEG la revisa (D-F6-341 (5)) y yo comparo en vivo frente a `replay` en su export |
| La ICA todavía no está guardada cuando llega una decisión | Bajo | `live` la guarda al entrar en S6 y la primera decisión es en S7. Si faltara, la marca aplica, como hoy |
| Un fallo al leer `ica` | Bajo | Está dentro del `try` que ya existe: sin EEG para esa ventana, nunca una decisión perdida |
| `replay` y en vivo difieren justo en el momento de un cambio a la (2) | Bajo | En vivo el cambio llega cuando `live` lo escribe (segundos después). Ninguna sesión del piloto ha cambiado a mitad. Se declara |
| EEG no valida antes de las 12:30, o un número no coincide | — | P02 corre con la regla actual (D-F6-341 (3)); la rama se queda sin unir; nada a medias en la rama principal |
| El «0 acciones distintas» depende de que ninguna sesión cambie con el EEG disponible | Medio | Es justo lo que mide T2. Si cambia una sola acción, no se integra y lo decide Sebas con EEG |

## Respuestas de Sebas (D-F6-343)

1. `dense` y los sonidos por segundo se siguen guardando, con un campo que diga si la regla se aplicó.
2. Al integrar, `docker compose up -d --force-recreate backend` (o `--build`), y después `printenv` y `/health/db`.
3. Se construye esta noche. Datos en el borrador hacia las 22:30. **Integración solo con la validación de EEG:** antes de las 23:30, o el mar 1 de 8:30 a 9:15. A las 9:30 la PC limpia. Si algo falla al integrar, se vuelve a `8dc9846` con el respaldo y P02 corre con la regla actual.

## Después de esto

La opción A del estado de LabRecorder y `autorun` (D-F6-338 (4)) va en otra noche, con su plan.

## Casillas

- [x] T0 · commit `docs(tasks)` del plan; `git status` limpio
- [x] T1 · tests en rojo: `density_applies` (5 casos), lectura en vivo (3 estados de la ICA), `replay` con cambio a mitad
- [x] T1 · `window.density_applies`; `_eeg_source` lee `ica`; `xdf_source` la usa; tests en verde; pytest completo
- [x] T2 · `dense_compare.py`; siete sesiones con la regla actual y con la nueva; CSV por sesión, `resumen.md` y README en `Claude outputs/eeg_export_30nov_replay_dense/`
- [x] T2 · comprobado en las tres multimodales: 60/60 con EEG, 0 acciones distintas, 2 VETO de P07 V2 sin efecto; si no, aviso y no se integra
- [x] Parada 1 · //review; datos a EEG; **EEG valida** y «OK integrar» de Sebas
- [x] T3 · sin sesión, `pg_dump`, unión, pytest en el contenedor, backend reiniciado y comprobado, `replay` de P07 V2 en el contenedor, `git status` limpio, `graphify update .`
- [x] Parada 2 · borrador y frase para el registro de P02 V2
- [ ] Lista de cambios de la spec para PM (D-F6-147 (2) y D-F6-317 (4) solo con el respaldo (2))
