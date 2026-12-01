# Plan de desarrollo · disposición nueva del monitor e índices sin decisión del EEG (D-F6-344, D-F6-345)

**Alineado hasta D-F6-358.** Escrito el mar 1 dic a las 09:12, solo leyendo. **Aprobado con respuestas (D-F6-351 (1)), 1 dic.** Se construye esta noche, después del export de P08, con las dos paradas de capturas; cada parte se enciende con su número. **Integrado el 1 dic a las 17:50 (`412bd35`), con `MONITOR_LAYOUT_TR` y `MONITOR_INDICES_NO_EEG` apagados y fuera de `.env`: `pg_dump` `…_1738_pre_monitor_layout.dump`, pytest en el contenedor 624 pasan y 4 se saltan, Vitest 192, e2e del monitor 11, backend recreado. Lo que no entró y lo que falta para encender está en `Claude outputs/Borrador_Plan_Fase6_9_1dic.md`.**

**Dónde vive este plan:** en `tasks/plan.md` desde el mar 1 dic, después del export de P08 (D-F6-351 (1)(d)). El plan de la regla densa está en `tasks/archive/lunes_30nov_regla_densa_plan.md`; su única casilla abierta, la lista de la spec, es N3 aquí. `tasks/todo.md` no se toca: tiene casillas de otro trabajo.

**Leído:** `MonitorDisposicionTR*` y `LiveIndicesNoEEG*` por sus capturas (`Disposicion_TR_1440x900_claro.png`, `Indices_sin_decision_behaviorS7_1440_claro.png`, `…staticS7…`); `design-system.md` de `design-handoff/` (secciones *Layout with traces on* e *indices without EEG decisions*, las dos **Validated**); §8 de `Contenido_UI_Monitor_Indices.md`; `LiveMonitor.tsx`, `IndicesWindow.tsx`, el endpoint `live_snapshot` y `window.py`.

**No leído:** los `.dc.html` por dentro (1,3 MB cada uno; las medidas exactas las saco al construir), los estados que no están en las tres capturas, y el **§8.10**, que no está en la copia del espejo (es del 27 nov): ver la duda 11.

## Qué se construye

**D-F6-344 · disposición con las trazas encendidas (1440 × 900):**
- Sync pasa a System (tres filas al final: *S3 sync taps*, *Sync offset*, *Sync dispersion*); el panel Sync sale de la columna derecha.
- La regla de color de *Signal quality* pasa a una *i* junto a *Last 5 s*. La línea de 60 Hz se queda.
- Columna derecha: *Channel traces* y debajo Events con el resto del alto (≈ 9 líneas).
- *Live indices*, arriba: **B1** (estado del EEG, con umbrales provisionales e histéresis) y **B2** (una línea por etapa).
- *Live indices*, abajo: la cuenta bajo el eje con el texto de A4 y la leyenda en una fila (*Epochs*, *Decision point*, *Not valid*, *Not used*).
- Textos A del §8: A1 (iconos *i*), A2 (nombre del eje), A3 (efecto del EEG en palabras), A5 (rótulo de la zona Normal).

**D-F6-345 · índices en `BEHAVIOR_ADAPTIVE` y `STATIC`:**
- En S7: fuera la zona Normal, la línea de −1,5, los puntos de decisión, la palabra de banda y la cuenta. Queda la traza por época, una línea en z 0, el eje de ensayos y la z de la ventana en la lectura («After trial n»), sin palabra.
- **Épocas POOR en rojo** (D-F6-347 (5)); el gris sigue gris.
- Línea fija en el sitio de B2, de S1 a S9: *The EEG does not decide in this condition. It is only recorded.*, con su *i*.
- *Adaptation decisions*: en `BEHAVIOR_ADAPTIVE`, sus decisiones sin efecto del EEG; en `STATIC`, *No adaptation in this condition* y *Static condition. Levels stay as set; there are no decisions.*
- Fuera de S7 solo cambia la línea de B2.

**No cambia:** `live.py`, el motor, `autorun`, la base (sin migración), los anchos de columna 5-6-5, las trazas y los tokens. Con los interruptores apagados el JSON y la página son los de hoy.

## Decisiones de diseño

1. **Dos interruptores en el backend, apagados y fuera de `.env`:** `MONITOR_LAYOUT_TR` (D-F6-344) y `MONITOR_INDICES_NO_EEG` (D-F6-345, que necesita el primero encendido). Cada decisión se enciende con su número, y es la forma que ya tienen `MONITOR_LIVE_INDICES` y `MONITOR_INDICES_WINDOW`. La página no tiene interruptor propio: dibuja lo que el JSON le dice (`layout`, `indices.session.decides`).
2. **B1 se calcula en el backend,** con una función pura sobre las épocas que ya lee `_session_trace` (cuántas POOR en las últimas 24, la histéresis recorriendo desde S6) y la llegada de muestras que ya está en `eeg_sessions`. La página solo pinta marca, palabra y detalle. Así los umbrales tienen un solo sitio y un pytest.
3. **La z por ventana de D-F6-345 la da la API, solo lectura,** con `window.evaluate` sobre `eeg_epochs` y la referencia guardada, una por ensayo desde el 3.º, como `replay`. No escribe nada y no pasa por `live.py` ni por el motor. Solo se calcula en esas dos condiciones y con el interruptor encendido.
4. **A3 con la regla nueva:** *EEG not used: many task sounds* sale solo si `dense` y `dense_applies` son ciertos. Con la ICA identificada ya no debería salir nunca. El backend expone esos dos campos de la decisión; la página no lee el payload.
5. **Lo que queda fuera** (está en el dibujo, pero no en el alcance de D-F6-344 (2)): los carriles ESL/LAL de *Adaptation decisions* con «1 of 3 changes used», la segunda línea con la razón en palabras de cada decisión, y el detalle de cada evento en Events («trial 12, T2, correct, 2.31 s»). Hoy esos paneles no los tienen. Si los quieres esta noche, son otra tarea M y lo digo en la parada A.
6. **Textos:** los del §8 tal cual. Donde el dibujo y el §8 difieren (*Epoch trace* / *Epochs*, *EEG counted in* / *EEG usable in*), gana el §8, como dice `design-system.md`.

## Orden y dependencias

```
T1 interruptor + B1 (backend) ──▶ T2 disposición ──▶ T3 textos A ──▶ Parada A
                                                                        │
                              T4 z por ventana (backend) ──▶ T5 página sin decisión ──▶ Parada B ──▶ T6 integración
N1, N2 y N3 no dependen de nada de arriba.
```

## Tareas

### T0 · Plan en `tasks/` y `git status` limpio · XS
- **Hecho cuando:** plan anterior en `tasks/archive/`, este en `tasks/plan.md`, commit `docs(tasks)` con el mensaje visto por Sebas, `git status` limpio. **Después del export de P08**, no antes.

### T1 · Interruptor de la disposición y B1 en el backend · S
Rama `feature/monitor-layout-tr` en un worktree. Tests primero, en rojo.
- **Archivos:** `backend/app/config.py`, `backend/app/api/routes/research.py`, `backend/app/schemas/research.py`, un test nuevo.
- **Hecho cuando:**
  - con el interruptor apagado, el JSON de `/live` de una sesión real (`6ce09c14`) es igual al de antes, clave por clave, salvo `layout: null`;
  - B1 da cada fila de la tabla del §8.7: *EEG arriving*, *EEG OK* antes de S6 aunque todo sea rojo, OK con ≤ 8 de 24, Check con ≥ 12, de 9 a 11 se queda como estaba (en los dos sentidos), *Counting from S6*, *No EEG for n s* con ≥ 5 s sin muestras; los grises no cuentan;
  - pytest completo sin fallos nuevos (hoy 602 pasan y 4 se saltan).

### T2 · La disposición en la página · M
- **Archivos:** `LiveMonitor.tsx`, `IndicesWindow.tsx`, `SessionIndices.tsx` (leyenda), `LiveMonitor.test.tsx`, `monitor-layout.spec.ts`.
- **Hecho cuando:**
  - con `layout` nulo, los tests de Vitest y el e2e de hoy pasan sin tocarlos;
  - con la disposición: Sync dentro de System y sin panel propio; la regla de color en la *i* (se abre con ratón y con teclado); B1 y B2 en su sitio y ocultos sin sesión; la cuenta bajo el eje; la leyenda en una fila;
  - e2e a 1440 × 900 con TR encendido: **Events enseña al menos 9 líneas**, nada hace scroll, y *Live indices* acaba en el mismo píxel en S5, S7 y S8.

### T3 · Textos A (A1, A2, A3, A5) · S
- **Archivos:** los mismos de T2, y `research.py` con su esquema para `dense` y `dense_applies` de cada decisión.
- **Hecho cuando:** las siete frases de A3 salen de su caso (test con los siete, incluidos los dos de UNAVAILABLE y `dense` con `dense_applies` falso → no dice *many task sounds*); los ejes dicen *Index (log scale)*, *vs this person's S6* o *vs this person's S4, eyes open*; cada *i* tiene su nombre accesible *About …*.

### Parada A · capturas de D-F6-344
- Vitest, `tsc` y e2e en verde; capturas en claro y oscuro de S3, S5, S6, S7 y S8 en `Claude outputs/`, para Sebas y Diseño web.
- La auditoría de las 5 señales de la skill del portal, con su tabla.
- **Si a esta hora no da tiempo para D-F6-345, se integra solo D-F6-344 (T6) y D-F6-345 pasa a mañana.** Lo decide Sebas aquí.

### T4 · La z por ventana en la API, sin decisión · M
- **Archivos:** `config.py`, `research.py`, esquema, un test nuevo.
- **Hecho cuando:**
  - en una sesión `BEHAVIOR_ADAPTIVE` y una `STATIC` con XDF ya exportadas (P06 V2 `5306c13b`, P03 V2 `6ce09c14`), la z de cada ventana coincide a 3 decimales con la de `replay --rule ica` de su export;
  - en `MULTIMODAL_ADAPTIVE` el JSON no cambia;
  - con el interruptor apagado, o con `MONITOR_LAYOUT_TR` apagado, el JSON no cambia;
  - un test comprueba que el endpoint no escribe (mismas filas antes y después).

### T5 · La página sin decisión del EEG · M
- **Archivos:** `IndicesWindow.tsx`, `LiveMonitor.tsx`, sus tests, `monitor-layout.spec.ts`.
- **Hecho cuando:**
  - en S7 de las dos condiciones no existen en el DOM la zona, la línea de −1,5, los puntos, la palabra de banda ni la cuenta; sí la línea de z 0 y la z de la ventana;
  - una época POOR se pinta con el rojo de siempre (`--color-quality-error`);
  - la línea fija sale de S1 a S9 con su *i* y su nombre accesible; la leyenda tiene tres entradas;
  - `STATIC` enseña sus dos textos y ninguna decisión; `BEHAVIOR_ADAPTIVE`, sus decisiones sin efecto del EEG;
  - en `MULTIMODAL_ADAPTIVE` todo queda como en la parada A.

### Parada B · capturas de D-F6-345
- Capturas `behaviorS7` y `staticS7` y una fuera de S7, en claro y oscuro, junto a las del dibujo.
- //review del diff entero con un revisor aparte.

### T6 · Integración · sin sesión en curso
1. Ninguna sesión ni grabador abierto. 2. `pg_dump` en `Respaldos_DB\`. 3. Mensajes vistos y unión en `phase/4-eeg-aura` (un commit por cambio; nada en `main`). 4. pytest completo en el contenedor. 5. Vitest, `tsc`, `dist`. 6. `docker compose up -d --force-recreate backend`. 7. `printenv`: los cuatro de siempre en `true`, `EEG_LIVE_RULE=ica`, y **los dos nuevos sin definir**. 8. `/monitor` con una sesión real: igual que hoy. 9. `git status` limpio; `graphify update .`.
- **Hecho cuando:** los nueve pasos están en el borrador con su hora. Los interruptores se quedan apagados; se encienden con número.

### Esta noche, además (no dependen de lo anterior)

- **N1 · los 4 e2e (duda 9) · S.** Primero, solo mirar: correrlos en `8dc9846` (worktree) para saber si ya fallaban antes de anoche. Si comparan con datos de la base que cambiaron con las visitas, se arregla el test, no la página. **Hecho cuando:** causa escrita en el borrador y los 63 e2e en verde, o la propuesta de arreglo si toca código de pantalla.
- **N2 · revisión aparte del diff del estado de `autorun` (`887ac1a`, `a21e19d`) · S.** Un revisor que no lo escribió. **Hecho cuando:** hallazgos en el borrador, clasificados; los textos de UI/UX (§9) puestos si el §9 llega al espejo (D-F6-348 (3)); nada se enciende.
- **N3 · lista de cambios de la spec por la regla nueva · XS.** D-F6-147 (2) y D-F6-317 (4) solo aplican con el respaldo (2); el bloque `eeg` lleva `sounds_per_s`, `dense` y `dense_applies`; un `replay` de una sesión anterior da la regla nueva. Borrador en `Claude outputs/`, para PM.

## Riesgos

| Riesgo | Efecto | Qué se hace |
| --- | --- | --- |
| La noche no alcanza para las dos decisiones (son 3 tareas M y 2 S, más N1–N3) | Medio | Parada A: D-F6-344 se integra sola y D-F6-345 pasa al mié 2 por la noche. N1–N3 van primero si P08 acaba tarde, porque son cortas |
| Con los interruptores apagados algo cambia en el monitor del piloto | Alto | El JSON apagado se compara clave por clave con el de hoy (T1, T4) y los tests y el e2e actuales pasan sin tocarlos (T2). El mié 2 hay visita a las 10:00: si T6 no está limpio a las 00:30, no se integra |
| La z por ventana de la API no coincide con `replay` | Medio | T4 la compara con dos exports reales. Si no coincide, D-F6-345 no se integra y lo digo |
| B1 da *Check* de más o de menos | Bajo | Umbrales provisionales de EEG (D-F6-323 (2)); se revisan al final del piloto. Apagado hasta su número |
| El §8.10 que me falta trae un texto distinto | Bajo | La frase fija está en D-F6-345 (1) y en `design-system.md`; solo falta la ayuda de la *i* (duda 11) |
| Las medidas no salen como el dibujo a 1440 × 900 | Medio | El e2e mide líneas de Events y scroll; las capturas van a Diseño web antes de encender |

## Respuestas de Sebas (D-F6-351 (1))

(a) Dos interruptores, los dos apagados al integrar. (b) Los carriles de decisiones y el detalle de Events no entran esta noche. (c) Si solo cabe una, primero D-F6-344. (d) El plan entra al repo después de P08. **Textos:** hasta que UI/UX copie el §8.10 y el §9 al espejo (antes de las 18:00, D-F6-351 (2)), la frase fija de D-F6-345 (1) y los textos provisionales del §9.

## Notas de Diseño web (D-F6-352 (2))

- **(a) T5:** los textos de `STATIC` son los de UI/UX (§8.10.1), no los del dibujo. Si el §8.10 no está en el espejo al construir, van los del dibujo marcados como provisionales y lo digo en la parada B.
- **(b) T5:** la lectura de la ventana va como el §8.10, *After trial n: z …*; con *not enough clean EEG*, la cifra en gris. Test de los dos casos.
- **(c) Paradas A y B:** además de 1440 × 900, una captura a 1920 × 1080.
- **(d) Parada A:** una captura con las trazas apagadas.
- **(e) T3:** el texto corto de la línea de la ICA (§7.6, *ICA {hh:mm:ss}, r {0.83}* / *No ICA, {hh:mm:ss}*) entra si no agranda el trabajo; si no, después del piloto, y lo digo en la parada A.

## Preguntas que hice (respondidas arriba)

1. **¿Dos interruptores o uno?** Recomiendo dos (decisión 1).
2. **¿Los carriles de decisiones y el detalle de Events del dibujo entran esta noche?** Recomiendo que no (decisión 5).
3. **Si solo cabe una, ¿primero D-F6-344?** Recomiendo sí: D-F6-345 se dibuja encima de ella.
4. **¿El commit `docs(tasks)` del plan antes de P02?** Cambia el código de la visita de `ef93a0e` a un commit de solo documentación; lo declaro en el registro. Si prefieres no mover nada antes de P02, el plan se queda aquí hasta después de P08.

## Casillas

- [x] T0 · plan en `tasks/`, commit `docs(tasks)`, `git status` limpio
- [x] T1 · `MONITOR_LAYOUT_TR` y B1 en el backend, con sus tests
- [x] T2 · disposición en la página; Events ≥ 9 líneas a 1440 × 900 con TR
- [x] T3 · textos A1, A2, A3 y A5
- [x] Parada A · capturas de D-F6-344 y auditoría; decisión de seguir con D-F6-345
- [x] T4 · `MONITOR_INDICES_NO_EEG` y la z por ventana, igual que `replay`
- [x] T5 · página sin decisión del EEG en `BEHAVIOR_ADAPTIVE` y `STATIC`, POOR en rojo
- [x] Parada B · capturas de D-F6-345 y //review
- [x] T6 · integración con los dos interruptores apagados
- [x] N1 · los 4 e2e (duda 9)
- [x] N2 · revisión aparte del diff del estado de `autorun`
- [x] N3 · lista de cambios de la spec para PM (viene del plan de la regla densa)
