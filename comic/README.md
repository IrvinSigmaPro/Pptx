# Delivery Number 47

**A short comic in English — six panels.** A rain-soaked delivery robot, a cold pizza,
and a kitten who was not on the route.

> Edición **risográfica**: tinta negra de grosor irregular, tres tintas planas (teal, naranja quemado,
> crema), papel con grano, registro ligeramente corrido y bordes/globos dibujados a mano.
> Nada de brillos ni render 3D.

| Archivo | Qué es |
|---|---|
| `Delivery-Number-47.png` | La página del cómic completa (1600 × 2000 px) — la principal |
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

* Los seis paneles son ilustración original en estilo fanzine/risografía: línea de pluma y pincel
  irregular, tres tintas planas, tramado a mano, manchas de tinta y grano de papel.
* La página se arma por código: bordes temblorosos, globos con contorno dibujado y texto con
  una inclinación leve, para que no se sienta tipografía perfecta.
* Todo el texto —globos, cartelas amarillas, el rótulo `FWOOOSH!`— se dibuja por código con PIL,
  así que se puede reescribir el guion cambiando las cadenas en `build_comic.py` y volviendo a correr:

  ```bash
  python3 comic/build_comic.py
  ```
