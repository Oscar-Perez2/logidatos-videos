"""Catalog of the December videos: script segments, shots, on-screen labels and 3D model parameters.

Run `python3 tools/catalog.py` to (re)write videos/<id>/spec.json for every entry.
Label syntax: "P:TEXT" = pill at the top; "D:LABEL|VALUE" = green data box.
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
END = "Síguenos para ver qué animal sigue."


def quad(**k):
    return dict(type="quad", **k)


def biped(**k):
    return dict(type="biped", **k)


def bird(beak, **k):
    k.setdefault("ears", "none"); k.setdefault("nose", False); k.setdefault("snout_len", 0.0)
    parts = k.pop("parts", [])
    return dict(type="biped", parts=[dict(kind="beak", **beak)] + parts, **k)


def fish(**k):
    k.setdefault("ears", "none"); k.setdefault("nose", False)
    return dict(type="fish", **k)


def horn(x, y, z, size, tilt, pair=False, splay=0):
    return dict(kind="horn", pos=[x, y, z], size=size, tilt=tilt, pair=pair, splay=splay)


def blob(on, pos, scale, mat="skin", rot=(0, 0, 0)):
    return dict(kind="blob", on=on, pos=pos, scale=scale, mat=mat, rot=list(rot))


V = []


def video(id, title, env, creature, segs, caption):
    out = []
    for text, shot, label in segs:
        lab = None
        if label.startswith("P:"):
            lab = {"pill": label[2:]}
        elif label.startswith("D:"):
            a, b = label[2:].split("|")
            lab = {"data": [a, b]}
        out.append({"text": text, "shot": shot, "label": lab})
    V.append({"id": id, "title": title, "env": env, "creature": creature, "segments": out, "caption": caption})


# ------------------------------------------------------------------------------------------------ 1
video("megaterio", "Megaterio", "grass",
      quad(color=[0.45, 0.32, 0.2], fur=True, torso=[0.95, 1.35, 1.0], leg_len=0.85, leg_r=0.33, neck_len=0.35, neck_up=35,
           neck_r=0.45, head=[0.42, 0.5, 0.42], snout_len=0.35, snout_r=0.26, tail_len=1.1, tail_r=0.32, real_len=6),
      [("Este es el megaterio, un perezoso gigante que vivió en Sudamérica.", "walk", "P:MEGATERIO"),
       ("Medía hasta seis metros de largo y pesaba unas cuatro toneladas, como un elefante.", "size", "D:PESO|4 TONELADAS"),
       ("A diferencia de los perezosos actuales, no vivía en los árboles sino en el suelo.", "side", "P:VIVÍA EN EL SUELO"),
       ("Podía pararse en sus patas traseras para alcanzar las hojas más altas.", "roar", "P:SE PARABA EN 2 PATAS"),
       ("Tenía garras tan grandes que caminaba apoyando los costados de sus patas.", "body", "P:GARRAS GIGANTES"),
       ("Era herbívoro y comía hojas y ramas.", "eat", "P:HERBÍVORO"),
       ("Desapareció hace unos doce mil años, cuando ya convivía con los primeros humanos.", "sunset", "D:EXTINTO HACE|12.000 AÑOS"),
       ("¿Te imaginas un perezoso del tamaño de un elefante? " + END, "end", "P:¿TE LO IMAGINAS?")],
      "¿Un perezoso del tamaño de un elefante? 🦥 Así era el megaterio. #animales #prehistoria #curiosidades #megafauna")

video("rinoceronte-lanudo", "Rinoceronte lanudo", "snow",
      quad(color=[0.5, 0.36, 0.22], fur=True, torso=[0.9, 1.5, 0.85], leg_len=0.7, leg_r=0.3, neck_len=0.2, neck_up=10, neck_r=0.5,
           head=[0.45, 0.65, 0.45], snout_len=0.5, snout_r=0.32, tail_len=0.5, tail_r=0.1, tail_end="tuft", real_len=3.8,
           parts=[horn(0, -1.0, 0.25, 1.1, 30), horn(0, -0.55, 0.4, 0.45, 15), dict(kind="hump", y=-0.6)]),
      [("Este es el rinoceronte lanudo, un gigante de la Edad de Hielo.", "walk", "P:RINOCERONTE LANUDO"),
       ("Medía casi cuatro metros de largo y pesaba unas dos toneladas.", "size", "D:PESO|~2 TONELADAS"),
       ("Su cuerno delantero podía medir cerca de un metro, y era aplanado de los lados.", "head", "D:CUERNO|~1 METRO"),
       ("Se cree que lo movía de lado a lado para apartar la nieve y encontrar pasto.", "eat", "P:BARRÍA LA NIEVE"),
       ("Su pelaje grueso y su capa de grasa lo protegían del frío extremo.", "body", "P:PELAJE + GRASA"),
       ("Los humanos de la prehistoria lo pintaron en cuevas, como la de Chauvet en Francia.", "orbit", "P:PINTADO EN CUEVAS"),
       ("Se extinguió hace unos catorce mil años.", "sunset", "D:EXTINTO HACE|14.000 AÑOS"),
       ("¿Sabías que se han encontrado crías congeladas en Siberia? " + END, "end", "P:¿LO SABÍAS?")],
      "El rinoceronte lanudo barría la nieve con su cuerno ❄️ #animales #edaddehielo #curiosidades #prehistoria")

video("alce-irlandes", "Alce irlandés", "forest",
      quad(color=[0.55, 0.38, 0.22], belly=[0.75, 0.62, 0.45], fur=True, pcolor=[0.28, 0.18, 0.1], torso=[0.65, 1.3, 0.7],
           leg_len=1.3, leg_r=0.17, neck_len=0.9, neck_up=45, neck_r=0.28, head=[0.3, 0.45, 0.3], snout_len=0.45, snout_r=0.2,
           ears="pointy", tail_len=0.3, tail_r=0.1, real_len=3.1,
           parts=[dict(kind="antlers", size=1.2), dict(kind="mane", scale=[0.4, 0.45, 0.55])]),
      [("Este es el alce irlandés, uno de los ciervos más grandes que han existido.", "walk", "P:ALCE IRLANDÉS"),
       ("Sus astas podían medir más de tres metros y medio de punta a punta.", "head", "D:ASTAS|3,6 METROS"),
       ("Medía unos dos metros de alto hasta los hombros.", "size", "D:ALTURA|~2 METROS"),
       ("Cada año perdía sus astas y le crecían de nuevo, igual que a los ciervos actuales.", "body", "P:ASTAS NUEVAS CADA AÑO"),
       ("A pesar de su nombre, no era un alce y no vivía solo en Irlanda.", "side", "P:NI ALCE NI SOLO IRLANDÉS"),
       ("Comía hierbas, hojas y brotes.", "eat", "P:HERBÍVORO"),
       ("Los últimos vivieron en Siberia hace unos siete mil setecientos años.", "sunset", "D:EXTINTO HACE|7.700 AÑOS"),
       ("¿Te imaginas cargar eso en la cabeza? " + END, "end", "P:¿TE LO IMAGINAS?")],
      "Astas de más de 3 metros 🦌 El alce irlandés. #animales #curiosidades #prehistoria #ciervos")

video("megalodon", "Megalodón", "ocean",
      fish(color=[0.42, 0.47, 0.52], belly=[0.9, 0.9, 0.88], torso=[0.75, 2.0, 0.8], head=[0.62, 0.7, 0.62], snout_len=0.5,
           snout_r=0.4, snout_drop=0.1, eye=0.6, tail_len=1.6, tail_r=0.4, fins=0.9, real_len=15),
      [("Este es el megalodón, el tiburón más grande que ha existido.", "walk", "P:MEGALODÓN"),
       ("Podía medir más de quince metros, casi tres veces un tiburón blanco.", "size", "D:LARGO|+15 METROS"),
       ("Sus dientes eran del tamaño de una mano humana, de hasta dieciocho centímetros.", "head", "D:DIENTES|18 CM"),
       ("Cazaba ballenas y otros animales marinos grandes.", "eat", "P:CAZABA BALLENAS"),
       ("Como era un tiburón, su esqueleto era de cartílago, por eso casi solo encontramos sus dientes.", "body", "P:ESQUELETO DE CARTÍLAGO"),
       ("Vivió en casi todos los océanos del mundo.", "tail", "P:EN TODOS LOS OCÉANOS"),
       ("Se extinguió hace unos tres millones y medio de años.", "sunset", "D:EXTINTO HACE|3,6 M AÑOS"),
       ("¿Te meterías al mar con uno así? " + END, "end", "P:¿TE METERÍAS AL MAR?")],
      "El tiburón más grande de la historia 🦈 #megalodon #tiburones #curiosidades #oceano")

video("dodo", "Dodo", "jungle",
      bird(dict(len=0.7, r=0.2, hook=True, color=[0.75, 0.75, 0.4], down=15),
           color=[0.5, 0.52, 0.55], fur=True, pcolor=[0.9, 0.9, 0.85], torso=[0.75, 0.85, 0.75], pitch=-15, leg_len=0.45,
           leg_r=0.18, leg_color=[0.85, 0.7, 0.3], neck_len=0.3, neck_up=70, neck_r=0.3, head=[0.32, 0.4, 0.34],
           tail_len=0.3, tail_r=0.15, tail_end="feathers", wings=0.5, real_len=1.0),
      [("Este es el dodo, un ave que vivía solo en la isla Mauricio.", "walk", "P:DODO"),
       ("Medía casi un metro de alto y no podía volar.", "side", "D:ALTURA|~1 METRO"),
       ("Era pariente de las palomas, aunque pesaba mucho más.", "head", "P:PARIENTE DE LAS PALOMAS"),
       ("Como en su isla no tenía depredadores, no necesitaba huir ni volar.", "body", "P:SIN DEPREDADORES"),
       ("Comía frutos que caían al suelo.", "eat", "P:COMÍA FRUTOS"),
       ("Cuando llegaron los humanos con perros, cerdos y ratas, empezó a desaparecer.", "orbit", "P:LLEGARON LOS HUMANOS"),
       ("En menos de cien años se extinguió. Lo vieron por última vez en el siglo diecisiete.", "sunset", "D:EXTINTO EN|SIGLO XVII"),
       ("Hoy es un símbolo de las especies que perdimos. " + END, "end", "P:NO LO OLVIDEMOS")],
      "El dodo desapareció en menos de 100 años 🕊️ #dodo #extincion #animales #curiosidades")

video("moa", "Moa", "forest",
      bird(dict(len=0.4, r=0.1, color=[0.55, 0.5, 0.4], down=20),
           color=[0.45, 0.33, 0.22], fur=True, pcolor=[0.3, 0.22, 0.14], torso=[0.75, 0.95, 0.8], pitch=-10, leg_len=1.4,
           leg_r=0.2, leg_color=[0.5, 0.45, 0.35], neck_len=1.3, neck_up=70, neck_r=0.2, head=[0.22, 0.3, 0.22],
           tail_len=0.3, tail_r=0.15, tail_end="feathers", real_len=2.0),
      [("Este es el moa, un ave gigante de Nueva Zelanda.", "walk", "P:MOA"),
       ("Las especies más grandes alcanzaban unos tres metros y medio con el cuello estirado.", "size", "D:ALTURA|3,6 METROS"),
       ("Pesaba hasta unos doscientos treinta kilos.", "body", "D:PESO|~230 KG"),
       ("Lo más curioso es que no tenía alas, ni siquiera huesos de alas.", "side", "P:SIN ALAS"),
       ("Comía hojas, ramas y frutos.", "eat", "P:HERBÍVORO"),
       ("Su único depredador era el águila de Haast, la más grande que ha existido.", "head", "P:ÁGUILA DE HAAST"),
       ("Desapareció hace unos seiscientos años, poco después de la llegada de los humanos.", "sunset", "D:EXTINTO HACE|~600 AÑOS"),
       ("¿Te imaginas un ave más alta que una puerta? " + END, "end", "P:¿TE LO IMAGINAS?")],
      "Un ave de 3,6 metros y sin alas 😮 El moa. #animales #aves #curiosidades #nuevazelanda")

video("ave-del-terror", "Ave del terror", "savanna",
      bird(dict(len=0.75, r=0.28, hook=True, color=[0.8, 0.65, 0.3], down=25),
           color=[0.4, 0.36, 0.3], fur=True, pcolor=[0.25, 0.22, 0.18], torso=[0.6, 0.9, 0.7], pitch=-10, leg_len=1.3,
           leg_r=0.2, leg_color=[0.7, 0.6, 0.35], neck_len=0.8, neck_up=60, neck_r=0.25, head=[0.32, 0.45, 0.38],
           tail_len=0.5, tail_r=0.15, tail_end="feathers", wings=0.45, real_len=2.5),
      [("Conoce al ave del terror, un depredador gigante que no podía volar.", "walk", "P:AVE DEL TERROR"),
       ("Algunas especies medían hasta tres metros de alto.", "size", "D:ALTURA|~3 METROS"),
       ("Su enorme pico curvo funcionaba como un hacha.", "head", "P:PICO COMO HACHA"),
       ("Se cree que golpeaba a sus presas con el pico, como un martillo.", "roar", "P:GOLPES DE PICO"),
       ("Tenía patas largas y era un corredor muy rápido.", "side", "P:CORREDOR VELOZ"),
       ("Vivió en Sudamérica, y algunas especies llegaron a Norteamérica.", "orbit", "P:DE SUDAMÉRICA"),
       ("Los últimos desaparecieron hace casi dos millones de años.", "sunset", "D:EXTINTA HACE|~2 M AÑOS"),
       ("¿Saldrías corriendo si vieras una? " + END, "end", "P:¿SALDRÍAS CORRIENDO?")],
      "Un ave depredadora de 3 metros 😱 #avedelterror #prehistoria #animales #curiosidades")

video("tilacino", "Tilacino", "forest",
      quad(color=[0.72, 0.55, 0.32], belly=[0.85, 0.75, 0.55], pattern="stripes", pcolor=[0.15, 0.1, 0.06], pscale=6, fur=True,
           torso=[0.5, 1.2, 0.5], leg_len=0.75, leg_r=0.15, neck_len=0.35, neck_up=25, neck_r=0.25, head=[0.3, 0.42, 0.3],
           snout_len=0.55, snout_r=0.17, ears="pointy", tail_len=1.3, tail_r=0.16, tail_up=-10, real_len=1.8),
      [("Este es el tilacino, también llamado tigre de Tasmania.", "walk", "P:TILACINO"),
       ("A pesar de sus rayas no era un tigre, sino un marsupial, como los canguros.", "body", "P:MARSUPIAL"),
       ("Las hembras cargaban a sus crías en una bolsa.", "side", "P:TENÍA BOLSA"),
       ("Podía abrir la boca muchísimo, más que la mayoría de los mamíferos.", "roar", "P:BOCA MUY ABIERTA"),
       ("Su cola era gruesa y rígida, parecida a la de un canguro.", "tail", "P:COLA RÍGIDA"),
       ("Cazaba de noche pequeños animales.", "head", "P:CAZADOR NOCTURNO"),
       ("El último tilacino conocido murió en un zoológico de Tasmania en mil novecientos treinta y seis.", "sunset", "D:EL ÚLTIMO MURIÓ EN|1936"),
       ("Hoy científicos estudian su ADN para intentar traerlo de vuelta. " + END, "end", "P:¿VOLVERÁ?")],
      "No era un tigre, era un marsupial 🐯 El tilacino. #tilacino #tasmania #extincion #curiosidades")

video("paraceratherium", "Paraceratherium", "savanna",
      quad(color=[0.5, 0.47, 0.45], torso=[0.75, 1.5, 0.85], leg_len=1.9, leg_r=0.25, neck_len=1.1, neck_up=40, neck_r=0.4,
           head=[0.38, 0.6, 0.38], snout_len=0.45, snout_r=0.28, tail_len=0.6, tail_r=0.1, tail_end="tuft", real_len=7.5),
      [("Este es el paraceratherium, el mamífero terrestre más grande de todos los tiempos.", "walk", "P:PARACERATHERIUM"),
       ("Medía casi cinco metros hasta los hombros y pesaba unas quince toneladas.", "size", "D:PESO|~15 TONELADAS"),
       ("Era pariente del rinoceronte, pero no tenía cuernos.", "side", "P:RINOCERONTE SIN CUERNOS"),
       ("Su cabeza medía más de un metro de largo.", "head", "D:CABEZA|+1 METRO"),
       ("Con su cuello largo comía hojas de las copas de los árboles, como una jirafa.", "eat", "P:COMÍA DE LOS ÁRBOLES"),
       ("Vivió en Asia hace entre treinta y cuatro y veintitrés millones de años.", "orbit", "D:VIVIÓ HACE|23-34 M AÑOS"),
       ("Se cree que desapareció cuando el clima cambió y los bosques se redujeron.", "sunset", "P:CAMBIO DEL CLIMA"),
       ("¿Te imaginas uno caminando por tu ciudad? " + END, "end", "P:¿TE LO IMAGINAS?")],
      "El mamífero terrestre más grande de la historia 🦏 #paraceratherium #prehistoria #animales #curiosidades")

video("deinotherium", "Deinoterio", "savanna",
      quad(color=[0.5, 0.48, 0.47], torso=[0.95, 1.4, 1.0], leg_len=1.4, leg_r=0.32, neck_len=0.1, neck_r=0.6, head=[0.65, 0.7, 0.7],
           snout_len=0.0, nose=False, ears="round", tail_len=0.7, tail_r=0.1, tail_end="tuft", real_len=6,
           parts=[dict(kind="trunk", len=1.8, r=0.2),
                  dict(kind="curve", pts=[[0.18, -0.65, -0.55], [0.22, -0.85, -1.0], [0.25, -0.6, -1.45]], r=0.11)]),
      [("Este es el deinoterio, un pariente gigante de los elefantes.", "walk", "P:DEINOTERIO"),
       ("Medía hasta cuatro metros de alto, más que un elefante africano.", "size", "D:ALTURA|~4 METROS"),
       ("Lo más raro eran sus colmillos: salían de la mandíbula de abajo y se curvaban hacia atrás.", "head", "P:COLMILLOS HACIA ABAJO"),
       ("Probablemente los usaba para arrancar ramas y cortezas.", "eat", "P:ARRANCABA RAMAS"),
       ("También tenía trompa, aunque quizá más corta que la de los elefantes actuales.", "side", "P:TENÍA TROMPA"),
       ("Vivió en África, Europa y Asia.", "orbit", "P:ÁFRICA, EUROPA Y ASIA"),
       ("Desapareció hace aproximadamente un millón de años.", "sunset", "D:EXTINTO HACE|~1 M AÑOS"),
       ("¿Qué colmillos prefieres, los suyos o los de un elefante? " + END, "end", "P:¿CUÁLES PREFIERES?")],
      "Colmillos hacia abajo 🐘 El deinoterio. #elefantes #prehistoria #animales #curiosidades")

video("mastodonte", "Mastodonte", "forest",
      quad(color=[0.45, 0.28, 0.15], fur=True, torso=[0.95, 1.35, 0.95], leg_len=1.1, leg_r=0.32, neck_len=0.1, neck_r=0.6,
           head=[0.62, 0.68, 0.68], snout_len=0.0, nose=False, ears="small", tail_len=0.7, tail_r=0.1, tail_end="tuft", real_len=4.5,
           parts=[dict(kind="trunk", len=1.7, r=0.2),
                  dict(kind="curve", pts=[[0.25, -0.65, -0.45], [0.45, -1.15, -0.8], [0.55, -1.7, -0.55], [0.55, -1.95, -0.1]], r=0.11)]),
      [("Este es el mastodonte americano, un primo lejano de los elefantes.", "walk", "P:MASTODONTE"),
       ("Medía cerca de tres metros de alto y pesaba varias toneladas.", "size", "D:ALTURA|~3 METROS"),
       ("Muchos lo confunden con el mamut, pero era más bajo y robusto, y sus colmillos eran menos curvos.", "head", "P:NO ERA UN MAMUT"),
       ("Sus muelas tenían puntas como conos, perfectas para masticar ramas y hojas.", "eat", "P:MUELAS PUNTIAGUDAS"),
       ("Tenía pelaje para soportar el frío de Norteamérica.", "body", "P:PELAJE"),
       ("Su nombre significa diente en forma de pezón, por la forma de sus muelas.", "orbit", "P:DIENTE CON PUNTAS"),
       ("Desapareció hace unos once mil años.", "sunset", "D:EXTINTO HACE|~11.000 AÑOS"),
       ("¿Ya sabías la diferencia entre mamut y mastodonte? " + END, "end", "P:¿LO SABÍAS?")],
      "Mastodonte vs mamut: no son lo mismo 🦣 #mastodonte #edaddehielo #animales #curiosidades")

video("oso-cavernas", "Oso de las cavernas", "snow",
      quad(color=[0.4, 0.26, 0.15], fur=True, torso=[0.85, 1.3, 0.85], leg_len=0.8, leg_r=0.3, neck_len=0.3, neck_up=20, neck_r=0.5,
           head=[0.45, 0.5, 0.45], snout_len=0.4, snout_r=0.25, ears="round", tail_len=0.15, tail_r=0.1, real_len=3,
           parts=[dict(kind="hump", y=-0.7)]),
      [("Este es el oso de las cavernas, que vivió en Europa durante la Edad de Hielo.", "walk", "P:OSO DE LAS CAVERNAS"),
       ("Era más grande que un oso pardo actual y podía pesar más de quinientos kilos.", "size", "D:PESO|+500 KG"),
       ("Se llama así porque se han encontrado miles de sus huesos dentro de cuevas.", "side", "P:MILES DE FÓSILES EN CUEVAS"),
       ("Ahí hibernaba durante el invierno.", "head", "P:HIBERNABA"),
       ("A pesar de su tamaño, comía sobre todo plantas.", "eat", "P:CASI VEGETARIANO"),
       ("Los humanos y los leones de las cavernas competían con él por los refugios.", "roar", "P:COMPETÍA POR CUEVAS"),
       ("Desapareció hace unos veinticuatro mil años.", "sunset", "D:EXTINTO HACE|~24.000 AÑOS"),
       ("¿Te asomarías a una cueva sabiendo esto? " + END, "end", "P:¿TE ASOMARÍAS?")],
      "El oso gigante que casi solo comía plantas 🐻 #osodelascavernas #edaddehielo #animales #curiosidades")

video("diprotodon", "Diprotodon", "desert",
      quad(color=[0.45, 0.38, 0.3], fur=True, torso=[0.95, 1.45, 0.85], leg_len=0.7, leg_r=0.32, neck_len=0.2, neck_r=0.55,
           head=[0.55, 0.6, 0.5], snout_len=0.35, snout_r=0.35, tail_len=0.1, real_len=3),
      [("Este es el diprotodon, el marsupial más grande que ha existido.", "walk", "P:DIPROTODON"),
       ("Era del tamaño de un hipopótamo y pesaba casi tres toneladas.", "size", "D:PESO|~2,7 TONELADAS"),
       ("Era pariente de los wombats y los koalas actuales.", "side", "P:PARIENTE DEL WOMBAT"),
       ("Las hembras cargaban a sus crías en una bolsa, como los canguros.", "body", "P:TENÍA BOLSA"),
       ("Era herbívoro y recorría Australia comiendo arbustos.", "eat", "P:HERBÍVORO"),
       ("Se han encontrado sus huellas fosilizadas en varias partes de Australia.", "orbit", "P:HUELLAS FÓSILES"),
       ("Se extinguió hace unos cuarenta mil años.", "sunset", "D:EXTINTO HACE|~40.000 AÑOS"),
       ("¿Te imaginas un wombat del tamaño de un auto? " + END, "end", "P:¿TE LO IMAGINAS?")],
      "El marsupial más grande de la historia 🦘 #diprotodon #australia #prehistoria #curiosidades")

video("castor-gigante", "Castor gigante", "river",
      quad(color=[0.38, 0.24, 0.13], fur=True, accent=[0.85, 0.45, 0.15], pcolor=[0.15, 0.1, 0.08], torso=[0.75, 1.2, 0.65],
           leg_len=0.35, leg_r=0.22, neck_len=0.15, neck_r=0.45, head=[0.42, 0.48, 0.4], snout_len=0.3, snout_r=0.3,
           tail_len=1.1, tail_r=0.22, tail_end="paddle", real_len=2.2,
           parts=[blob("head", [0, -0.98, -0.32], [0.13, 0.05, 0.18], "accent")]),
      [("Este es el castor gigante, que vivió en Norteamérica durante la Edad de Hielo.", "walk", "P:CASTOR GIGANTE"),
       ("Medía más de dos metros de largo y pesaba unos cien kilos, como un oso negro.", "size", "D:PESO|~100 KG"),
       ("Sus dientes delanteros podían medir hasta quince centímetros.", "head", "D:DIENTES|~15 CM"),
       ("Tenía una cola plana, aunque más angosta que la de los castores actuales.", "tail", "P:COLA PLANA"),
       ("Vivía en lagos y pantanos.", "side", "P:LAGOS Y PANTANOS"),
       ("Comía sobre todo plantas acuáticas, y quizá no construía diques.", "eat", "P:PLANTAS ACUÁTICAS"),
       ("Desapareció hace unos diez mil años.", "sunset", "D:EXTINTO HACE|~10.000 AÑOS"),
       ("¿Te gustaría ver un castor del tamaño de un oso? " + END, "end", "P:¿LO VERÍAS?")],
      "Un castor del tamaño de un oso 🦫 #castorgigante #edaddehielo #animales #curiosidades")

video("entelodonte", "Entelodonte", "grass",
      quad(color=[0.35, 0.28, 0.24], fur=True, torso=[0.65, 1.2, 0.7], leg_len=1.1, leg_r=0.18, neck_len=0.4, neck_up=15, neck_r=0.4,
           head=[0.42, 0.7, 0.45], snout_len=0.6, snout_r=0.3, ears="pointy", tail_len=0.6, tail_r=0.1, tail_end="tuft", real_len=3,
           parts=[blob("head", [0.42, -0.4, -0.28], [0.15, 0.2, 0.18]), blob("head", [-0.42, -0.4, -0.28], [0.15, 0.2, 0.18])]),
      [("Este es el entelodonte, conocido como el cerdo del infierno.", "walk", "P:ENTELODONTE"),
       ("Algunas especies medían casi dos metros hasta los hombros.", "size", "D:ALTURA|~1,8 METROS"),
       ("Su cráneo podía medir casi un metro de largo.", "head", "D:CRÁNEO|~1 METRO"),
       ("A pesar del apodo, no era un cerdo: probablemente era más cercano a los hipopótamos y las ballenas.", "side", "P:NO ERA UN CERDO"),
       ("Era omnívoro y comía casi de todo, incluso carroña.", "eat", "P:OMNÍVORO"),
       ("Tenía protuberancias de hueso en las mejillas, quizás para pelear entre ellos.", "roar", "P:MEJILLAS DE HUESO"),
       ("Vivió en Norteamérica, Europa y Asia hace millones de años.", "sunset", "D:VIVIÓ HACE|16-37 M AÑOS"),
       ("¿Tendrías uno de mascota? " + END, "end", "P:¿DE MASCOTA?")],
      "El 'cerdo del infierno' que no era cerdo 🐗 #entelodonte #prehistoria #animales #curiosidades")

video("estegosaurio", "Estegosaurio", "grass",
      quad(color=[0.42, 0.5, 0.3], belly=[0.7, 0.68, 0.5], pcolor=[0.75, 0.35, 0.2], torso=[0.85, 1.5, 0.9], leg_len=0.9, leg_r=0.25,
           neck_len=0.5, neck_up=0, neck_r=0.3, head=[0.25, 0.4, 0.25], snout_len=0.25, snout_r=0.15, ears="none", tail_len=2.2,
           tail_r=0.35, tail_end="spikes", real_len=9, parts=[dict(kind="plates", n=9, size=0.8)]),
      [("Este es el estegosaurio, uno de los dinosaurios más famosos.", "walk", "P:ESTEGOSAURIO"),
       ("Medía unos nueve metros de largo.", "size", "D:LARGO|~9 METROS"),
       ("Tenía grandes placas en la espalda, quizás para regular su temperatura o para lucirse.", "body", "P:PLACAS EN LA ESPALDA"),
       ("Su cola terminaba en cuatro púas para defenderse.", "tail", "P:4 PÚAS EN LA COLA"),
       ("Su cerebro era muy pequeño para su tamaño.", "head", "P:CEREBRO PEQUEÑO"),
       ("Comía plantas bajas, como helechos.", "eat", "P:HERBÍVORO"),
       ("Vivió hace unos ciento cincuenta millones de años.", "orbit", "D:VIVIÓ HACE|~150 M AÑOS"),
       ("Curiosamente, vivió más lejos en el tiempo del tiranosaurio que nosotros.", "sunset", "P:MÁS LEJOS QUE NOSOTROS"),
       ("¿Sabías este dato? " + END, "end", "P:¿LO SABÍAS?")],
      "El estegosaurio y sus placas 🦕 #dinosaurios #estegosaurio #curiosidades #jurasico")

video("triceratops", "Triceratops", "grass",
      quad(color=[0.45, 0.42, 0.3], belly=[0.7, 0.66, 0.5], accent=[0.85, 0.8, 0.65], torso=[0.95, 1.4, 0.9], leg_len=0.85,
           leg_r=0.3, neck_len=0.3, neck_up=10, neck_r=0.45, head=[0.55, 0.6, 0.5], snout_len=0.45, snout_r=0.3, nose=False,
           ears="none", tail_len=1.5, tail_r=0.3, real_len=9,
           parts=[dict(kind="frill", size=1.2, rim=True), horn(0.25, -0.55, 0.45, 1.0, 45, pair=True, splay=8),
                  horn(0, -1.25, 0.05, 0.35, 20)]),
      [("Este es el triceratops, el dinosaurio de los tres cuernos.", "walk", "P:TRICERATOPS"),
       ("Medía unos nueve metros de largo y pesaba más que un elefante.", "size", "D:LARGO|~9 METROS"),
       ("Su cráneo es uno de los más grandes de cualquier animal terrestre, de más de dos metros.", "head", "D:CRÁNEO|+2 METROS"),
       ("Sus cuernos sobre los ojos podían medir un metro.", "orbit", "D:CUERNOS|~1 METRO"),
       ("Tenía un pico como de loro y cientos de dientes para triturar plantas.", "eat", "P:PICO DE LORO"),
       ("Convivió con el tiranosaurio, y se han encontrado huesos suyos con marcas de mordidas.", "roar", "P:VS T. REX"),
       ("Fue de los últimos dinosaurios, hace sesenta y seis millones de años.", "sunset", "D:HACE|66 M AÑOS"),
       ("¿Quién crees que ganaba, el triceratops o el T. rex? " + END, "end", "P:¿QUIÉN GANABA?")],
      "Triceratops: tres cuernos y un cráneo gigante 🦖 #dinosaurios #triceratops #curiosidades")

video("anquilosaurio", "Anquilosaurio", "forest",
      quad(color=[0.42, 0.38, 0.28], accent=[0.75, 0.7, 0.55], torso=[1.1, 1.5, 0.6], leg_len=0.55, leg_r=0.3, neck_len=0.2,
           neck_r=0.45, head=[0.5, 0.5, 0.38], snout_len=0.2, snout_r=0.3, ears="none", tail_len=1.8, tail_r=0.25,
           tail_end="club", real_len=7,
           parts=[dict(kind="shell", color=[0.4, 0.33, 0.22], pscale=6), dict(kind="spikes", rows=[-0.9, 0.9], n=7, size=0.35)]),
      [("Este es el anquilosaurio, un dinosaurio con armadura.", "walk", "P:ANQUILOSAURIO"),
       ("Medía entre seis y ocho metros de largo.", "size", "D:LARGO|6-8 METROS"),
       ("Su cuerpo estaba cubierto de placas de hueso incrustadas en la piel.", "body", "P:ARMADURA DE HUESO"),
       ("En la punta de la cola tenía un mazo de hueso capaz de romper huesos.", "tail", "P:COLA CON MAZO"),
       ("Hasta sus párpados tenían placas de hueso.", "head", "P:PÁRPADOS BLINDADOS"),
       ("Era herbívoro y comía plantas bajas.", "eat", "P:HERBÍVORO"),
       ("Vivió al final de la era de los dinosaurios, hace unos sesenta y ocho millones de años.", "sunset", "D:VIVIÓ HACE|~68 M AÑOS"),
       ("Era como un tanque viviente. " + END, "end", "P:UN TANQUE VIVIENTE")],
      "Un dinosaurio tanque 🛡️ El anquilosaurio. #dinosaurios #anquilosaurio #curiosidades")

video("tiranosaurio", "Tiranosaurio rex", "jungle",
      biped(color=[0.35, 0.38, 0.24], belly=[0.7, 0.65, 0.5], torso=[0.7, 1.3, 0.75], pitch=5, leg_len=1.2, leg_r=0.32,
            neck_len=0.5, neck_up=30, neck_r=0.45, head=[0.45, 0.75, 0.5], snout_len=0.55, snout_r=0.38, ears="none", eye=0.8,
            arms=0.45, tail_len=2.6, tail_r=0.45, tail_up=5, real_len=12),
      [("Este es el tiranosaurio rex, uno de los depredadores más famosos de la historia.", "walk", "P:TIRANOSAURIO REX"),
       ("Medía unos doce metros de largo y pesaba unas ocho toneladas.", "size", "D:PESO|~8 TONELADAS"),
       ("Sus dientes podían medir hasta treinta centímetros, contando la raíz.", "head", "D:DIENTES|~30 CM"),
       ("Su mordida era de las más fuertes de cualquier animal terrestre.", "roar", "P:MORDIDA BRUTAL"),
       ("Sus brazos eran cortos, pero muy fuertes.", "side", "P:BRAZOS CORTOS"),
       ("Su larga cola le servía de contrapeso para su enorme cabeza.", "tail", "P:COLA CONTRAPESO"),
       ("Vivió hace entre sesenta y ocho y sesenta y seis millones de años.", "sunset", "D:VIVIÓ HACE|66-68 M AÑOS"),
       ("¿Sabías que tenía un olfato excelente? " + END, "end", "P:SÚPER OLFATO")],
      "El rey de los dinosaurios 👑🦖 #trex #dinosaurios #curiosidades #tiranosaurio")

video("velociraptor", "Velociraptor", "desert",
      biped(color=[0.55, 0.42, 0.28], belly=[0.85, 0.78, 0.65], pattern="stripes", pcolor=[0.25, 0.18, 0.1], pscale=5, fur=True,
            torso=[0.45, 1.0, 0.5], leg_len=1.0, leg_r=0.16, neck_len=0.6, neck_up=50, neck_r=0.2, head=[0.25, 0.45, 0.27],
            snout_len=0.45, snout_r=0.17, ears="none", arms=0.5, wings=0.55, tail_len=2.2, tail_r=0.2, tail_end="feathers",
            real_len=2.0),
      [("Este es el velociraptor, pero no como en las películas.", "walk", "P:VELOCIRAPTOR"),
       ("En realidad era del tamaño de un pavo, de unos dos metros contando la cola.", "size", "D:LARGO|~2 METROS"),
       ("Y tenía plumas, como las aves actuales.", "body", "P:TENÍA PLUMAS"),
       ("En cada pata tenía una garra curva enorme que mantenía levantada.", "side", "P:GARRA CURVA"),
       ("Era un depredador ágil y probablemente cazaba presas pequeñas.", "roar", "P:CAZADOR ÁGIL"),
       ("Se descubrió en el desierto de Gobi, en Mongolia.", "orbit", "P:DESIERTO DE GOBI"),
       ("Vivió hace unos setenta y cinco millones de años.", "sunset", "D:VIVIÓ HACE|~75 M AÑOS"),
       ("¿Te sorprende que fuera tan pequeño? " + END, "end", "P:¿TE SORPRENDE?")],
      "El velociraptor real era del tamaño de un pavo 🦃 #velociraptor #dinosaurios #curiosidades")

video("braquiosaurio", "Braquiosaurio", "jungle",
      quad(color=[0.5, 0.48, 0.38], belly=[0.72, 0.7, 0.58], torso=[0.9, 1.5, 0.9], leg_len=1.6, leg_r=0.28, neck_len=2.8,
           neck_up=62, neck_r=0.32, head=[0.25, 0.42, 0.25], snout_len=0.25, snout_r=0.17, ears="none", tail_len=2.2, tail_r=0.3,
           tail_up=-5, real_len=22, parts=[blob("head", [0, -0.15, 0.22], [0.2, 0.25, 0.18])]),
      [("Este es el braquiosaurio, uno de los dinosaurios más altos.", "walk", "P:BRAQUIOSAURIO"),
       ("Podía levantar la cabeza a unos trece metros, como un edificio de cuatro pisos.", "size", "D:ALTURA|~13 METROS"),
       ("Sus patas delanteras eran más largas que las traseras, como una jirafa.", "body", "P:PATAS DELANTERAS LARGAS"),
       ("Comía hojas de las copas de los árboles, cientos de kilos al día.", "eat", "P:CIENTOS DE KILOS AL DÍA"),
       ("Pesaba decenas de toneladas.", "side", "P:DECENAS DE TONELADAS"),
       ("Sus fosas nasales estaban en lo alto de la cabeza.", "head", "P:NARIZ ARRIBA"),
       ("Vivió hace unos ciento cincuenta millones de años.", "sunset", "D:VIVIÓ HACE|~150 M AÑOS"),
       ("¿Te imaginas verlo comiendo desde tu ventana? " + END, "end", "P:¿TE LO IMAGINAS?")],
      "Un dinosaurio tan alto como un edificio 🏢🦕 #braquiosaurio #dinosaurios #curiosidades")

video("parasaurolophus", "Parasaurolofo", "swamp",
      biped(color=[0.42, 0.52, 0.38], belly=[0.75, 0.75, 0.6], pattern="stripes", pcolor=[0.25, 0.32, 0.22], pscale=4,
            torso=[0.65, 1.3, 0.75], pitch=5, leg_len=1.2, leg_r=0.3, neck_len=0.8, neck_up=35, neck_r=0.3, head=[0.3, 0.5, 0.3],
            snout_len=0.45, snout_r=0.22, ears="none", arms=0.55, tail_len=2.3, tail_r=0.35, real_len=9,
            parts=[dict(kind="crest", pts=[[0, 0.0, 0.3], [0, 0.7, 0.75], [0, 1.5, 0.95]], r=0.12)]),
      [("Este es el parasaurolofo, el dinosaurio de la cresta en forma de tubo.", "walk", "P:PARASAUROLOFO"),
       ("Su cresta podía medir más de un metro, y por dentro era hueca.", "head", "D:CRESTA|+1 METRO"),
       ("Se cree que la usaba para emitir sonidos graves, como una trompeta.", "roar", "P:SONABA COMO TROMPETA"),
       ("Medía unos nueve metros de largo.", "size", "D:LARGO|~9 METROS"),
       ("Era un dinosaurio pico de pato y comía plantas.", "eat", "P:PICO DE PATO"),
       ("Podía caminar en dos o en cuatro patas.", "side", "P:2 O 4 PATAS"),
       ("Vivió en Norteamérica hace unos setenta y cinco millones de años.", "sunset", "D:VIVIÓ HACE|~75 M AÑOS"),
       ("¿Cómo crees que sonaba? " + END, "end", "P:¿CÓMO SONABA?")],
      "Un dinosaurio que sonaba como trompeta 🎺 #dinosaurios #parasaurolophus #curiosidades")

video("espinosaurio", "Espinosaurio", "river",
      biped(color=[0.35, 0.38, 0.3], belly=[0.7, 0.66, 0.55], pcolor=[0.7, 0.35, 0.2], torso=[0.6, 1.4, 0.7], pitch=5,
            leg_len=0.9, leg_r=0.28, neck_len=0.7, neck_up=30, neck_r=0.3, head=[0.3, 0.5, 0.3], snout_len=1.0, snout_r=0.17,
            snout_drop=0.05, ears="none", arms=0.6, tail_len=2.6, tail_r=0.35, tail_end="paddle", real_len=14,
            parts=[dict(kind="sail", height=1.4, len=0.7)]),
      [("Este es el espinosaurio, un dinosaurio todavía más largo que el tiranosaurio.", "walk", "P:ESPINOSAURIO"),
       ("Medía unos catorce metros de largo.", "size", "D:LARGO|~14 METROS"),
       ("En su espalda tenía una gran vela formada por espinas de más de un metro y medio.", "body", "D:VELA|+1,5 METROS"),
       ("Su hocico era largo y estrecho, como el de un cocodrilo.", "head", "P:HOCICO DE COCODRILO"),
       ("Pasaba mucho tiempo en el agua y comía sobre todo peces.", "orbit", "P:COMÍA PECES"),
       ("Su cola era alta y plana, quizás para nadar.", "tail", "P:COLA PARA NADAR"),
       ("Vivió en el norte de África hace unos noventa y cinco millones de años.", "sunset", "D:VIVIÓ HACE|~95 M AÑOS"),
       ("¿Sabías que era un dinosaurio nadador? " + END, "end", "P:¿LO SABÍAS?")],
      "Más largo que el T. rex y nadador 🐊 #espinosaurio #dinosaurios #curiosidades")

video("dimetrodon", "Dimetrodon", "desert",
      quad(color=[0.4, 0.42, 0.32], belly=[0.7, 0.66, 0.52], pattern="spots", pcolor=[0.2, 0.2, 0.15], pscale=5, accent=[0.9, 0.85, 0.7],
           torso=[0.6, 1.3, 0.5], leg_len=0.35, leg_r=0.17, neck_len=0.25, neck_r=0.3, head=[0.32, 0.5, 0.33], snout_len=0.4,
           snout_r=0.22, ears="none", tail_len=1.8, tail_r=0.2, real_len=3.5,
           parts=[dict(kind="sail", height=1.6, len=0.6, pcolor=True)]),
      [("Este es el dimetrodon, y aunque parece un dinosaurio, no lo es.", "walk", "P:DIMETRODON"),
       ("Medía hasta unos cuatro metros de largo.", "size", "D:LARGO|HASTA ~4 METROS"),
       ("Vivió unos cuarenta millones de años antes que los primeros dinosaurios.", "side", "P:ANTES DE LOS DINOSAURIOS"),
       ("Su famosa vela estaba sostenida por espinas muy largas en la espalda.", "body", "P:VELA EN LA ESPALDA"),
       ("Está más emparentado con los mamíferos, incluidos nosotros, que con los reptiles actuales.", "head", "P:PARIENTE DE LOS MAMÍFEROS"),
       ("Su nombre significa dos medidas de dientes, porque tenía colmillos y dientes más pequeños.", "roar", "P:DOS TIPOS DE DIENTES"),
       ("Vivió hace unos doscientos ochenta millones de años.", "sunset", "D:VIVIÓ HACE|~280 M AÑOS"),
       ("¿Lo habías confundido con un dinosaurio? " + END, "end", "P:¿LO CONFUNDISTE?")],
      "No es un dinosaurio 😮 Es el dimetrodon. #dimetrodon #prehistoria #curiosidades")

video("dunkleosteus", "Dunkleosteus", "ocean",
      fish(color=[0.35, 0.37, 0.4], belly=[0.7, 0.7, 0.68], accent=[0.5, 0.45, 0.4], torso=[0.65, 1.6, 0.75], head=[0.7, 0.75, 0.68],
           snout_len=0.2, snout_r=0.45, eye=0.7, tail_len=1.6, tail_r=0.35, fins=0.7, real_len=4,
           parts=[blob("head", [0, -0.05, 0.1], [0.75, 0.8, 0.72], "accent")]),
      [("Este es el dunkleosteus, un pez acorazado de hace más de trescientos sesenta millones de años.", "walk", "P:DUNKLEOSTEUS"),
       ("Su cabeza estaba cubierta por placas de hueso, como un casco.", "head", "P:CABEZA BLINDADA"),
       ("No tenía dientes, sino placas filosas que se afilaban solas al morder.", "eat", "P:MANDÍBULA AUTOAFILABLE"),
       ("Su mordida era de las más fuertes de su época.", "body", "P:MORDIDA FUERTE"),
       ("Se calcula que medía unos cuatro metros, aunque antes se creía que era mucho más grande.", "size", "D:LARGO|~4 METROS"),
       ("Era uno de los grandes depredadores de los mares del Devónico.", "tail", "P:DEPREDADOR DEL DEVÓNICO"),
       ("Desapareció junto con muchos otros peces en una gran extinción.", "sunset", "P:GRAN EXTINCIÓN"),
       ("¿Te imaginas un pez con casco? " + END, "end", "P:¿PEZ CON CASCO?")],
      "Un pez con casco y mandíbulas autoafilables 🐟 #dunkleosteus #prehistoria #oceano #curiosidades")

video("gran-alca", "Alca gigante", "coast",
      bird(dict(len=0.45, r=0.16, color=[0.05, 0.05, 0.05], down=10, wide=0.8),
           color=[0.05, 0.05, 0.07], belly=[0.95, 0.95, 0.93], torso=[0.5, 0.6, 0.75], pitch=-55, leg_len=0.3, leg_r=0.15,
           leg_color=[0.08, 0.08, 0.08], neck_len=0.15, neck_up=80, neck_r=0.3, head=[0.28, 0.35, 0.3], wings=0.5,
           tail_len=0.15, tail_r=0.1, real_len=0.8),
      [("Este es el alca gigante, un ave marina que ya no existe.", "walk", "P:ALCA GIGANTE"),
       ("Medía unos ochenta centímetros y no podía volar.", "side", "D:ALTURA|~80 CM"),
       ("Era una excelente nadadora y buceaba para atrapar peces.", "body", "P:GRAN BUCEADORA"),
       ("Fue la primera ave a la que llamaron pingüino; los pingüinos del sur heredaron ese nombre.", "head", "P:EL PRIMER PINGÜINO"),
       ("Vivía en el Atlántico Norte y solo salía a tierra para poner su huevo.", "orbit", "P:UN HUEVO AL AÑO"),
       ("La cazaron sin control por sus plumas, su carne y su grasa.", "eat", "P:CAZADA SIN CONTROL"),
       ("Las dos últimas fueron cazadas en Islandia en mil ochocientos cuarenta y cuatro.", "sunset", "D:EXTINTA EN|1844"),
       ("¿Sabías que el primer pingüino vivía en el norte? " + END, "end", "P:¿LO SABÍAS?")],
      "El primer 'pingüino' vivía en el norte 🐧 #alcagigante #extincion #aves #curiosidades")

video("vaca-marina-steller", "Vaca marina de Steller", "ocean",
      fish(color=[0.35, 0.33, 0.32], belly=[0.55, 0.52, 0.5], torso=[0.9, 2.0, 0.85], head=[0.45, 0.55, 0.45], snout_len=0.3,
           snout_r=0.35, nose=True, eye=0.6, tail_len=1.5, tail_r=0.45, tail_fin="fluke", fins=0.7, real_len=9),
      [("Esta es la vaca marina de Steller, una pariente gigante del manatí.", "walk", "P:VACA MARINA DE STELLER"),
       ("Medía hasta nueve metros de largo y pesaba unas diez toneladas.", "size", "D:LARGO|~9 METROS"),
       ("No tenía dientes: masticaba con placas duras en la boca.", "head", "P:SIN DIENTES"),
       ("Comía algas marinas en aguas frías y poco profundas.", "eat", "P:COMÍA ALGAS"),
       ("Su piel era gruesa y rugosa, como la corteza de un árbol.", "body", "P:PIEL COMO CORTEZA"),
       ("La describió el naturalista Georg Steller en mil setecientos cuarenta y uno.", "orbit", "D:DESCUBIERTA EN|1741"),
       ("Solo veintisiete años después ya había sido cazada hasta desaparecer.", "sunset", "D:EXTINTA EN|1768"),
       ("¿Sabías que desapareció tan rápido? " + END, "end", "P:SOLO 27 AÑOS")],
      "Desapareció 27 años después de ser descubierta 😢 #vacamarina #extincion #oceano #curiosidades")

video("cuaga", "Cuaga", "savanna",
      quad(color=[0.55, 0.4, 0.25], belly=[0.88, 0.82, 0.7], pattern="stripes", pcolor=[0.15, 0.1, 0.07], pscale=7,
           leg_color=[0.85, 0.8, 0.7], torso=[0.55, 1.2, 0.6], leg_len=1.2, leg_r=0.14, neck_len=0.9, neck_up=50, neck_r=0.25,
           head=[0.25, 0.5, 0.3], snout_len=0.5, snout_r=0.2, ears="pointy", tail_len=0.9, tail_r=0.08, tail_end="tuft",
           real_len=2.5, parts=[dict(kind="mane", scale=[0.15, 0.55, 0.5])]),
      [("Este es el cuaga, un tipo de cebra con rayas solo en parte del cuerpo.", "walk", "P:CUAGA"),
       ("Tenía rayas en la cabeza y el cuello, y el resto del cuerpo era café.", "body", "P:MEDIO CEBRA"),
       ("Vivía en las praderas de Sudáfrica.", "side", "P:SUDÁFRICA"),
       ("Comía pastos, como las demás cebras.", "eat", "P:HERBÍVORO"),
       ("Por mucho tiempo se creyó que era una especie distinta, pero el ADN mostró que era una cebra.", "head", "P:ERA UNA CEBRA"),
       ("Fue cazado sin control por su carne y su piel.", "orbit", "P:CAZA SIN CONTROL"),
       ("El último murió en un zoológico de Ámsterdam en mil ochocientos ochenta y tres.", "sunset", "D:EL ÚLTIMO MURIÓ EN|1883"),
       ("Hoy un proyecto cría cebras para recuperar su aspecto. " + END, "end", "P:¿VOLVERÁ?")],
      "La cebra con rayas a medias 🦓 #cuaga #extincion #animales #curiosidades")

video("uro", "Uro", "forest",
      quad(color=[0.12, 0.09, 0.08], fur=True, accent=[0.85, 0.8, 0.68], torso=[0.75, 1.35, 0.8], leg_len=1.0, leg_r=0.2,
           neck_len=0.4, neck_up=10, neck_r=0.45, head=[0.35, 0.55, 0.38], snout_len=0.35, snout_r=0.28, tail_len=0.9,
           tail_r=0.08, tail_end="tuft", real_len=3,
           parts=[dict(kind="curve", pts=[[0.28, -0.3, 0.3], [0.55, -0.38, 0.4], [0.62, -0.62, 0.55], [0.52, -0.82, 0.7]], r=0.07)]),
      [("Este es el uro, el antepasado salvaje de las vacas.", "walk", "P:URO"),
       ("Los toros medían casi dos metros hasta los hombros.", "size", "D:ALTURA|~1,8 METROS"),
       ("Sus cuernos eran enormes y curvos hacia adelante.", "head", "P:CUERNOS ENORMES"),
       ("Todas las vacas del mundo descienden de uros domesticados hace unos diez mil años.", "side", "D:DOMESTICADO HACE|~10.000 AÑOS"),
       ("Vivía en bosques y praderas de Europa, Asia y el norte de África.", "eat", "P:EUROPA, ASIA Y ÁFRICA"),
       ("Julio César escribió que eran casi tan grandes como elefantes.", "roar", "P:CASI ELEFANTES"),
       ("La última hembra murió en un bosque de Polonia en mil seiscientos veintisiete.", "sunset", "D:EXTINTO EN|1627"),
       ("La próxima vez que veas una vaca, recuerda a su ancestro. " + END, "end", "P:SU ANCESTRO")],
      "El abuelo salvaje de todas las vacas 🐂 #uro #extincion #animales #curiosidades")

video("macrauchenia", "Macrauchenia", "grass",
      quad(color=[0.6, 0.45, 0.3], belly=[0.82, 0.72, 0.58], fur=True, torso=[0.6, 1.2, 0.65], leg_len=1.3, leg_r=0.16,
           neck_len=1.3, neck_up=55, neck_r=0.22, head=[0.25, 0.42, 0.27], snout_len=0.3, snout_r=0.18, ears="pointy",
           tail_len=0.5, tail_r=0.08, tail_end="tuft", real_len=3, parts=[dict(kind="trunk", len=0.45, r=0.1)]),
      [("Esta es la macrauchenia, uno de los animales más raros de Sudamérica.", "walk", "P:MACRAUCHENIA"),
       ("Parecía una mezcla de camello, caballo y tapir.", "side", "P:¿CAMELLO? ¿CABALLO?"),
       ("Probablemente tenía una trompa corta, aunque los científicos todavía lo debaten.", "head", "P:¿TENÍA TROMPA?"),
       ("Charles Darwin encontró sus fósiles durante su viaje en el Beagle.", "body", "P:LA DESCUBRIÓ DARWIN"),
       ("Con su cuello largo comía hojas y pastos.", "eat", "P:HERBÍVORO"),
       ("Estudios de proteínas antiguas mostraron que era pariente de caballos y rinocerontes.", "orbit", "P:PARIENTE DEL CABALLO"),
       ("Desapareció hace unos diez mil años.", "sunset", "D:EXTINTA HACE|~10.000 AÑOS"),
       ("¿A qué animal se te parece? " + END, "end", "P:¿A QUÉ SE PARECE?")],
      "¿Camello, caballo o tapir? 🤔 La macrauchenia. #macrauchenia #darwin #prehistoria #curiosidades")

video("ornitorrinco", "Ornitorrinco", "river",
      quad(color=[0.35, 0.24, 0.15], belly=[0.55, 0.42, 0.3], fur=True, pcolor=[0.2, 0.14, 0.09], torso=[0.55, 1.0, 0.4],
           leg_len=0.25, leg_r=0.15, leg_color=[0.2, 0.15, 0.12], neck_len=0.05, head=[0.35, 0.38, 0.3], snout_len=0.0,
           nose=False, ears="none", tail_len=0.7, tail_r=0.25, tail_end="paddle", real_len=0.5,
           parts=[dict(kind="bill", len=0.55)]),
      [("Este es el ornitorrinco, uno de los animales más extraños del planeta.", "walk", "P:ORNITORRINCO"),
       ("Tiene pico de pato, pero es un mamífero.", "head", "P:MAMÍFERO CON PICO"),
       ("Y a pesar de ser mamífero, pone huevos.", "body", "P:PONE HUEVOS"),
       ("Los machos tienen un espolón venenoso en las patas traseras.", "side", "P:ESPOLÓN VENENOSO"),
       ("Caza bajo el agua con los ojos cerrados, detectando la electricidad de sus presas con el pico.", "eat", "P:DETECTA ELECTRICIDAD"),
       ("Guarda grasa en su cola plana.", "tail", "P:GRASA EN LA COLA"),
       ("Bajo luz ultravioleta, su pelaje brilla con un tono verde azulado.", "orbit", "P:BRILLA BAJO LUZ UV"),
       ("Vive en el este de Australia. ¿Cuál dato te sorprendió más? " + END, "end", "P:¿CUÁL TE SORPRENDIÓ?")],
      "Pico de pato, pone huevos y es venenoso 🦆 #ornitorrinco #australia #animales #curiosidades")

video("pangolin", "Pangolín", "savanna",
      quad(color=[0.55, 0.4, 0.25], pattern="plates", pcolor=[0.25, 0.16, 0.08], pscale=8, torso=[0.5, 1.0, 0.5], leg_len=0.35,
           leg_r=0.15, neck_len=0.1, head=[0.25, 0.35, 0.25], snout_len=0.4, snout_r=0.15, ears="none", tail_len=1.2,
           tail_r=0.3, tail_up=-10, real_len=0.9),
      [("Este es el pangolín, el único mamífero cubierto de escamas.", "walk", "P:PANGOLÍN"),
       ("Sus escamas están hechas de queratina, lo mismo que nuestras uñas.", "body", "P:ESCAMAS DE QUERATINA"),
       ("Cuando se siente en peligro, se enrolla como una bola.", "orbit", "P:SE HACE BOLA"),
       ("No tiene dientes, y su lengua pegajosa puede medir unos cuarenta centímetros.", "head", "D:LENGUA|~40 CM"),
       ("Come hormigas y termitas, millones cada año.", "eat", "P:HORMIGAS Y TERMITAS"),
       ("Vive en África y Asia.", "side", "P:ÁFRICA Y ASIA"),
       ("Es uno de los mamíferos más traficados del mundo, y varias especies están en peligro.", "sunset", "P:EN PELIGRO"),
       ("¿Lo conocías? " + END, "end", "P:¿LO CONOCÍAS?")],
      "El único mamífero con escamas 🛡️ #pangolin #animales #curiosidades #naturaleza")

video("ajolote", "Ajolote", "ocean",
      quad(color=[0.95, 0.62, 0.68], belly=[0.98, 0.78, 0.8], pcolor=[0.97, 0.7, 0.75], torso=[0.45, 1.0, 0.35], leg_len=0.25,
           leg_r=0.1, neck_len=0.05, head=[0.55, 0.45, 0.35], snout_len=0.0, nose=False, ears="none", eye=0.6, tail_len=1.3,
           tail_r=0.25, tail_end="paddle", real_len=0.25, parts=[dict(kind="gills", color=[0.9, 0.3, 0.45])]),
      [("Este es el ajolote, una salamandra que vive en México.", "walk", "P:AJOLOTE"),
       ("Esas plumas en su cabeza son branquias para respirar bajo el agua.", "head", "P:BRANQUIAS EXTERNAS"),
       ("Lo increíble es que puede regenerar patas, la cola y hasta partes del corazón y del cerebro.", "body", "P:SE REGENERA"),
       ("Pasa toda su vida con aspecto de larva, sin transformarse como otras salamandras.", "side", "P:ETERNAMENTE JOVEN"),
       ("Come gusanos, insectos y pequeños peces.", "eat", "P:CARNÍVORO"),
       ("En estado silvestre solo vive en los canales de Xochimilco, en la Ciudad de México.", "orbit", "P:XOCHIMILCO"),
       ("Hoy está en peligro crítico de extinción.", "sunset", "P:PELIGRO CRÍTICO"),
       ("¿Sabías que su sonrisa es natural? " + END, "end", "P:SIEMPRE SONRÍE")],
      "El ajolote puede regenerar casi todo 🩷 #ajolote #mexico #animales #curiosidades")

video("okapi", "Okapi", "jungle",
      quad(color=[0.28, 0.13, 0.09], fur=True, leg_color=[0.85, 0.8, 0.72], accent=[0.3, 0.15, 0.1], torso=[0.5, 1.1, 0.6],
           leg_len=1.3, leg_r=0.14, neck_len=1.0, neck_up=50, neck_r=0.25, head=[0.25, 0.45, 0.3], snout_len=0.4, snout_r=0.18,
           ears="round", tail_len=0.8, tail_r=0.07, tail_end="tuft", real_len=2.4,
           parts=[horn(0.15, -0.2, 0.42, 0.2, -10, pair=True)]),
      [("Este es el okapi, un animal tan tímido que la ciencia lo describió apenas en mil novecientos uno.", "walk", "P:OKAPI"),
       ("Por sus rayas parece pariente de la cebra, pero en realidad es pariente de la jirafa.", "side", "P:PARIENTE DE LA JIRAFA"),
       ("Tiene una lengua tan larga que puede limpiarse las orejas con ella.", "head", "P:LENGUA LARGUÍSIMA"),
       ("Come hojas, frutos y hongos de la selva.", "eat", "P:HERBÍVORO"),
       ("Sus rayas le ayudan a esconderse entre las sombras del bosque.", "body", "P:CAMUFLAJE"),
       ("Solo vive en la selva de la República Democrática del Congo.", "orbit", "P:CONGO"),
       ("Está en peligro por la caza y la pérdida de su hábitat.", "sunset", "P:EN PELIGRO"),
       ("¿Lo conocías? " + END, "end", "P:¿LO CONOCÍAS?")],
      "Parece cebra pero es pariente de la jirafa 🦒 #okapi #animales #curiosidades #congo")

video("tapir", "Tapir", "jungle",
      quad(color=[0.18, 0.16, 0.16], belly=[0.35, 0.32, 0.32], torso=[0.65, 1.2, 0.65], leg_len=0.7, leg_r=0.2, neck_len=0.3,
           neck_up=10, neck_r=0.4, head=[0.32, 0.5, 0.35], snout_len=0.3, snout_r=0.22, ears="round", tail_len=0.15, tail_r=0.08,
           real_len=2, parts=[dict(kind="trunk", len=0.55, r=0.12)]),
      [("Este es el tapir, un animal que parece un cerdo con trompa.", "walk", "P:TAPIR"),
       ("Su trompa corta le sirve para agarrar hojas y frutos.", "head", "P:TROMPA CORTA"),
       ("Aunque no lo parezca, es pariente de los caballos y los rinocerontes.", "side", "P:PARIENTE DEL CABALLO"),
       ("Sus crías nacen con rayas y manchas, como una sandía.", "body", "P:CRÍAS COMO SANDÍA"),
       ("Es herbívoro y ayuda a esparcir semillas por la selva.", "eat", "P:JARDINERO DE LA SELVA"),
       ("Le encanta el agua y es un excelente nadador.", "tail", "P:GRAN NADADOR"),
       ("Vive en Centro y Sudamérica, y una especie en el sureste de Asia.", "orbit", "P:AMÉRICA Y ASIA"),
       ("Su forma casi no ha cambiado en millones de años. " + END, "end", "P:FÓSIL VIVIENTE")],
      "Un cerdo con trompa que es pariente del caballo 🐴 #tapir #animales #curiosidades #selva")

video("capibara", "Capibara", "river",
      quad(color=[0.55, 0.38, 0.24], fur=True, torso=[0.55, 0.95, 0.55], leg_len=0.45, leg_r=0.15, neck_len=0.2, neck_up=10,
           neck_r=0.4, head=[0.32, 0.5, 0.35], snout_len=0.2, snout_r=0.3, snout_drop=0.0, ears="small", tail_len=0.0, real_len=1.3),
      [("Este es el capibara, el roedor más grande del mundo.", "walk", "P:CAPIBARA"),
       ("Puede pesar más de sesenta kilos, como una persona adulta.", "size", "D:PESO|+60 KG"),
       ("Vive cerca de ríos y lagunas de Sudamérica.", "side", "P:SUDAMÉRICA"),
       ("Puede aguantar bajo el agua hasta cinco minutos para esconderse.", "body", "D:BAJO EL AGUA|5 MINUTOS"),
       ("Es herbívoro y sus dientes nunca dejan de crecer.", "eat", "P:DIENTES QUE CRECEN"),
       ("Tiene los ojos, orejas y nariz en lo alto de la cabeza, como un hipopótamo.", "head", "P:COMO HIPOPÓTAMO"),
       ("Es muy sociable y vive en grupos.", "orbit", "P:MUY SOCIABLE"),
       ("¿Por qué crees que es tan popular en internet? " + END, "end", "P:¿POR QUÉ ES TAN POPULAR?")],
      "El roedor más grande del mundo 🦫 #capibara #animales #curiosidades #sudamerica")

video("oso-hormiguero", "Oso hormiguero gigante", "savanna",
      quad(color=[0.45, 0.42, 0.38], fur=True, pcolor=[0.3, 0.28, 0.25], leg_color=[0.6, 0.58, 0.55], torso=[0.5, 1.1, 0.6],
           leg_len=0.6, leg_r=0.17, neck_len=0.5, neck_up=-5, neck_r=0.3, head=[0.2, 0.35, 0.22], snout_len=1.2, snout_r=0.1,
           snout_drop=0.1, ears="small", tail_len=1.3, tail_r=0.4, tail_end="tuft", real_len=2),
      [("Este es el oso hormiguero gigante, que en realidad no es un oso.", "walk", "P:OSO HORMIGUERO"),
       ("Su lengua mide unos sesenta centímetros y puede sacarla unas ciento cincuenta veces por minuto.", "head", "D:LENGUA|~60 CM"),
       ("Come hasta treinta mil hormigas y termitas al día.", "eat", "D:AL DÍA|30.000 HORMIGAS"),
       ("No tiene dientes.", "side", "P:SIN DIENTES"),
       ("Camina apoyando los nudillos para proteger sus enormes garras.", "body", "P:CAMINA SOBRE NUDILLOS"),
       ("Su cola peluda le sirve de cobija cuando duerme.", "tail", "P:COLA COBIJA"),
       ("Vive en Centro y Sudamérica.", "orbit", "P:CENTRO Y SUDAMÉRICA"),
       ("¿Te imaginas comer treinta mil hormigas? " + END, "end", "P:¿TE LO IMAGINAS?")],
      "30.000 hormigas al día 🐜 El oso hormiguero gigante. #animales #curiosidades #naturaleza")

video("narval", "Narval", "ocean",
      fish(color=[0.45, 0.47, 0.5], belly=[0.9, 0.9, 0.9], pattern="spots", pcolor=[0.25, 0.27, 0.3], pscale=6, accent=[0.9, 0.88, 0.8],
           torso=[0.7, 1.8, 0.7], head=[0.5, 0.55, 0.5], snout_len=0.15, snout_r=0.35, eye=0.5, tail_len=1.4, tail_r=0.35,
           tail_fin="fluke", fins=0.6, real_len=5,
           parts=[dict(kind="curve", pair=False, pts=[[0, -0.9, 0.0], [0, -1.9, 0.05], [0, -3.0, 0.1]], r=0.06)]),
      [("Este es el narval, el unicornio del mar.", "walk", "P:NARVAL"),
       ("Su colmillo en realidad es un diente que puede medir hasta tres metros.", "head", "D:COLMILLO|HASTA 3 METROS"),
       ("Normalmente solo los machos lo tienen, y crece en forma de espiral.", "body", "P:DIENTE EN ESPIRAL"),
       ("Vive en las aguas heladas del Ártico.", "side", "P:ÁRTICO"),
       ("Come peces, calamares y camarones.", "eat", "P:PECES Y CALAMARES"),
       ("Puede bucear a más de mil quinientos metros de profundidad.", "tail", "D:BUCEA A|+1.500 METROS"),
       ("Su colmillo tiene millones de terminaciones nerviosas, así que podría sentir el agua.", "orbit", "P:COLMILLO SENSIBLE"),
       ("¿Sabías que los unicornios existen? " + END, "end", "P:¿LO SABÍAS?")],
      "El unicornio del mar existe 🦄🐋 #narval #artico #animales #curiosidades")

video("tiburon-ballena", "Tiburón ballena", "ocean",
      fish(color=[0.2, 0.27, 0.35], belly=[0.85, 0.85, 0.85], pattern="spots", pcolor=[0.9, 0.9, 0.9], pscale=5,
           torso=[0.85, 2.2, 0.75], head=[0.75, 0.6, 0.55], snout_len=0.1, snout_r=0.5, snout_drop=0.0, eye=0.45, tail_len=1.8,
           tail_r=0.4, fins=0.9, real_len=12),
      [("Este es el tiburón ballena, el pez más grande del mundo.", "walk", "P:TIBURÓN BALLENA"),
       ("Puede medir más de doce metros de largo.", "size", "D:LARGO|+12 METROS"),
       ("Sus manchas son únicas en cada individuo, como una huella digital.", "body", "P:MANCHAS ÚNICAS"),
       ("Aunque es gigante, se alimenta de plancton y peces muy pequeños.", "eat", "P:COME PLANCTON"),
       ("Su boca puede medir más de un metro de ancho.", "head", "D:BOCA|+1 METRO"),
       ("Es inofensivo para las personas.", "side", "P:INOFENSIVO"),
       ("Vive en mares tropicales de todo el mundo.", "orbit", "P:MARES TROPICALES"),
       ("¿Nadarías con uno? " + END, "end", "P:¿NADARÍAS CON UNO?")],
      "El pez más grande del mundo come plancton 🦈 #tiburonballena #oceano #animales #curiosidades")

video("pez-luna", "Pez luna", "ocean",
      fish(color=[0.62, 0.65, 0.68], belly=[0.85, 0.86, 0.88], torso=[0.4, 1.1, 1.25], head=[0.45, 0.5, 0.6], snout_len=0.05,
           snout_r=0.3, eye=0.5, fins=1.4, tail_len=0.2, tail_r=0.5, real_len=3,
           parts=[blob("torso", [0, 0.05, -1.4], [0.08, 0.35, 0.6])]),
      [("Este es el pez luna, uno de los peces óseos más pesados del mundo.", "walk", "P:PEZ LUNA"),
       ("Puede pesar más de dos toneladas.", "size", "D:PESO|+2 TONELADAS"),
       ("Parece que no tiene cola: su cuerpo termina en una especie de timón.", "side", "P:SIN COLA"),
       ("Una hembra puede poner hasta trescientos millones de huevos, más que cualquier otro vertebrado.", "body", "D:HUEVOS|300 MILLONES"),
       ("Le gusta flotar de lado en la superficie para calentarse al sol.", "head", "P:TOMA SOL"),
       ("Come sobre todo medusas.", "eat", "P:COME MEDUSAS"),
       ("Nada moviendo sus dos aletas grandes, una arriba y otra abajo.", "orbit", "P:NADA CON 2 ALETAS"),
       ("¿Habías visto un pez tan raro? " + END, "end", "P:¿HABÍAS VISTO UNO?")],
      "300 millones de huevos 🐟 El pez luna. #pezluna #molamola #oceano #curiosidades")

video("equidna", "Equidna", "forest",
      quad(color=[0.3, 0.2, 0.13], fur=True, accent=[0.92, 0.86, 0.7], torso=[0.6, 0.9, 0.5], leg_len=0.25, leg_r=0.15,
           neck_len=0.05, head=[0.25, 0.3, 0.25], snout_len=0.5, snout_r=0.1, ears="none", tail_len=0.0, real_len=0.45,
           parts=[dict(kind="spikes", rows=[-0.6, -0.3, 0.0, 0.3, 0.6], n=9, size=0.3)]),
      [("Este es el equidna, un mamífero que pone huevos.", "walk", "P:EQUIDNA"),
       ("Está cubierto de púas, como un erizo, pero no son parientes.", "body", "P:PÚAS"),
       ("No tiene dientes y atrapa hormigas con su lengua pegajosa.", "head", "P:SIN DIENTES"),
       ("Junto al ornitorrinco, son los únicos mamíferos que ponen huevos.", "side", "P:PONE HUEVOS"),
       ("Usa su hocico para detectar las señales eléctricas de sus presas.", "eat", "P:SENSOR ELÉCTRICO"),
       ("Su cría se llama puggle y crece dentro de una bolsa.", "orbit", "P:SU CRÍA: PUGGLE"),
       ("Puede vivir más de cuarenta y cinco años.", "sunset", "D:VIVE|+45 AÑOS"),
       ("Vive en Australia y Nueva Guinea. " + END, "end", "P:AUSTRALIA")],
      "Un mamífero con púas que pone huevos 🦔 #equidna #australia #animales #curiosidades")

video("kiwi", "Kiwi", "forest",
      bird(dict(len=1.0, r=0.07, color=[0.85, 0.75, 0.6], down=25),
           color=[0.42, 0.3, 0.18], fur=True, torso=[0.6, 0.75, 0.6], pitch=-5, leg_len=0.35, leg_r=0.13,
           leg_color=[0.75, 0.65, 0.5], neck_len=0.1, neck_up=30, neck_r=0.35, head=[0.25, 0.3, 0.25], tail_len=0.0, real_len=0.45),
      [("Este es el kiwi, el ave nacional de Nueva Zelanda.", "walk", "P:KIWI"),
       ("No puede volar, y sus alas miden apenas unos centímetros.", "side", "P:NO PUEDE VOLAR"),
       ("Su huevo es enorme: pesa cerca de una quinta parte del cuerpo de la madre.", "body", "D:HUEVO|20% DE SU PESO"),
       ("Es la única ave con las fosas nasales en la punta del pico.", "head", "P:NARIZ EN LA PUNTA"),
       ("Usa su olfato para encontrar gusanos e insectos bajo la tierra.", "eat", "P:CAZA CON EL OLFATO"),
       ("Sus plumas parecen pelo.", "orbit", "P:PLUMAS COMO PELO"),
       ("Es nocturno, así que sale a buscar comida de noche.", "sunset", "P:NOCTURNO"),
       ("¿Sabías que la fruta se llama así por esta ave? " + END, "end", "P:¿LO SABÍAS?")],
      "El ave con nariz en la punta del pico 🥝 #kiwi #nuevazelanda #aves #curiosidades")

video("casuario", "Casuario", "jungle",
      bird(dict(len=0.4, r=0.1, color=[0.2, 0.2, 0.2], down=15),
           color=[0.05, 0.05, 0.06], fur=True, accent=[0.6, 0.45, 0.25], pcolor=[0.15, 0.35, 0.85], torso=[0.6, 0.85, 0.75],
           pitch=-15, leg_len=1.2, leg_r=0.2, leg_color=[0.45, 0.42, 0.38], neck_len=1.0, neck_up=70, neck_r=0.18,
           head=[0.22, 0.3, 0.22], wings=0.3, tail_len=0.3, tail_r=0.15, tail_end="feathers", real_len=1.7,
           parts=[blob("head", [0, 0.0, 0.32], [0.12, 0.3, 0.3], "accent"), blob("neck", [0, -0.5, 0.85], [0.22, 0.22, 0.4], "pattern")]),
      [("Este es el casuario, considerado una de las aves más peligrosas del mundo.", "walk", "P:CASUARIO"),
       ("Puede medir casi dos metros de alto.", "size", "D:ALTURA|~1,8 METROS"),
       ("En cada pata tiene una garra como daga de unos doce centímetros.", "side", "D:GARRA|~12 CM"),
       ("Sobre la cabeza tiene una cresta dura llamada casco.", "head", "P:CASCO EN LA CABEZA"),
       ("Puede correr a unos cincuenta kilómetros por hora.", "body", "D:VELOCIDAD|~50 KM/H"),
       ("Come sobre todo frutos, y así ayuda a sembrar la selva.", "eat", "P:COME FRUTOS"),
       ("Los machos son los que incuban los huevos y cuidan a las crías.", "orbit", "P:PAPÁS CUIDADORES"),
       ("Vive en Australia y Nueva Guinea. ¿Te acercarías a uno? " + END, "end", "P:¿TE ACERCARÍAS?")],
      "Una de las aves más peligrosas del mundo ⚠️ #casuario #aves #animales #curiosidades")

video("ballena-azul", "Ballena azul", "ocean",
      fish(color=[0.3, 0.4, 0.55], belly=[0.75, 0.8, 0.85], pattern="spots", pcolor=[0.45, 0.55, 0.65], pscale=6,
           torso=[0.7, 2.6, 0.65], head=[0.6, 0.8, 0.5], snout_len=0.3, snout_r=0.4, snout_drop=0.05, eye=0.35, tail_len=1.8,
           tail_r=0.35, tail_fin="fluke", fins=0.7, real_len=30),
      [("Esta es la ballena azul, el animal más grande que ha existido.", "walk", "P:BALLENA AZUL"),
       ("Puede medir unos treinta metros de largo.", "size", "D:LARGO|~30 METROS"),
       ("Puede pesar más de ciento cincuenta toneladas.", "body", "D:PESO|+150 TONELADAS"),
       ("Su corazón pesa unos ciento ochenta kilos.", "head", "D:CORAZÓN|~180 KG"),
       ("Aun así, come diminutos camarones llamados kril, varias toneladas al día.", "eat", "P:COME KRIL"),
       ("Sus llamadas pueden escucharse a cientos de kilómetros.", "tail", "P:SE ESCUCHA A KILÓMETROS"),
       ("Estuvo a punto de desaparecer por la caza, pero hoy está protegida.", "orbit", "P:PROTEGIDA"),
       ("¿Te imaginas nadar junto a ella? " + END, "end", "P:¿TE LO IMAGINAS?")],
      "El animal más grande que ha existido 🐋 #ballenaazul #oceano #animales #curiosidades")

video("arsinoiterio", "Arsinoiterio", "desert",
      quad(color=[0.45, 0.4, 0.36], accent=[0.6, 0.55, 0.48], torso=[0.8, 1.35, 0.8], leg_len=0.75, leg_r=0.28, neck_len=0.2,
           neck_r=0.5, head=[0.4, 0.6, 0.42], snout_len=0.45, snout_r=0.3, tail_len=0.3, tail_r=0.1, real_len=3,
           parts=[horn(0.18, -0.95, 0.3, 1.1, 30, pair=True, splay=8), horn(0.15, -0.25, 0.4, 0.3, 0, pair=True)]),
      [("Este es el arsinoiterio, un animal con dos enormes cuernos en la nariz.", "walk", "P:ARSINOITERIO"),
       ("Sus cuernos crecían uno al lado del otro y eran huecos por dentro.", "head", "P:CUERNOS HUECOS"),
       ("Era del tamaño de un rinoceronte grande, de unos tres metros de largo.", "size", "D:LARGO|~3 METROS"),
       ("Aunque parece un rinoceronte, era pariente lejano de los elefantes.", "side", "P:PARIENTE DEL ELEFANTE"),
       ("Comía hojas y plantas duras.", "eat", "P:HERBÍVORO"),
       ("Vivió en lo que hoy es Egipto, cuando ahí había selvas y pantanos.", "orbit", "P:EGIPTO"),
       ("Vivió hace unos treinta millones de años.", "sunset", "D:VIVIÓ HACE|~30 M AÑOS"),
       ("Su nombre viene de Arsínoe, una reina de Egipto. " + END, "end", "P:NOMBRE DE REINA")],
      "Dos cuernos gigantes en la nariz 🦏 #arsinoitherium #prehistoria #egipto #curiosidades")

video("andrewsarchus", "Andrewsarchus", "desert",
      quad(color=[0.35, 0.28, 0.22], fur=True, torso=[0.7, 1.3, 0.7], leg_len=0.9, leg_r=0.2, neck_len=0.4, neck_up=15, neck_r=0.4,
           head=[0.45, 0.9, 0.45], snout_len=0.7, snout_r=0.3, tail_len=1.0, tail_r=0.15, real_len=3.5),
      [("Este es el andrewsarchus, un misterioso mamífero de hace unos cuarenta millones de años.", "walk", "P:ANDREWSARCHUS"),
       ("Solo conocemos su cráneo, que mide unos ochenta y tres centímetros.", "head", "D:CRÁNEO|83 CM"),
       ("Por eso muchos lo imaginan como un enorme depredador.", "roar", "P:¿DEPREDADOR?"),
       ("Pero probablemente era omnívoro, como un jabalí gigante.", "side", "P:¿OMNÍVORO?"),
       ("Su cráneo se encontró en Mongolia en mil novecientos veintitrés.", "body", "D:HALLADO EN|1923"),
       ("Estudios recientes lo relacionan con los antiguos parientes de hipopótamos y ballenas.", "orbit", "P:PARIENTE LEJANO"),
       ("Su cuerpo sigue siendo un misterio para la ciencia.", "sunset", "P:UN MISTERIO"),
       ("¿Cómo te lo imaginas tú? " + END, "end", "P:¿CÓMO TE LO IMAGINAS?")],
      "Solo conocemos su cráneo 💀 #andrewsarchus #prehistoria #misterio #curiosidades")

video("megalania", "Megalania", "desert",
      quad(color=[0.4, 0.42, 0.3], belly=[0.7, 0.66, 0.52], pattern="spots", pcolor=[0.2, 0.2, 0.14], pscale=5,
           torso=[0.6, 1.3, 0.45], leg_len=0.35, leg_r=0.16, neck_len=0.5, neck_up=5, neck_r=0.3, head=[0.3, 0.5, 0.25],
           snout_len=0.45, snout_r=0.2, ears="none", tail_len=2.6, tail_r=0.3, real_len=5),
      [("Esta es la megalania, un lagarto gigante de Australia.", "walk", "P:MEGALANIA"),
       ("Pudo medir más de cinco metros de largo.", "size", "D:LARGO|+5 METROS"),
       ("Era pariente del dragón de Komodo, pero mucho más grande.", "side", "P:PARIENTE DEL KOMODO"),
       ("Algunos científicos creen que, como su pariente, tenía glándulas venenosas.", "head", "P:¿VENENOSA?"),
       ("Fue uno de los depredadores más grandes de Australia.", "roar", "P:SUPERDEPREDADOR"),
       ("Usaba su cola larga y fuerte para equilibrarse.", "tail", "P:COLA FUERTE"),
       ("Desapareció hace unos cuarenta mil años, cuando ya habían llegado los humanos.", "sunset", "D:EXTINTA HACE|~40.000 AÑOS"),
       ("¿Te acercarías a una? " + END, "end", "P:¿TE ACERCARÍAS?")],
      "Un dragón de Komodo gigante 🦎 #megalania #australia #prehistoria #curiosidades")

video("ictiosaurio", "Ictiosaurio", "ocean",
      fish(color=[0.35, 0.45, 0.55], belly=[0.82, 0.84, 0.86], torso=[0.6, 1.5, 0.6], head=[0.4, 0.5, 0.4], snout_len=1.0,
           snout_r=0.14, snout_drop=0.0, eye=1.6, tail_len=1.4, tail_r=0.3, fins=0.8, real_len=2),
      [("Este es el ictiosaurio, un reptil marino que parecía un delfín.", "walk", "P:ICTIOSAURIO"),
       ("No era un dinosaurio ni un pez, sino un reptil que volvió al mar.", "side", "P:REPTIL MARINO"),
       ("Algunas especies tenían los ojos más grandes de cualquier vertebrado conocido.", "head", "P:OJOS GIGANTES"),
       ("No ponía huevos: sus crías nacían vivas dentro del agua.", "body", "P:CRÍAS VIVAS"),
       ("Cazaba peces y calamares.", "eat", "P:PECES Y CALAMARES"),
       ("Respiraba aire, así que subía a la superficie como las ballenas.", "tail", "P:RESPIRABA AIRE"),
       ("Vivió en la época de los dinosaurios, hace unos doscientos millones de años.", "sunset", "D:VIVIÓ HACE|~200 M AÑOS"),
       ("¿Sabías que había reptiles con forma de delfín? " + END, "end", "P:¿LO SABÍAS?")],
      "Un reptil con forma de delfín 🐬 #ictiosaurio #prehistoria #oceano #curiosidades")

video("hipopotamo", "Hipopótamo", "river",
      quad(color=[0.45, 0.38, 0.38], belly=[0.7, 0.5, 0.5], torso=[0.95, 1.5, 0.85], leg_len=0.45, leg_r=0.3, neck_len=0.2,
           neck_r=0.6, head=[0.55, 0.6, 0.45], snout_len=0.55, snout_r=0.45, snout_drop=0.15, eye=0.7, tail_len=0.3,
           tail_r=0.08, real_len=4.5),
      [("Este es el hipopótamo, y aunque parece tranquilo, es uno de los animales más peligrosos de África.", "walk", "P:HIPOPÓTAMO"),
       ("Puede pesar más de tres toneladas.", "size", "D:PESO|+3 TONELADAS"),
       ("Sus colmillos pueden medir unos cincuenta centímetros.", "head", "D:COLMILLOS|~50 CM"),
       ("Puede abrir la boca muchísimo para mostrar quién manda.", "roar", "P:¡QUÉ BOCA!"),
       ("Su piel produce un líquido rojizo que funciona como protector solar.", "body", "P:PROTECTOR SOLAR NATURAL"),
       ("No sabe nadar: camina o rebota por el fondo del río.", "side", "P:NO NADA, CAMINA"),
       ("De noche sale a comer pasto, hasta unos cuarenta kilos.", "eat", "D:COME|~40 KG DE PASTO"),
       ("Sus parientes vivos más cercanos son las ballenas. " + END, "end", "P:PARIENTE DE LA BALLENA")],
      "El hipopótamo no sabe nadar 🦛 #hipopotamo #africa #animales #curiosidades")


if __name__ == "__main__":
    for v in V:
        d = os.path.join(ROOT, "videos", v["id"])
        os.makedirs(d, exist_ok=True)
        json.dump(v, open(os.path.join(d, "spec.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    words = [len(" ".join(s["text"] for s in v["segments"]).split()) for v in V]
    chars = [len(" ".join(s["text"] for s in v["segments"])) for v in V]
    print(len(V), "videos; words min/avg/max", min(words), sum(words) // len(words), max(words), "; total chars", sum(chars))
