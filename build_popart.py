#!/usr/bin/env python3
"""PPTX en diseño pop-art. Mismo texto que la version FINAL, solo cambia el diseno.
Cada diapositiva es una imagen full-bleed; las notas del orador se conservan."""
from pptx import Presentation
from pptx.util import Inches

OUT = "Historieta_Ingles_III_POPART.pptx"
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
prs.core_properties.title = "The Smart Parking Problem - POP ART"

blank = prs.slide_layouts[6]

NOTES = {
 1: "ORAL: Hi, we are [names]. Our comic is 'The Smart Parking Problem'. Two weeks ago we had the school exhibition. My friends and I made a smart parking for Teacher Olazaran. Let's tell you what happened.",
 2: "ORAL: Two weeks ago, we had the school exhibition. My friends and I made a smart parking for Teacher Olazaran's project. We were very excited.",
 3: "ORAL: On the day of the exhibition, our project was not finished yet. First, we tried to finish it in the morning. We worked fast, but it was not enough.",
 4: "ORAL: Then, suddenly, we saw a problem. The screen did not turn on. We checked the cables and we saw an error in the wiring. The screen that showed the results was off.",
 5: "ORAL: After that, our teacher, Mr. Olazaran, came and told us to hurry. The exhibition started at 1 p.m. We felt very nervous because we had very little time.",
 6: "ORAL: Later, we hurried to finish, but when we fixed one fault, another one appeared. We fixed one, and then another one broke. But we worked together and we did not give up.",
 7: "ORAL: Finally, ten minutes before the exhibition, we finished the project and we presented it. It worked very well! We felt proud and happy. It was the best day!",
 8: "ORAL reflection: What happened was the screen did not turn on. It was important because we learned to work under pressure. I learned to stay calm and work together. At first I felt nervous, at the end I felt proud. Thank you!",
 9: "ORAL: In our first version we forgot connectors. With feedback from our teacher and classmates, we corrected them. This is our final version. Thank you!",
 10: "ORAL: This slide shows how our comic meets every part of the rubric: language, interaction, oral production, the comic itself and the reflection. Thank you!",
 11: "ORAL closing: These are the irregular verbs and connectors we used. Thank you for your attention!",
}

FILES = [
 ("_comic_popart/cover_popart.png", 1),
 ("_comic_popart/panel1_popart.png", 2),
 ("_comic_popart/panel2_popart.png", 3),
 ("_comic_popart/panel3_popart.png", 4),
 ("_comic_popart/panel4_popart.png", 5),
 ("_comic_popart/panel5_popart.png", 6),
 ("_comic_popart/panel6_popart.png", 7),
 ("_comic_popart/slide_reflection.png", 8),
 ("_comic_popart/slide_feedback.png", 9),
 ("_comic_popart/slide_rubric.png", 10),
 ("_comic_popart/slide_vocab.png", 11),
]

for path, n in FILES:
    s = prs.slides.add_slide(blank)
    s.shapes.add_picture(path, 0, 0, prs.slide_width, prs.slide_height)
    if n in NOTES:
        s.notes_slide.placeholders[1].text_frame.text = NOTES[n]

prs.save(OUT)
print(f"Guardado: {OUT} con {len(prs.slides)} diapositivas")
