"""Replace only the text in the supplied three-page PDF template.

All page dimensions, backgrounds, photos, colors, shapes, and layout are retained
from Restauracion_Rios_Compilado.pdf. Run with PyMuPDF installed.
"""
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / 'Restauracion_Rios_Compilado.pdf'
OUTPUT = ROOT / 'Demanda_Energetica_Refrigeracion_Compilado.pdf'
FONT_REG = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def rgb(color_int):
    return tuple(((color_int >> shift) & 255) / 255 for shift in (16, 8, 0))


def collect_lines(page):
    """Capture line geometry/style before text is removed."""
    lines=[]
    for block in page.get_text('dict')['blocks']:
        if 'lines' not in block:
            continue
        for line in block['lines']:
            spans=[s for s in line['spans'] if s['text'].strip()]
            if not spans:
                continue
            rect=fitz.Rect(line['bbox'])
            first=spans[0]
            lines.append({
                'text': ''.join(s['text'] for s in spans).strip(),
                'spans': spans,
                'rect': rect,
                'x': min(s['bbox'][0] for s in spans),
                'y': rect.y0,
                'baseline': first['origin'][1],
                'size': first['size'],
                'font': first['font'],
                'color': rgb(first['color']),
                'page': page,
            })
    return sorted(lines,key=lambda l:(round(l['y'],2),round(l['x'],2)))


def remove_all_text_keep_template(doc, page_lines):
    """Delete text only; leave the original vector art and images untouched."""
    for page, lines in zip(doc, page_lines):
        for line in lines:
            for span in line['spans']:
                rect=fitz.Rect(span['bbox'])
                page.add_redact_annot(rect, fill=None, cross_out=False)
        # Old clickable links point to river references; remove them with the old copy.
        for link in page.get_links():
            page.delete_link(link)
        page.apply_redactions(images=0, graphics=0, text=0)


def font_spec(line):
    name=line['font']
    if name.startswith('DejaVuSans-Bold'):
        return 'DVB', FONT_BOLD, fitz.Font(fontfile=FONT_BOLD)
    if name.startswith('DejaVuSans'):
        return 'DV', FONT_REG, fitz.Font(fontfile=FONT_REG)
    if 'Bold' in name:
        return 'hebo', None, fitz.Font('hebo')
    return 'helv', None, fitz.Font('helv')


def put_line(line, text, align='left', color=None, fontsize=None, max_width=None):
    """Draw replacement at the template's baseline, using its original style."""
    if not text:
        return
    page=line['page']
    alias,fontfile,font=font_spec(line)
    size=fontsize if fontsize is not None else line['size']
    col=color if color is not None else line['color']
    page.insert_font(fontname=alias, fontfile=fontfile) if fontfile else None
    tw=font.text_length(text, fontsize=size)
    if max_width is not None and tw > max_width + 0.5:
        raise ValueError(f'Text is too wide ({tw:.1f}>{max_width:.1f}): {text}')
    if align=='center':
        x=(line['rect'].x0+line['rect'].x1-tw)/2
    else:
        x=line['x']
    page.insert_text((x,line['baseline']),text,fontname=alias,fontsize=size,color=col,overlay=True)


def by_region(lines, x, y0, y1, tol=1.0):
    return [l for l in lines if abs(l['x']-x)<tol and y0-0.8 <= l['y'] <= y1+0.8]


def replace_region(lines, x, y0, y1, new_lines, max_width, tol=1.0, center=False):
    found=by_region(lines,x,y0,y1,tol)
    if len(found)!=len(new_lines):
        raise ValueError(f'Region x={x}, y={y0}:{y1}: expected {len(new_lines)} lines; found {len(found)}')
    for old,new in zip(found,new_lines):
        put_line(old,new,'center' if center else 'left',max_width=max_width)


def replace_exact(lines, mapping, center_texts=()):
    for line in lines:
        new=mapping.get(line['text'],line['text'])
        if new != line['text'] or line['text'] in mapping:
            put_line(line,new,'center' if line['text'] in center_texts else 'left')


def page1_text(lines):
    # Original fishbone slide: retain every branch and text position.
    changes={
        'DETERIORO AMBIENTAL EN RÍOS Y ARROYOS LOCALES':'AUMENTO DE LA DEMANDA ENERGÉTICA',
        'CONTAMINACIÓN Y ESCASEZ DE AGUA':'PARA LA REFRIGERACIÓN',
        'AGUAS RESIDUALES':'MÁS DÍAS DE CALOR',
        'Drenajes domésticos y talleres descargan sin':'Olas de calor más largas',
        'tratamiento':'aumentan el uso de equipos',
        'Escasez de agua limpia para consumo y':'Más horas de aire acondicionado',
        'agricultura; malos olores y enfermedades':'elevan la demanda en horas pico',
        'gastrointestinales o de piel':'y el consumo eléctrico',
        'BASURA Y PLÁSTICOS':'MÁS EQUIPOS',
        'Residuos en calles, barrancas y riberas;':'Más hogares y comercios',
        'plásticos en los cauces':'usan refrigeración',
        'Taponamientos, inundaciones, microplásticos':'Crece la demanda eléctrica',
        'y muerte de fauna acuática':'durante los días cálidos',
        'TALA Y ACTIVIDAD RURAL':'EDIFICIOS CALUROSOS',
        'Tala ribereña, fertilizantes, pesticidas y':'Poca sombra, techos expuestos',
        'sobrepastoreo':'y aislamiento deficiente',
        'Escurrimiento tóxico, erosión, azolve, menor':'El calor entra y permanece;',
        'infiltración y pérdida de fertilidad':'los equipos trabajan más',
        'SANEAMIENTO':'EQUIPOS EFICIENTES',
        'Instalar filtros domésticos y plantas':'Elegir equipos del tamaño',
        'comunitarias para tratar aguas grises y':'adecuado, limpiar filtros',
        'negras antes de descargar.':'y dar mantenimiento.',
        'CONTENEDORES Y LIMPIEZA':'DISEÑO PASIVO',
        'Colocar contenedores en sitios críticos,':'Sombrear techos y ventanas;',
        'sancionar tiraderos clandestinos y':'aislar y usar superficies',
        'organizar jornadas periódicas.':'reflectantes.',
        'REFORESTACIÓN RIBEREÑA':'CONTROL DE DEMANDA',
        'Sembrar árboles nativos, limitar':'Programar equipos fuera',
        'agroquímicos y controlar el pastoreo para':'de horas pico y aprovechar',
        'proteger el suelo y recargar acuíferos.':'energía de menor emisión.',
        'PROBLEMA':'EFECTO',
        'CONTAMINACIÓN':'MÁS CONSUMO',
        'Y ESCASEZ DE AGUA':'Y PICOS DE DEMANDA',
    }
    centered=set(changes.keys()) | {'CAUSA','EFECTO','SOLUCIÓN 1','SOLUCIÓN 2','SOLUCIÓN 3','SANEAMIENTO','CONTENEDORES Y LIMPIEZA','REFORESTACIÓN RIBEREÑA'}
    # All branch labels and captions in this template are center aligned.
    for line in lines:
        text=changes.get(line['text'],line['text'])
        put_line(line,text,'center')


def page2_text(lines):
    # Poster text is replaced line by line in the template's existing text boxes.
    headings={
        'RÍOS Y ARROYOS LOCALES':'ENERGÍA Y REFRIGERACIÓN',
        'TECNOLOGÍA PARA':'AUMENTA LA DEMANDA',
        'RESTAURAR LOS RÍOS':'ENERGÉTICA PARA ENFRIAR',
        'AGUA LIMPIA · PROTECCIÓN AMBIENTAL':'EFICIENCIA · ENERGÍA LIMPIA',
        'PROBLEMA LOCAL':'RETO ENERGÉTICO',
        'CAUSAS':'CAUSAS',
        'EFECTOS':'EFECTOS',
        'TECNOLOGÍA ÚTIL':'TECNOLOGÍA ÚTIL',
        'NORMATIVA VIGENTE':'NORMATIVA VIGENTE',
        'TRES SOLUCIONES':'TRES SOLUCIONES',
        'FUENTES CONSULTADAS':'FUENTES CONSULTADAS',
        'INDICADORES PARA MEDIR LA RECUPERACIÓN':'INDICADORES DE ENERGÍA Y CONFORT',
        'pH / T':'kWh',
        'OD / TURB.':'kW PICO',
        'DQO / COT':'°C INT.',
    }
    center_keys=set(headings)
    replace_exact(lines,headings,center_keys)

    replace_region(lines,96.0,205,329,[
        'Las olas de calor y los días muy cálidos',
        'extienden el uso del aire acondicionado.',
        'Urbanización y mayor acceso a equipos',
        'aumentan la refrigeración en hogares y',
        'comercios, hospitales y centros de datos.',
        'En las horas de más calor, muchos aparatos',
        'funcionan simultáneamente y elevan el pico',
        'de demanda eléctrica. El consumo también',
        'depende del aislamiento, la sombra, el',
        'tamaño y la eficiencia de cada equipo, y',
        'de los hábitos de uso. Enfriar es importante',
        'para la salud y el trabajo; el reto es hacerlo',
        'con menos electricidad y sin sobrecargar',
        'la red en las tardes más calurosas.',
    ],163)
    replace_region(lines,288.0,205,274,[
        'Más días cálidos, más hogares y comercios',
        'con refrigeración; edificios con poca sombra,',
        'aislamiento insuficiente y aparatos',
        'ineficientes elevan la necesidad. La',
        'refrigeración de alimentos, medicinas y',
        'centros de datos añade carga. El mal',
        'mantenimiento y controles incorrectos',
        'prolongan el funcionamiento.',
    ],163)
    replace_region(lines,288.0,333,402,[
        'Suben el consumo, las facturas y la',
        'demanda máxima. Las emisiones dependen',
        'de las fuentes de electricidad usadas.',
        'El calor expulsado puede agravar el',
        'ambiente urbano; las fugas de refrigerante',
        'tienen impacto climático directo. La red',
        'necesita capacidad para responder a picos',
        'concentrados en las tardes calurosas.',
    ],163)
    replace_region(lines,96.0,406,519,[
        '1. Elegir: equipo eficiente y del tamaño',
        'adecuado al espacio que se va a enfriar.',
        '2. Mantener: limpiar filtros y serpentines;',
        'revisar instalación y detectar fugas.',
        '3. Reducir calor: sombra exterior,',
        'aislamiento y techos reflectantes.',
        'La ventilación natural ayuda cuando',
        'el aire exterior está más fresco y seguro.',
        'Ajustar el termostato a un nivel cómodo',
        'evita enfriar más de lo necesario.',
        'En edificios grandes, sensores y controles',
        'pueden coordinar horarios y zonas.',
        'Medir el consumo permite verificar cambios.',
    ],163)
    replace_region(lines,288.0,461,562,[
        'En México, la NOM-023-ENER-2018 fija',
        'requisitos de eficiencia para ciertos',
        'acondicionadores de aire tipo dividido.',
        'La etiqueta ayuda a comparar modelos.',
        'Una instalación y capacidad correctas',
        'evitan consumos innecesarios; otros equipos',
        'aplican normas diferentes. El manejo de',
        'refrigerantes debe cumplir reglas vigentes:',
        'prevenir fugas, recuperar el gas durante',
        'reparación o retiro y acudir a personal',
        'calificado. Verifica el alcance aplicable',
        'a cada equipo.',
    ],163)
    replace_region(lines,96.0,589,691,[
        '1. Eficiencia: compara el consumo y',
        'elige un equipo apropiado al espacio.',
        '2. Diseño: sombrea, aísla y reduce',
        'el calor que entra a las habitaciones.',
        '3. Control: programa horarios y evita',
        'el uso simultáneo cuando no se necesita.',
        'Desplazar tareas flexibles fuera del',
        'pico puede aliviar la demanda.',
        'La energía renovable y una red más',
        'limpia reducen las emisiones asociadas.',
        'Mantén un nivel de confort adecuado:',
        'cada espacio requiere horarios propios.',
    ],163)

    # Two-line captions under each indicator circle.
    replace_region(lines,108.2,838,840,['Energía eléctrica usada'],100,center=True)
    replace_region(lines,124.2,844,846,['en el periodo medido.'],100,center=True)
    replace_region(lines,225.3,838,840,['Potencia máxima en'],104,center=True)
    replace_region(lines,260.0,844,846,['la hora de mayor uso.'],104,center=True)
    replace_region(lines,340.4,838,840,['Temperatura interior'],107,center=True)
    replace_region(lines,386.5,844,846,['y confort térmico.'],107,center=True)
    # Compact sources in the poster footer; preserve existing photo credits.
    replace_region(lines,143.1,940,948,[
        'IEA (2018), The Future of Cooling; UNEP (2023), Global Cooling Watch.'
    ],270,center=True)
    replace_region(lines,207.5,946,954,[
        'México: NOM-023-ENER-2018, eficiencia energética de equipos.'
    ],230,center=True)
    # Keep the original image acknowledgements as those template images remain unchanged.
    replace_region(lines,170.7,952,960,[
        'Foto de río contaminado: Collab Media / Pexels; río restaurado: WA Ecology / Port of Tacoma.'
    ],260,center=True)


def page3_text(lines):
    # The essay retains the exact original letter-page layout and typographic hierarchy.
    line_sets=[
        # Header title (two fixed title lines).
        (38.0,52,95,['Enfriar más, consumir menos:','el reto energético de la refrigeración'],536),
        # Four-line summary.
        (53.0,154,190,[
            'El aumento de la demanda energética para refrigeración se relaciona con más días cálidos y urbanización.',
            'El uso simultáneo de aire acondicionado eleva el consumo y la demanda máxima en horas de calor.',
            'La eficiencia, el diseño del edificio y la generación eléctrica determinan parte del impacto.',
            'Diseñar mejor y usar equipos eficientes ayuda a mantener confort con menos energía.',
        ],402),
        # Left column section one: replace its heading and body separately, preserving the existing marker.
        (42.0,219,329,[
            'Las olas de calor y los días cálidos más largos',
            'prolongan el uso del aire acondicionado. El',
            'crecimiento urbano, el acceso a equipos y la',
            'necesidad de refrigerar alimentos, medicinas',
            'y espacios de trabajo también elevan la demanda.',
            'El consumo depende del clima, del diseño del',
            'edificio, la eficiencia del equipo y los hábitos.',
            'En días de más calor, muchos aparatos funcionan',
            'al mismo tiempo y la red debe cubrir un pico de',
            'potencia además del consumo de todo el día.',
        ],255),
        # Left column section two body, with a separate heading line.
        (42.0,348,435,[
            'El pico aparece cuando la refrigeración se',
            'concentra en horas de calor. Si la red requiere',
            'generación de respaldo, las emisiones pueden',
            'aumentar según las fuentes utilizadas. El costo',
            'del servicio también puede subir. La demanda',
            'se reduce con equipos eficientes, sombra y',
            'aislamiento térmico, buen mantenimiento y',
            'controles que eviten enfriar más de lo necesario.',
        ],255),
        # Continuation on the left, same paragraph frame and line positions.
        (42.0,439,583,[
            'Además del consumo eléctrico, estos equipos',
            'contienen refrigerantes. Una fuga puede liberar',
            'gases de alto impacto climático. La instalación',
            'correcta, el mantenimiento y la recuperación',
            'del refrigerante al retirar el aparato ayudan a',
            'evitar emisiones. En México, la NOM-023-ENER-',
            '2018 establece requisitos de eficiencia para',
            'ciertos acondicionadores tipo dividido. Revisar',
            'etiqueta, capacidad e instalación permite',
            'comparar modelos. Las reglas aplicables varían',
            'según el equipo; consulta la norma oficial',
            'vigente antes de elegir o instalarlo.',
            'Una mejor elección reduce el gasto cotidiano.'
        ],255),
        # Right column section body, with a separate heading line.
        (314.5,219,340,[
            'Combinar medidas ayuda más que depender',
            'de una sola tecnología. Aleros, cortinas,',
            'árboles, aislamiento y techos reflectantes',
            'reducen el calor que entra. Los equipos',
            'eficientes deben dimensionarse al espacio',
            'y recibir mantenimiento; filtros limpios y',
            'serpentines sin suciedad facilitan el flujo',
            'de aire. La ventilación natural sirve si el',
            'exterior está más fresco y el aire es seguro.',
            'En comercios, controles pueden ajustar',
            'horarios al uso real del edificio.',
        ],255),
        # Heading above the existing three-step diagram.
        (321.5,345,356,['Tres pasos para reducir el pico'],249),
        # Right column section body, with separate heading line.
        (314.5,427,514,[
            'con los gases del equipo. Revisiones por',
            'personal capacitado, detección de fugas',
            'y recuperación del refrigerante al retirar',
            'el aparato reducen emisiones directas.',
            'Evita desechar equipos sin manejo seguro',
            'del circuito. Una instalación correcta',
            'protege el rendimiento y el ambiente.',
            'y previene pérdidas de refrigerante.'
        ],255),
        # Conclusion body, with separate heading line.
        (314.5,532,610,[
            'El acceso al enfriamiento protege la salud',
            'y la productividad, pero su demanda crecerá',
            'con el calor. Edificios que evitan ganar',
            'temperatura, aparatos eficientes, gestión',
            'responsable de refrigerantes y redes más',
            'limpias permiten ampliar el confort con',
            'menos energía y menor impacto climático.',
        ],255),
        # Four compact reference lines.
        (42.0,697,726,[
            'International Energy Agency (2018): The Future of Cooling · iea.org/reports/the-future-of-cooling',
            'UNEP (2023): Global Cooling Watch · unep.org/resources/global-cooling-watch-2023',
            'Diario Oficial de la Federación: NOM-023-ENER-2018, eficiencia energética de acondicionadores tipo dividido.',
            'Fuentes sobre eficiencia, demanda eléctrica y refrigeración sostenible.',
        ],528),
    ]
    used=set()
    for x,y0,y1,replacements,max_width in line_sets:
        candidates=by_region(lines,x,y0,y1,tol=1.2)
        if len(candidates)!=len(replacements):
            raise ValueError(f'Essay region x={x}, y={y0}:{y1}: expected {len(replacements)} lines; found {len(candidates)}')
        for old,new in zip(candidates,replacements):
            put_line(old,new,'left',max_width=max_width)
            used.add(id(old))

    # The original column headings occupy separate x-coordinates from body copy.
    heading_replacements={
        (49.0,205):'¿Por qué crece la demanda?',
        (49.0,334):'¿Qué implica para la energía?',
        (321.5,205):'¿Cómo enfriar mejor?',
        (321.5,413):'Refrigerantes y cuidado',
        (321.5,519):'Conclusión',
    }
    for line in lines:
        for (x,y),text in heading_replacements.items():
            if abs(line['x']-x)<1.2 and abs(line['y']-y)<1.2:
                put_line(line,text,'left',max_width=248)
                used.add(id(line))
                break


    # Fixed labels outside the paragraph regions.
    exact={
        'DIVULGACIÓN CIENTÍFICA':'DIVULGACIÓN CIENTÍFICA',
        'Elaboración: 16 de diciembre de 2026  |  Autor(a): __________________':'Elaboración: 16 de diciembre de 2026  |  Autor(a): __________________',
        'ABSTRACT / RESUMEN':'RESUMEN',
        'Esquema de intervención':'',
        'DESCARGA':'AISLAR', 'identificar':'bloquear calor',
        'TRATAMIENTO':'AJUSTAR', 'retener y depurar':'usar eficiente',
        'MUESTREO':'PROGRAMAR', 'comprobar':'evitar el pico',
        'DOS LECTURAS DE DIVULGACIÓN + FUENTES OFICIALES':'FUENTES DE DIVULGACIÓN + NORMATIVA',
        'Artículo de divulgación escolar · Enfoque: ríos y arroyos locales':'Divulgación científica escolar · Energía y refrigeración',
    }
    center=set(['DESCARGA','identificar','TRATAMIENTO','retener y depurar','MUESTREO','comprobar'])
    # Exclude lines already placed as paragraph content; map remaining lines by exact old copy.
    for line in lines:
        if id(line) in used:
            continue
        new=exact.get(line['text'],line['text'])
        if new != line['text'] or line['text'] in exact:
            align='center' if line['text'] in center else 'left'
            put_line(line,new,align)


def add_source_links(page):
    # The source lines in the essay page are the only new clickable URLs.
    page.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(42,697,570,704),'uri':'https://www.iea.org/reports/the-future-of-cooling'})
    page.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(42,704,570,711),'uri':'https://www.unep.org/resources/global-cooling-watch-2023'})


def build():
    if not TEMPLATE.exists():
        raise FileNotFoundError(f'Original template PDF not found: {TEMPLATE}')
    doc=fitz.open(TEMPLATE)
    if len(doc)!=3:
        raise ValueError(f'Expected the supplied 3-page template; got {len(doc)} pages')
    original=[collect_lines(p) for p in doc]
    remove_all_text_keep_template(doc,original)
    page1_text(original[0])
    page2_text(original[1])
    page3_text(original[2])
    add_source_links(doc[2])
    doc.set_metadata({'title':'Aumento de la demanda energética para la refrigeración',
                      'author':'Divulgación científica escolar'})
    doc.set_toc([
        [1,'Diagrama de pez: demanda energética para refrigeración',1],
        [1,'Infografía: aumento de la demanda para refrigeración',2],
        [1,'Ensayo: enfriar más con menos energía',3],
    ])
    doc.save(OUTPUT,garbage=4,deflate=True)
    print(OUTPUT)

if __name__=='__main__':
    build()
