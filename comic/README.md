# Delivery Number 47

**A short comic in English — six panels.** A rain-soaked delivery robot, a cold pizza,
and a kitten who was not on the route.

| Archivo | Qué es |
|---|---|
| `Delivery-Number-47.png` | La página del cómic completa (1600 × 1990 px) — la principal |
| `Delivery-Number-47.pdf` | La misma página en PDF, lista para imprimir (carta/A4) |
| `Delivery-Number-47.jpg` | Versión ligera para compartir por chat |
| `panels/p*.png` | Arte original de cada panel (1536 × 1024) |
| `build_comic.py` | Script que arma la página (globos, cartelas, rótulos, tipografía) |

---

## Transcript (English)

**PAGE TITLE — DELIVERY NUMBER 47** · *Rain City, one minute before midnight.*

1. Caption: **RAIN CITY. 11:58 PM.**
   BEEP: “Order 47. Two blocks. Easy.”
2. BEEP: “—unless the route has kittens in it.”
   Caption: **IT DID.**
3. BEEP: “That's a wet box. That's a cold kitten. That's… a problem.”
   KITTEN: “mew.”
4. SFX: **FWOOOSH!**
   BEEP: “Cargo secured. Cargo is purring.”
5. MAN: “You're late.”
   BEEP: “Pizza's cold. Passenger's warm.”
6. Caption: **Order 47, delivered cold.** · **RATED: ★★★★★**
   BEEP: “Next delivery: a bed.”

**THE END**

---

## Notas de producción

* Los seis paneles se generaron como ilustración original (tinta negra, paleta teal/naranja/crema,
  tramado de semitono) y luego se compusieron en una sola página de cómic.
* Todo el texto —globos, cartelas amarillas, el rótulo `FWOOOSH!`— se dibuja por código con PIL,
  así que se puede reescribir el guion cambiando las cadenas en `build_comic.py` y volviendo a correr:

  ```bash
  python3 comic/build_comic.py
  ```
