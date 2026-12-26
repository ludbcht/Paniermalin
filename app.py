#!/usr/bin/env python3
"""Panier Malin : le programme du site, en un seul fichier (fabriqué par publier.py)."""
import sys
import types


def _module(nom, source):
    m = types.ModuleType(nom)
    sys.modules[nom] = m
    exec(compile(source, nom + ".py", "exec"), m.__dict__)


_module('appareils', r'''"""Appareils de cuisine : lesquels une recette exige, d'après son titre et ses étapes (le texte des étapes n'est pas gardé)."""
import re

NOMS = {"four": "Four", "airfryer": "Air Fryer", "cookeo": "Cookeo ou multicuiseur", "autocuiseur": "Cocotte-minute", "robot": "Robot cuiseur (Thermomix…)",
        "mixeur": "Mixeur ou blender", "micro": "Micro-ondes", "friteuse": "Friteuse à huile", "barbecue": "Barbecue ou plancha"}
_x = lambda m: re.compile(m, re.I)
AIR = _x(r"air ?-?fryer|friteuse (?:à|a|sans) (?:air|huile)|actifry")
COOKEO = _x(r"cookeo|multi-?cuiseur|instant pot")
AUTO = _x(r"cocotte[- ]minute|autocuiseur")
ROBOT = _x(r"thermomix|companion|monsieur cuisine|cook expert|robot cuiseur|robot de cuisine")
FOUR = _x(r"(?<!petits )(?<!petit )\bfour\b(?! à micro| micro)|enfourne")
MIXEUR = _x(r"\bmix(?:er|ez|é|és|ée|ées|eur|ant|e)\b|\bblender\b")
BBQ = _x(r"(?<!sauce )(?<!sauces )(?<!saveur )\bbarbecue\b|\bplancha\b")
SANS_FOUR = _x(r"four ou (?:à|dans|sur) (?:la |une )?poêle|poêle ou (?:au|dans le) four|sans four")
SANS_MIXEUR = _x(r"(?:hach|écras|coup)\w+ ou mix|mix\w+ ou (?:hach|écras|coup)|si vous (?:le )?(?:souhaitez|voulez|préférez)[^.]{0,30}mix|mix\w*[^.]{0,30}\(?facultatif")


def exiges(titre, etapes):
    """Groupes d'appareils nécessaires ; un seul par groupe suffit : [["four"], ["mixeur"]], [["barbecue", "four"]]."""
    t, tout = titre or "", "%s . %s" % (titre or "", etapes or "")
    if AIR.search(t):                                     # la recette est écrite pour cet appareil
        r = [["airfryer"]]
    elif COOKEO.search(t):
        r = [["cookeo"]]
    elif ROBOT.search(t):
        return [["robot"]]                                # il mixe aussi
    else:
        r, four = [], FOUR.search(tout) and not SANS_FOUR.search(tout)
        if BBQ.search(tout) and (BBQ.search(t) or not (four or re.search("poêle|casserole", tout, re.I))):
            r.append(["barbecue", "four"] if four else ["barbecue"])
        elif four:
            r.append(["airfryer", "four"] if AIR.search(tout) else ["four"])
        elif AIR.search(tout):
            r.append(["airfryer"])
        if AUTO.search(tout) or COOKEO.search(tout):
            r.append(["autocuiseur", "cookeo"])
        if re.search(r"(?<!ou )(?:dans|à) (?:une |la |votre )friteuse(?! ?(?:à|a|sans) )", tout, re.I):
            r.append(["friteuse"])
        if re.search(r"micro-?ondes?", t, re.I):
            r.append(["micro"])
    if MIXEUR.search(tout) and not SANS_MIXEUR.search(tout):
        r.append(["mixeur", "robot"])
    return r


def manquants(exigences, possedes):
    """Ce qu'il manque, en clair ; possedes None : rien n'a été choisi, tout est permis."""
    return [] if possedes is None else [" ou ".join(NOMS[a] for a in g) for g in exigences or [] if not set(g) & set(possedes)]
''')


_module('nutrition', r'''"""Calories des ingrédients et repère pour maigrir. Valeurs moyennes, arrondies : ce sont des estimations."""

# kcal pour 100 g (ou 100 ml), aliment cru ou sec, tel qu'il est pesé dans la recette.
# Volailles entières et cuisses, moules : la valeur tient compte des os et des coquilles.
KCAL = {k: int(v) for k, v in (x.split("=") for x in """
pomme_de_terre=80 carotte=40 oignon=40 echalote=70 ail=130 poireau=30 courgette=17 aubergine=25 tomate=19 tomate_cerise=22 poivron=27
champignon=22 brocoli=33 chou_fleur=25 epinard=25 haricot_vert=30 petit_pois=80 salade=15 concombre=14 avocat=120 courge=30 chou=28
endive=16 celeri=16 celeri_rave=38 citron=20 citron_vert=20 pomme=50 banane=62 persil=40 basilic=30 gingembre=70 navet=25 patate_douce=86
chou_autre=30 poulet_filet=110 poulet_cuisse=135 poulet_entier=120 boeuf_hache=200 boeuf_steak=150 porc_saute=160 porc_cote=190
porc_filet=120 lardon=280 jambon=115 chair_saucisse=300 saucisse=290 merguez=290 chorizo=430 dinde=110 boeuf_mijoter=170 veau=130
agneau=220 canard=200 jambon_cru=240 saumon=200 saumon_fume=180 cabillaud=78 thon=115 crevette=85 moule=25 saint_jacques=80 oeuf=125
lait=46 beurre=745 creme_liquide=290 creme_epaisse=300 fromage_rape=370 parmesan=400 mozzarella=245 feta=265 chevre=290 yaourt=60
mascarpone=400 ricotta=150 reblochon=330 comte=415 spaghetti=355 pates=355 lasagne=355 gnocchi=165 nouille=350 riz=350 semoule=355
lentille=340 pois_chiche=120 haricot_rouge=105 haricot_blanc=100 mais=90 tomate_pelee=22 coulis_tomate=35 concentre_tomate=90
lait_coco=190 olive=150 bouillon=230 bouillon_legume=230 chapelure=360 pate_brisee=440 pate_feuilletee=400 pate_pizza=265 pain_mie=265
baguette=265 wrap=310 farine=350 sucre=400 sucre_vanille=400 levure=150 maizena=355 chocolat=540 miel=320 huile_olive=820
huile_tournesol=820 vinaigre=20 vinaigre_balsamique=100 moutarde=150 sauce_soja=60 vin_blanc=70 vin_rouge=75 noix=680 amande=620
beurre_cacahuete=610 tofu=130 sel=0 poivre=0 curry=320 cumin=370 paprika=280 herbes=270 thym=100 laurier=0 muscade=500 cannelle=250
coriandre=25 avoine=370 confiture=250 fromage_blanc=75 orange=33 kiwi=50 compote=52 clementine=36 ciboulette=30 girofle=0 piment=40 curcuma=310
""".split())}
KCAL.update(mayonnaise=700, ketchup=105, camembert=285, cheddar=300, sesame=600, pignon=690, raisin_sec=300, asperge=22, saint_jacques=80)
KCAL.update(beurre_cacahuete=610, bechamel=95, epice_mexicaine=300, garam=350, ras_el_hanout=330, quatre_epice=330, estragon=290, capre=25, cannelloni=355,
            harissa=90, betterave=43, gouda=350, pois_casse=340, anchois=200, nuoc_mam=60, vache_qui_rit=240, sauce_bolognaise=85, roquefort=365, cornichon=15,
            pesto=450, pruneau=240, roquette=25, fruit_de_mer=75, mangue=65, biere=40, maroilles=340, munster=335, raclette=350, polenta=355, surimi=95,
            abricot_sec=240, sriracha=100, tabasco=12, sauce_barbecue=150, haricot_plat=30, edamame=130, porto=150)
KCAL.update(chou_bruxelles=40, marron=170, pancetta=350, jambon_cru=240, fourme=350, ananas=30, st_moret=230, cancoillotte=130, cognac=230, graine_courge=570,
            sirop_erable=265, mimolette=340, boursin=400, burrata=260, sardine=210, maquereau=190, tomate_sechee=170, pain_burger=275, galette_sarrasin=190,
            brick=300, hache_vegetal=180, tomme=360, brie=330, creme_balsamique=170, teriyaki=95, mache=20, julienne_legume=30)

ACTIVITES = {"sedentaire": 1.2, "leger": 1.375, "actif": 1.55, "tres_actif": 1.725}
PARTS = {"petit déjeuner": .20, "collation": .10}
PART_REPAS = .35                                         # un repas complet : plat, accompagnement, pain, dessert
JOUR_MOYEN = 2000                                         # repère moyen d'un adulte, quand aucun objectif n'est fixé
FECULENTS = set("""pomme_de_terre patate_douce spaghetti pates lasagne gnocchi nouille riz semoule lentille pois_chiche haricot_rouge
haricot_blanc mais pate_brisee pate_feuilletee pate_pizza pain_mie baguette wrap farine cannelloni polenta pois_casse pain_burger galette_sarrasin marron""".split())
PAS_LEGUMES = FECULENTS | set("ail gingembre citron citron_vert echalote pomme banane orange kiwi clementine avocat ananas mangue".split())
PART_PLAT = .30                                           # un plat principal ; le reste : petit déjeuner, fruits, laitages, pain


def repere(p):
    """{'imc', 'jour', 'plat', 'note'} ; 'refus' à la place quand maigrir n'est pas indiqué. None sans objectif."""
    if not p or not p.get("maigrir"):
        return None
    imc = p["poids"] / (p["taille"] / 100) ** 2
    if p["age"] < 18:
        return {"refus": "Avant 18 ans, un régime se décide avec un médecin : le site ne calcule pas d'objectif."}
    if imc < 18.5:
        return {"refus": "Avec ce poids et cette taille, vous êtes déjà sous la zone de poids recommandée : le site ne propose pas de "
                         "maigrir. Parlez-en à votre médecin si votre poids vous préoccupe."}
    # Mifflin-St Jeor ; sans indication de sexe, moyenne des deux formules
    repos = 10 * p["poids"] + 6.25 * p["taille"] - 5 * p["age"] + {"h": 5, "f": -161}.get(p["sexe"], -78)
    depense = repos * ACTIVITES[p["activite"]]
    baisse = min(500, depense * (.2 if imc >= 25 else .1))
    plancher = max(repos, {"h": 1500, "f": 1200}.get(p["sexe"], 1350))   # jamais sous les besoins du corps au repos
    jour = min(depense, max(depense - baisse, plancher))
    note = ""
    if imc < 25:
        note = "Votre poids est déjà dans la zone recommandée : l'objectif reste volontairement léger."
    elif imc >= 35 or p["age"] >= 65:
        note = "Dans votre situation, faites valider cet objectif par votre médecin."
    return {"imc": round(imc, 1), "jour": round(jour / 10) * 10, "plat": round(jour * PART_PLAT / 10) * 10, "note": note}
''')


_module('matins', r'''"""Petits déjeuners et collations fournis avec le site, pour une personne."""

VERSION = 1
PETIT_DEJ, COLLATION = "petit déjeuner", "collation"
_IDEES = """
pd-porridge|petit déjeuner|Porridge à la banane|7|50 g de flocons d'avoine;20 cl de lait;0,5 banane|Faites cuire l'avoine dans le lait 5 minutes en remuant, puis ajoutez la banane en rondelles.
pd-tartines|petit déjeuner|Tartines beurre et confiture|5|3 tranches de pain de mie;10 g de beurre;20 g de confiture|Faites griller le pain, puis tartinez.
pd-fromage-blanc|petit déjeuner|Fromage blanc, avoine et miel|3|200 g de fromage blanc;30 g de flocons d'avoine;10 g de miel|Mélangez et laissez reposer quelques minutes pour attendrir l'avoine.
pd-yaourt-pomme|petit déjeuner|Yaourt, pomme et noix|5|1 yaourt;1 pomme;15 g de noix;20 g de flocons d'avoine|Coupez la pomme en dés et mélangez le tout.
pd-oeufs|petit déjeuner|Œufs brouillés et pain grillé|10|2 oeufs;2 tranches de pain de mie;5 g de beurre|Remuez les œufs à feu doux dans le beurre et servez sur le pain grillé.
pd-avocat|petit déjeuner|Toasts à l'avocat|7|2 tranches de pain de mie;0,5 avocat;1 cuillère à café de jus de citron|Écrasez l'avocat avec le citron, puis étalez-le sur le pain grillé.
pd-orange|petit déjeuner|Fromage blanc, orange et amandes|5|200 g de fromage blanc;1 orange;15 g d'amandes|Coupez l'orange en morceaux et parsemez d'amandes.
pd-pancake|petit déjeuner|Pancake avoine et banane|12|40 g de flocons d'avoine;1 oeuf;0,5 banane|Mixez ou écrasez le tout, puis faites cuire comme une petite crêpe épaisse.
pd-comte|petit déjeuner|Pain, comté et pomme|3|2 tranches de pain de mie;25 g de comté;1 pomme|Servez le comté en fines tranches sur le pain.
pd-kiwi|petit déjeuner|Yaourt, kiwi et avoine|4|1 yaourt;1 kiwi;40 g de flocons d'avoine;10 g de miel|Coupez le kiwi en dés et mélangez.
co-pomme|collation|Pomme et amandes|2|1 pomme;15 g d'amandes|
co-yaourt|collation|Yaourt au miel|1|1 yaourt;10 g de miel|
co-banane|collation|Banane|1|1 banane|
co-fromage-blanc|collation|Fromage blanc et confiture|1|100 g de fromage blanc;15 g de confiture|
co-chocolat|collation|Pain et chocolat noir|1|1 tranche de pain de mie;10 g de chocolat noir|
co-orange|collation|Orange et noix|2|1 orange;10 g de noix|
co-compote|collation|Compote et fromage blanc|1|1 pot de compote;100 g de fromage blanc|
co-clementines|collation|Deux clémentines et amandes|2|2 clémentines;10 g d'amandes|
co-oeuf|collation|Œuf dur et carotte à croquer|10|1 oeuf;1 carotte|Faites cuire l'œuf 9 minutes dans l'eau bouillante.
co-comte|collation|Pomme et comté|2|1 pomme;15 g de comté|
"""


def recettes():
    res = {}
    for ligne in _IDEES.strip().splitlines():
        i, type_, titre, temps, ing, conseil = ligne.split("|")
        res[i] = {"id": i, "titre": titre, "url": "", "site": "Panier Malin", "image": "", "portions": 1, "temps": int(temps), "note": None,
                  "type": type_, "ingredients": ing.split(";"), "conseil": conseil, "favori": False}
    return res
''')


_module('complements', r'''"""Ce qui complète un plat : féculent, légumes, pain, fruit ou laitage. Quantités pour une personne."""

VERSION = 2
TYPE = "complément"
GROUPES = ("féculent", "légumes", "pain", "dessert")
_IDEES = """
cp-riz|féculent|Riz|60 g de riz
cp-riz-grand|féculent|Grande portion de riz|90 g de riz
cp-pates|féculent|Pâtes|70 g de pâtes
cp-pates-grand|féculent|Grande portion de pâtes|100 g de pâtes
cp-pdt|féculent|Pommes de terre vapeur|250 g de pommes de terre
cp-semoule|féculent|Semoule|60 g de semoule
cp-lentilles|féculent|Lentilles|60 g de lentilles
cp-haricots|légumes|Haricots verts|150 g de haricots verts;5 g de beurre
cp-brocoli|légumes|Brocoli|150 g de brocoli;1 cuillère à café d'huile d'olive
cp-salade|légumes|Salade verte|75 g de salade;1 cuillère à café d'huile d'olive;1 cuillère à café de vinaigre
cp-carottes|légumes|Carottes râpées|130 g de carottes;1 cuillère à café d'huile d'olive;1 cuillère à café de vinaigre
cp-petits-pois|légumes|Petits pois|130 g de petits pois;5 g de beurre
cp-epinards|légumes|Épinards|150 g d'épinards;5 g de beurre
cp-concombre|légumes|Concombre au yaourt|120 g de concombre;40 g de yaourt
cp-pain|pain|1 tranche de pain|1 tranche de pain de mie
cp-pain-2|pain|2 tranches de pain|2 tranches de pain de mie
cp-pomme|dessert|Pomme|1 pomme
cp-banane|dessert|Banane|1 banane
cp-orange|dessert|Orange|1 orange
cp-kiwi|dessert|Kiwi|1 kiwi
cp-clementines|dessert|Deux clémentines|2 clémentines
cp-yaourt|dessert|Yaourt nature|1 yaourt
cp-yaourt-miel|dessert|Yaourt au miel|1 yaourt;10 g de miel
cp-fromage-blanc|dessert|Fromage blanc|100 g de fromage blanc
cp-compote|dessert|Compote|1 pot de compote
"""
CUISSON = {i: (int(mn), conseil) for i, mn, conseil in (x.split("|") for x in """
cp-riz|11|Dans un grand volume d'eau bouillante salée. Vérifiez le temps du paquet.
cp-riz-grand|11|Dans un grand volume d'eau bouillante salée. Vérifiez le temps du paquet.
cp-pates|10|Dans un grand volume d'eau bouillante salée. Vérifiez le temps du paquet.
cp-pates-grand|10|Dans un grand volume d'eau bouillante salée. Vérifiez le temps du paquet.
cp-pdt|20|En morceaux, à la vapeur ou à l'eau : prêt quand la lame d'un couteau s'enfonce sans effort.
cp-semoule|5|Versez le même volume d'eau bouillante, couvrez hors du feu, puis égrenez à la fourchette.
cp-lentilles|25|Départ à l'eau froide, puis petits bouillons. Salez à la fin.
cp-haricots|10|Encore surgelés, dans l'eau bouillante salée, puis ajoutez le beurre.
cp-brocoli|8|En petits bouquets, à la vapeur : il doit rester un peu ferme.
cp-petits-pois|8|Dans l'eau bouillante salée, puis ajoutez le beurre.
cp-epinards|10|À la poêle, à feu moyen, jusqu'à ce que l'eau soit évaporée.
""".strip().splitlines())}
LAITAGES = {"cp-yaourt", "cp-yaourt-miel", "cp-fromage-blanc"}


def recettes():
    res = {}
    for ligne in _IDEES.strip().splitlines():
        i, groupe, titre, ing = ligne.split("|")
        res[i] = {"id": i, "titre": titre, "url": "", "site": "Panier Malin", "image": "", "portions": 1, "temps": 0, "note": None,
                  "type": TYPE, "groupe": groupe, "ingredients": ing.split(";"), "favori": False,
                  "minutes": CUISSON.get(i, (0, ""))[0], "conseil": CUISSON.get(i, (0, ""))[1]}
    return res
''')


_module('qr', r'''"""Petit générateur de QR code (octets, correction L, 106 caractères maximum), sans dépendance."""

VERSIONS = {1: (19, 7, 0), 2: (34, 10, 18), 3: (55, 15, 22), 4: (80, 20, 26), 5: (108, 26, 30)}   # données, correction, motif d'alignement
MASQUES = [lambda l, c: (l + c) % 2 == 0, lambda l, c: l % 2 == 0, lambda l, c: c % 3 == 0, lambda l, c: (l + c) % 3 == 0,
           lambda l, c: (l // 2 + c // 3) % 2 == 0, lambda l, c: l * c % 2 + l * c % 3 == 0, lambda l, c: (l * c % 2 + l * c % 3) % 2 == 0,
           lambda l, c: ((l + c) % 2 + l * c % 3) % 2 == 0]


def _mul(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        a = a << 1 ^ (0x11d if a & 0x80 else 0)
        b >>= 1
    return r


def _correction(donnees, n):
    gen, x = [1], 1
    for _ in range(n):                                    # produit des (X - 2^i)
        gen = [a ^ _mul(b, x) for a, b in zip(gen + [0], [0] + gen)]
        x = _mul(x, 2)
    reste = list(donnees) + [0] * n
    for i in range(len(donnees)):
        f = reste[i]
        for j, g in enumerate(gen):
            reste[i + j] ^= _mul(g, f)
    return reste[-n:]


def matrice(texte):
    octets = texte.encode()
    v = next((k for k, (d, _, _) in VERSIONS.items() if len(octets) + 2 <= d), None)
    if not v:
        raise ValueError("Texte trop long pour ce QR code")
    nd, nc, al = VERSIONS[v]
    bits = "0100" + format(len(octets), "08b") + "".join(format(o, "08b") for o in octets) + "0000"
    mots = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    mots += [0xEC if k % 2 == 0 else 0x11 for k in range(nd - len(mots))]
    flux = "".join(format(o, "08b") for o in mots + _correction(mots, nc)) + "0" * 7
    t = 17 + 4 * v
    fixe = [[None] * t for _ in range(t)]
    for l0, c0 in ((0, 0), (0, t - 7), (t - 7, 0)):       # trois repères et leur marge
        for l in range(-1, 8):
            for c in range(-1, 8):
                if 0 <= l0 + l < t and 0 <= c0 + c < t:
                    d = max(abs(l - 3), abs(c - 3))
                    fixe[l0 + l][c0 + c] = d in (0, 1, 3)
    if al:
        for l in range(-2, 3):
            for c in range(-2, 3):
                fixe[al + l][al + c] = max(abs(l), abs(c)) != 1
    for k in range(8, t - 8):
        fixe[6][k] = fixe[k][6] = k % 2 == 0
    fixe[t - 8][8] = True
    format_ = [(8, c) for c in (0, 1, 2, 3, 4, 5, 7, 8)] + [(l, 8) for l in (7, 5, 4, 3, 2, 1, 0)]
    copie = [(t - 1 - k, 8) for k in range(7)] + [(8, t - 8 + k) for k in range(8)]
    for l, c in format_ + copie:
        fixe[l][c] = False
    cases, monte = [], True
    for c in (x for x in range(t - 1, 0, -2)):
        c -= c <= 6
        for l in (range(t - 1, -1, -1) if monte else range(t)):
            cases += [(l, k) for k in (c, c - 1) if fixe[l][k] is None]
        monte = not monte
    meilleur = None
    for n, masque in enumerate(MASQUES):
        m = [list(x) for x in fixe]
        for (l, c), b in zip(cases, flux):
            m[l][c] = (b == "1") != masque(l, c)
        code = reste = (1 << 3 | n) << 10
        for k in range(14, 9, -1):
            if reste >> k & 1:
                reste ^= 0x537 << (k - 10)
        code = (code | reste) ^ 0x5412
        for k in range(15):
            b = bool(code >> (14 - k) & 1)
            for l, c in (format_[k], copie[k]):
                m[l][c] = b
        note = 0
        for g in (m, list(zip(*m))):
            for x in g:
                s = "".join("1" if y else "0" for y in x)
                note += sum(s[i:i + 5] in ("00000", "11111") for i in range(t - 4)) + 40 * (s.count("10111010000") + s.count("00001011101"))
        note += 3 * sum(m[l][c] == m[l + 1][c] == m[l][c + 1] == m[l + 1][c + 1] for l in range(t - 1) for c in range(t - 1))
        if meilleur is None or note < meilleur[0]:
            meilleur = (note, m)
    return meilleur[1]


def svg(texte):
    m = matrice(texte)
    t = len(m) + 8
    traits = "".join("M%d %dh1v1h-1z" % (c + 4, l + 4) for l, x in enumerate(m) for c, y in enumerate(x) if y)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" shape-rendering="crispEdges" role="img" aria-label="Code à scanner">'
            '<path fill="#fff" d="M0 0h%dv%dH0z"/><path d="%s"/></svg>' % (t, t, t, t, traits))
''')


_module('comptes', r'''"""Comptes : inscription, connexion, données de chacun. Copie locale immédiate, puis sauvegarde groupée sur JSONBin."""
import base64
import gzip
import hashlib
import hmac
import json
import os
import re
import secrets
import sys
import threading
import time
import unicodedata
import urllib.error
import urllib.request

APP = "panier-malin"
TOURS = 600_000                                           # PBKDF2-SHA256
SESSION = 60 * 86400
MAX_COMPTE = 25_000                                       # octets par compte, une fois compressé
FACILES = {"motdepasse", "1234567890", "azertyuiop", "qwertyuiop", "password12", "password123", "0123456789", "aaaaaaaaaa", "0000000000", "azerty1234", "paniermalin"}
calculs = threading.BoundedSemaphore(2)                   # un afflux de connexions ne bloque pas tout le site


class ErreurCompte(Exception):
    pass


def compresser(o):
    return base64.b64encode(gzip.compress(json.dumps(o, ensure_ascii=False, separators=(",", ":")).encode(), 9, mtime=0)).decode()


def decompresser(t):
    return json.loads(gzip.decompress(base64.b64decode(t)))


def _hacher(secret, sel=None):
    sel = sel or secrets.token_hex(16)
    with calculs:
        return {"sel": sel, "h": hashlib.pbkdf2_hmac("sha256", secret.encode(), bytes.fromhex(sel), TOURS).hex()}


def _juste(secret, garde):
    return hmac.compare_digest(_hacher(secret, garde["sel"])["h"], garde["h"])


def _empreinte(jeton):
    return hashlib.sha256(jeton.encode()).hexdigest()


def _code():
    c = "".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(20))
    return "-".join(c[k:k + 5] for k in range(0, 20, 5))


def _lisser_code(v):
    return re.sub(r"[^A-Z0-9]", "", str(v).upper())


def lire_nom(v):
    nom = unicodedata.normalize("NFC", str(v or "")).strip()
    if not re.fullmatch(r"[\w.-]{3,30}", nom):
        raise ErreurCompte("Le nom doit faire 3 à 30 caractères : lettres, chiffres, point ou tiret.")
    return nom


def lire_mdp(v, nom):
    v = unicodedata.normalize("NFC", str(v or ""))
    if not 10 <= len(v) <= 200:
        raise ErreurCompte("Le mot de passe doit faire au moins 10 caractères.")
    if v.lower() in FACILES or v.casefold() == nom.casefold() or len(set(v)) < 4:
        raise ErreurCompte("Ce mot de passe est trop facile à deviner.")
    return v


class Frein:
    """Limite le nombre d'essais sur une durée."""

    def __init__(self):
        self.vus, self.verrou = {}, threading.Lock()

    def passer(self, cle, maxi, duree):
        t = time.time()
        with self.verrou:
            if len(self.vus) > 5000:
                self.vus = {k: l for k, l in self.vus.items() if l and l[-1] > t - 3600}
            l = self.vus[cle] = [x for x in self.vus.get(cle, []) if x > t - duree]
            if len(l) >= maxi:
                raise ErreurCompte("Trop d'essais. Réessayez dans quelques minutes.")
            l.append(t)


class JsonBin:
    """Un seul bac privé, relu avant chaque écriture. Un bac qui n'est pas à Panier Malin n'est jamais modifié."""

    def __init__(self, bac, cle):
        self.url, self.cle = "https://api.jsonbin.io/v3/b/" + bac, cle

    def _appel(self, methode, suite="", corps=None):
        r = urllib.request.Request(self.url + suite, method=methode, data=corps,
                                   headers={"X-Master-Key": self.cle, "Content-Type": "application/json", "User-Agent": "PanierMalin/1.0"})
        with urllib.request.urlopen(r, timeout=20) as x:
            return json.load(x)

    def lire(self):
        d = self._appel("GET", "/latest")["record"]
        if not isinstance(d, dict) or d.get("app") != APP or not isinstance(d.get("comptes"), dict):
            raise ValueError("ce bac contient autre chose que les comptes de Panier Malin")
        return d["comptes"]

    def ecrire(self, comptes):
        self._appel("PUT", "", json.dumps({"app": APP, "v": 1, "comptes": comptes}, ensure_ascii=False, separators=(",", ":")).encode())


class Comptes:
    def __init__(self, chemin, distant=None, maxi=95_000, delai=20):
        self.chemin, self.distant, self.maxi, self.delai = chemin, distant, maxi, delai
        self.verrou, self.envoi, self.reveil = threading.RLock(), threading.Lock(), threading.Event()
        self.comptes, self.sales, self.lu, self.panne = {}, set(), 0, ""
        if os.path.exists(chemin):
            with open(chemin, encoding="utf-8") as f:
                d = json.load(f)
            self.comptes, self.sales = d["comptes"], set(d["sales"])
        if distant:
            self.synchroniser()
            threading.Thread(target=self._boucle, daemon=True).start()

    # ---------- sauvegarde ----------
    def _ecrire(self):
        tmp = self.chemin + ".tmp"
        with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
            json.dump({"comptes": self.comptes, "sales": sorted(self.sales)}, f, ensure_ascii=False)
        os.replace(tmp, self.chemin)

    def _change(self, i, vite=False):
        """À appeler sous le verrou, après toute modification du compte i."""
        if i in self.comptes:
            self.comptes[i]["maj"] = max(time.time(), self.comptes[i].get("maj", 0) + .001)
        if self.distant:
            self.sales.add(i)
        self._ecrire()
        if vite:
            self.reveil.set()

    def synchroniser(self):
        """Relit la base, y reporte seulement les comptes modifiés ici, reprend les autres. Une lecture ratée n'écrit rien."""
        with self.envoi:
            try:
                loin = self.distant.lire()
                with self.verrou:
                    partis = {i: self.comptes[i]["maj"] if i in self.comptes else None for i in self.sales}
                    for i in partis:
                        if i in self.comptes:
                            loin[i] = self.comptes[i]
                        else:
                            loin.pop(i, None)
                    self.comptes, self.lu = loin, time.time()
                    self._ecrire()
                    copie = json.loads(json.dumps(loin)) if partis else None
                if partis:
                    self.distant.ecrire(copie)
                    with self.verrou:                     # modifié pendant l'envoi : repartira au prochain tour
                        self.sales -= {i for i, m in partis.items() if (self.comptes[i]["maj"] if i in self.comptes else None) == m}
                        self._ecrire()
                self.panne = ""
                return True
            except (urllib.error.URLError, OSError, ValueError, KeyError) as e:
                self.panne = "erreur %d" % e.code if isinstance(e, urllib.error.HTTPError) else type(e).__name__ + " : " + str(e)[:120]
                print("Base des comptes :", self.panne, file=sys.stderr)
                return False

    def _boucle(self):
        attente = self.delai
        while True:
            vite = self.reveil.wait(attente)
            self.reveil.clear()
            if vite:
                time.sleep(.5)
            attente = self.delai if not self.sales or self.synchroniser() else min(attente * 2, 600)

    def rafraichir(self):
        """Reprend ce qui a pu changer ailleurs, au plus toutes les dix minutes."""
        if self.distant and time.time() - self.lu > 600:
            self.lu = time.time()
            threading.Thread(target=self.synchroniser, daemon=True).start()

    # ---------- comptes ----------
    def _par_nom(self, nom):
        n = unicodedata.normalize("NFC", str(nom or "")).strip().casefold()
        return next((i for i, c in self.comptes.items() if c["nom"].casefold() == n), None)

    def _session(self, i):
        jeton, c = secrets.token_urlsafe(32), self.comptes[i]
        c["sessions"] = [s for s in c["sessions"] if s["fin"] > time.time()][-7:] + [{"h": _empreinte(jeton), "fin": int(time.time()) + SESSION}]
        return jeton

    def inscrire(self, nom, mdp, donnees=""):
        nom = lire_nom(nom)
        mdp = lire_mdp(mdp, nom)
        with self.verrou:
            self._libre(nom)
        code = _code()
        garde, secours = _hacher(mdp), _hacher(_lisser_code(code))
        with self.verrou:
            self._libre(nom)
            i = secrets.token_hex(6)
            self.comptes[i] = {"nom": nom, "mdp": garde, "secours": secours, "sessions": [], "cree": time.strftime("%Y-%m-%d"), "maj": 0, "etat": donnees}
            jeton = self._session(i)
            self._change(i, True)
        return i, jeton, code

    def _libre(self, nom):
        if self._par_nom(nom):
            raise ErreurCompte("Ce nom est déjà pris.")
        if len(json.dumps(self.comptes, ensure_ascii=False)) > self.maxi - 3000:
            raise ErreurCompte("Les inscriptions sont complètes pour le moment.")

    def connecter(self, nom, mdp):
        with self.verrou:
            i = self._par_nom(nom)
            garde = dict(self.comptes[i]["mdp"]) if i else {"sel": "00" * 16, "h": ""}
        bon = _juste(unicodedata.normalize("NFC", str(mdp or ""))[:200], garde)   # même durée si le nom n'existe pas
        with self.verrou:
            if not bon or i not in self.comptes:
                raise ErreurCompte("Nom ou mot de passe incorrect.")
            jeton = self._session(i)
            self._change(i)
        return i, jeton

    def qui(self, jeton):
        if not jeton:
            return None
        e, t = _empreinte(jeton), time.time()
        with self.verrou:
            return next((i for i, c in self.comptes.items() for s in c["sessions"] if s["fin"] > t and hmac.compare_digest(s["h"], e)), None)

    def deconnecter(self, i, jeton):
        with self.verrou:
            if i in self.comptes:
                self.comptes[i]["sessions"] = [s for s in self.comptes[i]["sessions"] if s["h"] != _empreinte(jeton)]
                self._change(i, True)

    def _nouveau_mdp(self, i, mdp):
        """Change le mot de passe et ferme toutes les autres sessions."""
        garde = _hacher(mdp)
        with self.verrou:
            self.comptes[i].update(mdp=garde, sessions=[])
            jeton = self._session(i)
            self._change(i, True)
        return jeton

    def changer(self, i, ancien, neuf):
        self.verifier(i, ancien)
        return self._nouveau_mdp(i, lire_mdp(neuf, self.comptes[i]["nom"]))

    def recuperer(self, nom, code, neuf):
        with self.verrou:
            i = self._par_nom(nom)
            garde = dict(self.comptes[i]["secours"]) if i else {"sel": "00" * 16, "h": ""}
        if not _juste(_lisser_code(code), garde):
            raise ErreurCompte("Nom ou code de secours incorrect.")
        jeton = self._nouveau_mdp(i, lire_mdp(neuf, self.comptes[i]["nom"]))
        code = _code()
        garde = _hacher(_lisser_code(code))
        with self.verrou:
            self.comptes[i]["secours"] = garde
            self._change(i, True)
        return i, jeton, code

    def verifier(self, i, mdp):
        if not _juste(unicodedata.normalize("NFC", str(mdp or ""))[:200], dict(self.comptes[i]["mdp"])):
            raise ErreurCompte("Mot de passe incorrect.")

    def supprimer(self, i, mdp):
        self.verifier(i, mdp)
        with self.verrou:
            self.comptes.pop(i, None)
            self._change(i, True)

    def donnees(self, i):
        with self.verrou:
            return self.comptes[i]["etat"], self.comptes[i]["maj"]

    def garder(self, i, texte):
        if len(texte) > MAX_COMPTE:
            raise ErreurCompte("Votre compte est plein. Supprimez des recettes ajoutées ou des notes.")
        with self.verrou:
            if i not in self.comptes:
                raise ErreurCompte("Ce compte n'existe plus.")
            if self.comptes[i]["etat"] != texte:
                self.comptes[i]["etat"] = texte
                self._change(i)
            return self.comptes[i]["maj"]
''')


_module('moteur', r'''"""Calculs : lecture des ingrédients, prix, panier et planning. Aucune dépendance externe."""
import functools
import itertools
import math
import random
import re
import unicodedata

import complements
import appareils
import nutrition

# Pour les régimes, on relit toute la ligne : « riz, lardons (ou jambon) », « 1 suprême de chapon »…
PORC = re.compile(r"\b(porc|lard|lardon|jambon|saucisse|saucisson|chorizo|bacon|pancetta|coppa|rosette|andouille|andouillette|boudin|rillette|knack|chipolata|chair a saucisse|poitrine fumee|gelatine|saindoux|mortadelle)\b")
VIANDE = re.compile(r"\b(viande|boeuf|veau|agneau|mouton|poulet|poule|volaille|dinde|canard|magret|chapon|pintade|caille|oie|foie gra|lapin|gibier|steak|merguez|bolognaise|cerf|sanglier|gigot)\b")
POISSON = re.compile(r"\b(poisson|saumon|thon|cabillaud|colin|lieu|merlu|truite|anchois|sardine|maquereau|hareng|crevette|gamba|moule|crabe|surimi|saint jacque|calamar|encornet|poulpe|homard|langoustine|nuoc mam|haddock|morue|fruit de mer)\b")

IGNORES = {"eau", "eau froide", "eau chaude", "eau tiede", "eau bouillante", "glacon"}
RAYONS = ["Fruits et légumes", "Boucherie", "Charcuterie", "Poissonnerie", "Crèmerie", "Boulangerie", "Surgelés",
          "Épicerie salée", "Épicerie sucrée", "Huiles et vinaigres", "Épices et condiments", "Boissons", "Divers"]
FRAIS = {"Fruits et légumes", "Boucherie", "Charcuterie", "Poissonnerie", "Crèmerie", "Boulangerie"}
FONDS = {"Huiles et vinaigres", "Épices et condiments"}    # se gardent des mois : rien ne presse de les finir


# ---------- texte ----------
def normaliser(texte):
    return _normaliser(str(texte))


@functools.lru_cache(maxsize=60000)                       # les mêmes textes reviennent à chaque clic
def _normaliser(texte):
    t = texte.lower().replace("œ", "oe").replace("æ", "ae")
    t = "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")
    mots = re.sub(r"[^a-z0-9]+", " ", t).split()
    return " ".join(m[:-1] if len(m) > 3 and m[-1] in "sx" else m for m in mots)


def nombre(txt):
    return float(str(txt).replace("\u202f", "").replace("\xa0", "").replace(" ", "").replace(",", "."))


# ---------- catalogue ----------
def lire_quantite_produit(nom, prix, prix_unitaire):
    """Contenance d'un produit : (quantité, 'g' | 'ml' | 'p')."""
    m = re.search(r"([\d ]+[.,]?\d*)\s*(?:€\s*)?/\s*(kg|l|p)\b", prix_unitaire or "", re.I)
    if not m or nombre(m.group(1)) <= 0:
        poids = _contenances(nom)
        return poids[0] if poids else (1, "p")
    unite = {"kg": "g", "l": "ml", "p": "p"}[m.group(2).lower()]
    calcul = prix / nombre(m.group(1)) * (1 if unite == "p" else 1000)
    # le quotient est arrondi : on préfère la contenance écrite dans le nom si elle concorde
    for q, u in _contenances(nom):
        if u == unite and abs(q - calcul) <= 0.08 * calcul:
            return q, u
    return (max(1, round(calcul)), unite)


def _contenances(nom):
    res, n = [], nom.lower()
    for m in re.finditer(r"(?:(\d+)\s*x\s*)?(\d+(?:[.,]\d+)?)\s*(kg|g|l|cl|ml)\b", n):
        f, u = {"kg": (1000, "g"), "g": (1, "g"), "l": (1000, "ml"), "cl": (10, "ml"), "ml": (1, "ml")}[m.group(3)]
        res.append((int(m.group(1) or 1) * nombre(m.group(2)) * f, u))
    for m in re.finditer(r"\bx\s?(\d+)\b|\b(\d+)\s?p\b", n):
        res.append((int(m.group(1) or m.group(2)), "p"))
    return res


def produit(nom, prix, prix_unitaire, date):
    q, u = lire_quantite_produit(nom, prix, prix_unitaire)
    return {"nom": nom.strip(), "prix": round(prix, 2), "pu": (prix_unitaire or "").strip(), "qte": q, "unite": u, "date": date}


def lire_catalogue(texte, date):
    cat, courant = {}, None
    for ligne in texte.splitlines():
        if not ligne.strip() or ligne.startswith("#"):
            continue
        if ligne.startswith(">"):
            nom, prix, pu = ligne[1:].split("|")
            courant["produits"].append(produit(nom, nombre(prix), pu, date))
            continue
        ident, nom, rayon, base, piece, options, syn = ligne.split("|")
        courant = {"id": ident, "nom": nom, "rayon": rayon, "base": base, "piece": float(piece), "mesures": {},
                   "tags": [], "synonymes": [normaliser(s) for s in syn.split(",")], "produits": []}
        for o in re.split(r"[ ,]+", options.strip()):
            if "=" in o:
                k, v = o.split("=")
                courant["mesures"][k] = float(v)
            elif o:
                courant["tags"].append(o)
        cat[ident] = courant
    return cat


def en_base(ing, qte, unite):
    """Convertit g / ml / p vers l'unité de base de l'ingrédient (1 ml compte pour 1 g)."""
    if ing["base"] == "p":
        return qte if unite == "p" else qte / ing["piece"]
    return qte * ing["piece"] if unite == "p" else qte


# ---------- lecture d'une ligne d'ingrédient ----------
FRACTIONS = {"½": .5, "¼": .25, "¾": .75, "⅓": 1 / 3, "⅔": 2 / 3, "⅛": .125}
NB = r"\d+\s*/\s*\d+|\d+(?:[.,]\d+)?(?:\s+\d/\d)?"
CUILLERE = r"(?:cuill?[eè]?re?s?|cuil\.?|c\.?)\s*(?:[àa]\.?\s*)?"
CONTENANTS = {"boite", "pot", "sachet", "brique", "paquet", "barquette", "tablette"}
UNITES = [
    (r"kg|kilos?|kilogrammes?", "g", 1000), (r"mg", "g", .001), (r"g|gr|grammes?", "g", 1), (r"d[ée]s(?=\s+de\s+(?:jambon|lard))", "g", 3),
    (r"ml|millilitres?", "ml", 1), (r"cl|centilitres?", "ml", 10), (r"dl|d[ée]cilitres?", "ml", 100), (r"l|litres?", "ml", 1000),
    (CUILLERE + r"(?:soupe|s\.?)|cs|càs|cas", "cs", 1), (CUILLERE + r"(?:caf[ée]|th[ée]|c\.?)|cc|càc|cac", "cc", 1),
    (r"pinc[ée]es?", "pincee", 1), (r"verres?(?:\s+à\s+\w+)?", "verre", 1), (r"tasses?|mugs?", "tasse", 1), (r"bols?", "bol", 1), (r"louches?", "louche", 1),
    (r"gousses?", "gousse", 1), (r"branches?|brins?|tiges?", "branche", 1), (r"feuilles?", "feuille", 1),
    (r"bouquets?(?!\s+garni)|bottes?", "bouquet", 1), (r"sachets?", "sachet", 1), (r"tranches?", "tranche", 1), (r"pots?", "pot", 1),
    (r"bo[iî]tes?|conserves?", "boite", 1), (r"briques?|briquettes?", "brique", 1), (r"paquets?", "paquet", 1),
    (r"barquettes?", "barquette", 1), (r"poign[ée]es?", "poignee", 1), (r"noix(?=\s+de\s+beurre)|noisettes?(?=\s+de\s+beurre)", "noix", 1),
    (r"carr[ée]s?", "carre", 1), (r"tablettes?", "tablette", 1), (r"plaques?", "plaque", 1), (r"morceaux?(?=\s+de\s+sucre)", "morceau", 1),
    (r"filets?(?=\s+(?:d['’]\s*huile|de\s+vinaigre|de\s+citron))", "filet", 1),
    (r"blocs?|rouleaux?|boules?|b[âa]tons?|cubes?|pi[èe]ces?|t[êe]tes?", "p", 1),
]
# équivalences par défaut en g / ml quand l'ingrédient ne précise rien
DEFAUTS = {"cs": 15, "cc": 5, "pincee": .5, "verre": 150, "tasse": 200, "bol": 300, "louche": 100, "gousse": 5, "branche": 1,
           "feuille": 1, "bouquet": 30, "sachet": 10, "tranche": 30, "pot": 200, "boite": 400, "brique": 200, "paquet": 250,
           "barquette": 250, "poignee": 30, "noix": 15, "carre": 10, "tablette": 200, "plaque": 20, "morceau": 5, "filet": 10}


def _lire_nombre(txt):
    txt = txt.strip()
    m = re.match(r"^(\d+(?:[.,]\d+)?)\s+(\d)/(\d)$", txt)
    if m:
        return nombre(m.group(1)) + int(m.group(2)) / int(m.group(3))
    if "/" in txt:
        a, b = txt.split("/")
        return nombre(a) / nombre(b) if nombre(b) else 0
    return nombre(txt)


@functools.lru_cache(maxsize=40000)
def lire_ligne(texte):
    """« 2 c. à soupe d'huile d'olive » -> (2, 'cs', "huile d'olive"). Quantité None si absente."""
    t = re.sub(r"\((?:s|x|e|es)\)", "", str(texte)).replace("\xa0", " ").strip()
    t = re.sub(r"(\d)\s*([½¼¾⅓⅔⅛])", lambda m: str(round(int(m.group(1)) + FRACTIONS[m.group(2)], 3)), t)
    for f, v in FRACTIONS.items():
        t = t.replace(f, str(round(v, 3)))
    t = re.sub(r"^(?:environ|env\.?|quelques)\s+", "", t, flags=re.I)
    t = re.sub(r"^une?\s+(demi[e]?)[ -]", "0.5 ", t, flags=re.I)
    t = re.sub(r"^(?:une?|le|la)\s+", "1 ", t, flags=re.I)
    m = re.match(r"^(%s)(?:\s*(?:à|a|ou|-|–)\s*(%s))?\s*" % (NB, NB), t, re.I)
    qte, reste = None, t
    if m:
        a = _lire_nombre(m.group(1))
        qte = (a + _lire_nombre(m.group(2))) / 2 if m.group(2) else a
        reste = t[m.end():]
    reste = re.sub(r"^(?:petite?s?|grosse?s?|gros|grande?s?|belles?|beaux?|bonnes?|bons?)\s+", "", reste, flags=re.I)
    unite, facteur = None, 1
    for motif, u, f in UNITES:
        mu = re.match(r"^(?:%s)(?=[\s.,'’(]|$)\.?\s*" % motif, reste, re.I)
        if mu:
            unite, facteur, reste = u, f, reste[mu.end():]
            break
    if unite and qte is None:
        qte = 1
    # « 1 boîte de tomates (400 g) » : le poids entre parenthèses est plus précis
    par = re.search(r"\(\s*(?:de\s+|environ\s+|soit\s+)*(\d+(?:[.,]\d+)?)\s*(kg|g|cl|ml|l)\b", reste, re.I)
    if par and unite not in ("g", "ml"):
        u, f = {"kg": ("g", 1000), "g": ("g", 1), "l": ("ml", 1000), "cl": ("ml", 10), "ml": ("ml", 1)}[par.group(2).lower()]
        # « 2 boîtes (400 g) », « 4 pavés (150 g chacun) » : poids de chacun ; « 4 pommes de terre (600 g) » : poids total
        chacun = unite in CONTENANTS or re.search(r"\bchac|pi[èe]ce|\bpar\b", reste, re.I)
        qte, unite, facteur = ((qte or 1) if chacun else 1) * nombre(par.group(1)), u, f
    # « 1 rôti de porc de 600 g », « 4 pavés de 150 g » : le poids de chacun est écrit à la fin
    fin = None if par or unite in ("g", "ml") or qte is None else re.search(r"\bde\s+(?:environ\s+)?(\d+(?:[.,]\d+)?)\s*(kg|g|gr|grammes?)\b", reste, re.I)
    if fin:
        qte, unite, facteur = qte * nombre(fin.group(1)), "g", 1000 if fin.group(2).lower() == "kg" else 1
        reste = (reste[:fin.start()] + reste[fin.end():]).strip()
    reste = re.sub(r"^(?:de\s+la\s+|de\s+l['’]\s*|du\s+|des\s+|de\s+|d['’]\s*)", "", reste.strip(), flags=re.I)
    return (None if qte is None else qte * facteur), unite, reste.strip() or t


class Lecteur:
    """Reconnaît les ingrédients du catalogue dans le texte des recettes."""

    outils = {"moulin", "cuillere", "soupe", "cafe"}

    def __init__(self, catalogue):
        self.cat = catalogue
        self.syn = {}
        for ing in catalogue.values():
            for s in ing["synonymes"]:
                self.syn[s] = ing["id"]
        self.memo = {}

    def trouver(self, texte):
        mots = normaliser(re.sub(r"\([^)]*\)", " ", texte)).split()
        for i in range(len(mots)):                       # le premier ingrédient cité…
            for j in range(min(len(mots), i + 6), i, -1):  # …avec le nom le plus long possible
                s = " ".join(mots[i:j])
                if s in self.syn:
                    # « artichauts à l'huile », « anchois au sel » : l'aliment principal est inconnu
                    if i > 0 and mots[i - 1] in ("a", "au", "aux", "l") and not (i > 1 and mots[i - 2] in self.outils):
                        return None, ""
                    return self.syn[s], s
                if s in IGNORES:
                    return None, s
        return None, ""

    def analyser(self, ligne):
        if ligne not in self.memo:
            self.memo[ligne] = self._analyser(ligne)
        return self.memo[ligne]

    def _analyser(self, ligne):
        if re.match(r"\s*source\s*:", ligne, re.I):
            return {"texte": ligne, "ing": None, "qte": 0, "estime": False, "ignore": True}
        qte, unite, reste = lire_ligne(ligne)
        ident, mot = self.trouver(reste)
        if not ident and not mot:                         # « 1 bouquet garni », « 2 boules de mozzarella »…
            ident, mot = self.trouver(ligne)
        res = {"texte": ligne, "ing": ident, "qte": 0, "estime": False, "ignore": not ident and bool(mot)}
        if not ident:
            return res
        if ident == "poulet_filet" and mot == "poulet" and unite is None and qte and "poulet_entier" in self.cat:
            ident = res["ing"] = "poulet_entier"          # « 1 poulet »
        ing = self.cat[ident]
        if ident in ("bouillon", "bouillon_legume") and unite == "ml":         # 50 cl de bouillon = 1 cube
            res["qte"] = qte / 50
            return res
        if qte is None:                                   # « sel », « persil » : petite quantité supposée
            res["estime"] = True
            res["qte"] = 0.5 if ing["base"] == "p" else min(ing["piece"], 50)
        elif unite in ("g", "ml", "p", None):
            res["qte"] = en_base(ing, qte, unite or "p")
        elif unite in ing["mesures"]:
            res["qte"] = qte * ing["mesures"][unite]
        elif unite in ("gousse", "tranche", "feuille", "branche", "plaque") and ing["base"] == "p":
            res["qte"] = qte
        else:
            if unite in ("sachet", "pot", "boite", "paquet", "barquette", "brique", "tablette"):
                g = ing["piece"] if ing["piece"] >= 50 else DEFAUTS[unite]
            else:
                g = DEFAUTS[unite]
            res["qte"] = en_base(ing, qte * g, "g")
        return res


# ---------- panier ----------
def est_bio(p):
    return bool(re.search(r"\bbio\b", p["nom"], re.I))


def vendus(ing):
    """Produits que l'on peut acheter : un prix, et pas signalé introuvable au drive."""
    return [p for p in ing["produits"] if p["prix"] > 0 and not p.get("absent")]


def choisir_produits(ing, besoin, preference="prix", force=None):
    """Combinaison de paquets la moins chère couvrant le besoin (tolérance de 7 %). -> [(produit, nb)] ou None."""
    produits = vendus(ing)
    if force:
        produits = [p for p in produits if p["nom"] == force] or produits
    elif preference == "bio":
        produits = [p for p in produits if est_bio(p)] or produits
    if not produits:
        return None
    vise = max(besoin * .93, 1e-9)
    tailles = [(p, en_base(ing, p["qte"], p["unite"])) for p in produits]
    meilleur = None
    for (p1, t1), (p2, t2) in itertools.combinations_with_replacement(tailles, 2):
        for a, ta, b, tb in ((p1, t1, p2, t2), (p2, t2, p1, t1)):
            maxi = math.ceil(vise / ta)
            for n in {maxi, maxi - 1, maxi - 2}:
                if n < 0:
                    continue
                manque = vise - n * ta
                k = math.ceil(manque / tb - 1e-9) if manque > 1e-9 else 0
                cout = n * a["prix"] + k * b["prix"]
                cle = (round(cout, 2), n * ta + k * tb)
                if meilleur is None or cle < meilleur[0]:
                    meilleur = (cle, [(x, y) for x, y in ((a, n), (b, k)) if y])
    if len(meilleur[1]) == 2 and meilleur[1][0][0] is meilleur[1][1][0]:
        return [(meilleur[1][0][0], meilleur[1][0][1] + meilleur[1][1][1])]
    return meilleur[1]


class Calcul:
    def __init__(self, catalogue, reglages):
        self.cat, self.reg = catalogue, reglages
        self.lecteur = Lecteur(catalogue)
        self.placard = set(reglages.get("placard", []))
        self.frigo = {i: q for i, q in (reglages.get("frigo") or {}).items() if i in catalogue and q > 0}   # restes à finir
        self.noms = {normaliser(i["nom"]): i["id"] for i in catalogue.values()}
        self.refus = [(mot, normaliser(mot)) for mot in reglages.get("aimePas", []) if normaliser(mot)]
        self._cout = {}

    def besoins(self, recette, personnes):
        """{ingrédient: quantité} pour ce nombre de personnes, plus les lignes non reconnues."""
        f = personnes / max(recette.get("portions") or 4, 1)
        tot, inconnus = {}, []
        for ligne in recette["ingredients"]:
            a = self.lecteur.analyser(ligne)
            if a["ing"]:
                tot[a["ing"]] = tot.get(a["ing"], 0) + a["qte"] * f
            elif not a["ignore"]:
                inconnus.append(ligne)
        return tot, inconnus

    def cout(self, ident, besoin):
        """Prix réel en paquets entiers ; 0 si déjà au placard, None si aucun prix connu."""
        if ident in self.placard:
            return 0
        cle = (ident, round(besoin, 1))
        if cle not in self._cout:
            c = choisir_produits(self.cat[ident], besoin, self.reg.get("preference", "prix"), self.reg.get("choix", {}).get(ident))
            self._cout[cle] = None if c is None else sum(p["prix"] * n for p, n in c)
        return self._cout[cle]

    def total(self, besoins):
        return sum(self.cout(i, n) or 0 for i, n in ((i, self.net(i, q)) for i, q in besoins.items()) if n > 0)

    def net(self, ident, besoin):
        """Ce qu'il reste à acheter une fois les restes du frigo utilisés (un manque de moins de 7 % est négligé)."""
        n = besoin - self.frigo.get(ident, 0)
        return n if n > .07 * besoin else 0

    def usage_frigo(self, besoins):
        """Part des restes utilisée : 1 pour chaque reste entièrement fini."""
        return sum(self.urgence(i) * min(1, besoins.get(i, 0) / q) for i, q in self.frigo.items())

    def urgence(self, ident):
        rayon = self.cat[ident]["rayon"]
        return 1 if rayon in FRAIS else 0 if rayon in FONDS else .4

    def fiche(self, recette):
        """Infos calculées d'une recette : prix au prorata par personne, régime, prix manquants."""
        portions = max(recette.get("portions") or 4, 1)
        besoins, inconnus = self.besoins(recette, portions)
        cout, sans_prix = 0, []
        for i, q in besoins.items():
            ing = self.cat[i]
            if i in self.placard:
                continue
            prix = [p["prix"] / en_base(ing, p["qte"], p["unite"]) for p, _ in
                    (choisir_produits(ing, q, self.reg.get("preference", "prix"), self.reg.get("choix", {}).get(i)) or [])]
            if prix:
                cout += min(prix) * q
            else:
                sans_prix.append(ing["nom"])
        tags = {t for i in besoins for t in self.cat[i]["tags"]}
        principal = max((i for i in besoins if set(self.cat[i]["tags"]) & {"viande", "poisson"}), key=lambda i: en_base(
            self.cat[i], besoins[i], self.cat[i]["base"]), default="vege")
        lignes = " | ".join(normaliser(x) for x in recette["ingredients"])
        a_table = (self.reg.get("personnes") or 1) / portions
        connus = self.placard | {i for i, q in besoins.items() if i in self.frigo and self.net(i, q * a_table) == 0}
        porc = "porc" in tags or bool(PORC.search(lignes))
        kcal, kcal_complet = self.calories(recette)
        poids = {i: q * (self.cat[i]["piece"] if self.cat[i]["base"] == "p" else 1) / portions for i, q in besoins.items()}
        return {"feculent": round(sum(q * nutrition.KCAL.get(i, 0) / 100 for i, q in poids.items() if i in nutrition.FECULENTS)),
                "legumes": round(sum(q for i, q in poids.items() if i in ("tomate_pelee", "coulis_tomate") or (
                    self.cat[i]["rayon"] in ("Fruits et légumes", "Surgelés") and i not in nutrition.PAS_LEGUMES
                    and not set(self.cat[i]["tags"]) & {"viande", "poisson"}))),
                "cout": round(cout / portions, 2), "kcal": kcal, "kcalComplet": kcal_complet, "deteste": self.deteste(recette), "ecarte": bool(recette.get("ecarte")), "aliments": self.aliments(recette),
                "manque": appareils.manquants(recette.get("appareils"), self.reg.get("appareils")),
                "frigo": [self.cat[i]["nom"] for i in self.frigo if besoins.get(i) and self.urgence(i)], "sansPrix": sans_prix, "inconnus": inconnus, "principal": principal,
                "viande": "viande" in tags or porc or bool(VIANDE.search(lignes)), "porc": porc,
                "poisson": "poisson" in tags or bool(POISSON.search(lignes)), "chiffre": not inconnus and all(
                    self.cat[i]["rayon"] == "Épices et condiments" for i in besoins if i not in connus and not vendus(self.cat[i]))}

    def calories(self, recette):
        """(kcal par portion, complet ?) ; incomplet si un ingrédient n'a pas de valeur connue."""
        portions = max(recette.get("portions") or 4, 1)
        besoins, inconnus = self.besoins(recette, portions)
        tot, complet = 0, not inconnus
        for i, q in besoins.items():
            if i in nutrition.KCAL:
                tot += q * (self.cat[i]["piece"] if self.cat[i]["base"] == "p" else 1) * nutrition.KCAL[i] / 100
            elif not i.startswith("ignore_"):
                complet = False
        return round(tot / portions / 10) * 10, complet

    def deteste(self, recette):
        """Mots de la liste « Je n'aime pas » présents dans le titre ou les ingrédients."""
        lignes = [normaliser(x) for x in [recette["titre"]] + recette["ingredients"]]
        ids = {self.lecteur.analyser(x)["ing"] for x in recette["ingredients"]} - {None}
        tags = {t for i in ids if i in self.cat for t in self.cat[i]["tags"]}
        famille = lambda n: n in FAMILLES and (FAMILLES[n][1] in tags or any(FAMILLES[n][0].search(x) for x in lignes))
        lu = lambda n: [HOMONYMES[n].sub(" ", x) for x in lignes] if n in HOMONYMES else lignes
        return [mot for mot, n in self.refus if famille(n) or (self.lecteur.syn.get(n) or self.noms.get(n)) in ids or any(" %s " % n in " %s " % x for x in lu(n))]

    def aliments(self, recette):
        """Noms des ingrédients reconnus, pour pouvoir en refuser un d'un clic."""
        ids = dict.fromkeys(self.lecteur.analyser(x)["ing"] for x in recette["ingredients"])
        return [self.cat[i]["nom"] for i in ids if i in self.cat and i not in self.placard and not i.startswith("ignore_")]

    def liste(self, repas):
        """repas : [(recette, personnes)] -> articles à acheter et total."""
        tot, origine, inconnus = {}, {}, []
        for r, n in repas:
            b, inc = self.besoins(r, n)
            for i, q in b.items():
                tot[i] = tot.get(i, 0) + q
                if r["titre"] not in origine.setdefault(i, []):
                    origine[i].append(r["titre"])
            for x in inc:
                if {"texte": x, "recette": r["titre"]} not in inconnus:
                    inconnus.append({"texte": x, "recette": r["titre"]})
        articles = []
        for i, q in tot.items():
            ing, achat = self.cat[i], self.net(i, q)
            choix = [] if not achat else choisir_produits(ing, achat, self.reg.get("preference", "prix"), self.reg.get("choix", {}).get(i))
            articles.append({"id": i, "nom": ing["nom"], "rayon": ing["rayon"], "besoin": round(achat or q, 2), "base": ing["base"],
                             "recettes": origine[i], "placard": i in self.placard or not achat, "frigo": i in self.frigo, "force": self.reg.get("choix", {}).get(i),
                             "achats": [{"nom": p["nom"], "prix": p["prix"], "nb": n, "date": p["date"]} for p, n in choix or []],
                             "prix": None if choix is None else round(sum(p["prix"] * n for p, n in choix), 2)})
        total = round(sum(a["prix"] or 0 for a in articles if not a["placard"]), 2)
        plein = sum(self.cout(i, q) or 0 for i, q in tot.items())
        ordre = {r: k for k, r in enumerate(RAYONS)}
        articles.sort(key=lambda a: (ordre.get(a["rayon"], 99), a["nom"]))
        return {"articles": articles, "inconnus": inconnus,
                "total": total, "economie": round(max(0, plein - total), 2) if self.frigo else 0,
                "frigo": [{"id": i, "nom": self.cat[i]["nom"], "base": self.cat[i]["base"], "qte": q, "utilise": round(min(q, tot.get(i, 0)), 2),
                           "frais": self.urgence(i) == 1} for i, q in sorted(self.frigo.items(), key=lambda x: (ordre.get(self.cat[x[0]]["rayon"], 99), self.cat[x[0]]["nom"]))],
                "sansPrix": sum(1 for a in articles if a["prix"] is None and not a["placard"])}


# ---------- planning ----------
# refuser « pomme » ne refuse pas les pommes de terre
HOMONYMES = {n: re.compile(r"\b(?:chou|taille d une) %s\b|\b%s (?:s )?(?:%s)\b" % (n, n, s)) for n, s in {
    "pomme": "de terre|dauphine|noisette", "noi": "de coco|de muscade|muscade|de beurre|de st jacque|de saint jacque|de veau|de jambon|de cajou",
    "lait": "de coco|d amande|d avoine|de soja|de riz", "beurre": "de cacahuete|de cacao", "creme": "de coco|de tartre|de soja"}.items()}
HOMONYMES["olive"] = re.compile(r"\bhuile (?:vierge )?(?:extra vierge )?(?:d )?olive\b")
FAMILLES = {"poisson": (POISSON, "poisson"), "viande": (VIANDE, "viande"), "porc": (PORC, "porc")}   # « poisson » refuse tous les poissons
RETOUR, RETOUR_AIME = 28, 14                              # jours avant qu'un plat revienne sans pénalité ; plus vite s'il est aimé


def lassitude(recette, jours):
    """De 7 (au menu à l'instant) à 0 (assez ancien pour revenir)."""
    return 0 if jours is None else 7 * max(0, 1 - jours / (RETOUR_AIME if recette.get("favori") else RETOUR))


def permise(f, options):
    """Respecte les goûts et le régime."""
    return not (f["deteste"] or f.get("ecarte") or f.get("manque") or (options.get("regime") == "vegetarien" and (f["viande"] or f["poisson"]))
                or (options.get("regime") == "sansviande" and f["viande"]) or (options.get("sansPorc") and f["porc"]))


def completer_journee(calcul, recettes, fiches, options, cases, moments, hasard=None):
    """Remplit les petits déjeuners et collations libres : peu chers en paquets entiers, variés, proches du repère de calories."""
    alea = hasard or random.Random()
    pers = options["personnes"]
    repere = nutrition.repere(options.get("profil")) or {}
    choix = {m: [r["id"] for r in recettes.values() if r["type"] == m and fiches[r["id"]]["chiffre"] and permise(fiches[r["id"]], options)
                 and r["id"] != options.get("eviter")] for m in nutrition.PARTS}
    libres = [k for k, c in enumerate(cases) if c is None and choix.get(moments[k])]
    if not libres:
        return cases
    besoins = {i: calcul.besoins(recettes[i], pers)[0] for i in {x for l in choix.values() for x in l} | {c for c in cases if c}}
    humeur = {i: alea.uniform(0, .8) for l in choix.values() for i in l}

    def energie(sol):
        tot, e = {}, 0
        for i in sol:
            for ing, q in besoins.get(i, {}).items():
                tot[ing] = tot.get(ing, 0) + q
        e += calcul.total(tot) - 3 * calcul.usage_frigo(tot)
        for m in choix:
            suite = [i for i, x in zip(sol, moments) if x == m and i]
            e += sum(1.5 for a, b in zip(suite, suite[1:]) if a == b)
            e += sum(.5 * max(0, suite.count(i) - 2) ** 2 for i in set(suite))
            if repere.get("jour"):
                vise = repere["jour"] * nutrition.PARTS[m]
                e += sum(3 * max(0, abs(fiches[i]["kcal"] - vise) / vise - .1) for i in suite)
        return e - sum(humeur.get(i, 0) for i in sol)

    sol = list(cases)
    for k in libres:
        sol[k] = alea.choice(choix[moments[k]])
    e = energie(sol)
    mieux, emin = list(sol), e
    tours = 1500
    for t in range(tours):
        k = alea.choice(libres)
        ancien, sol[k] = sol[k], alea.choice(choix[moments[k]])
        n = energie(sol)
        if n <= e or alea.random() < math.exp((e - n) / (1.5 * (1 - t / tours) + .01)):
            e = n
            if e < emin:
                mieux, emin = list(sol), e
        else:
            sol[k] = ancien
    return mieux


AVEC_PAIN = re.compile(r"\b(soupe|veloute|minestrone|potage|salade)")
DEJA_FECULENT = re.compile(r"\b(parmentier|riz|pates?|pasta|spaghettis?|penne|gnocchis?|lasagnes?|nouilles?|couscous|tartiflette|tortilla|frites|croque|wraps?|quiche|tarte|pizza)\b")
ACCORDS = [(re.compile(r"\b(chili|curry|wok|coco|gingembre|basquaise|blanquette|crevettes?|mapo|tofu|rougail)\b"), ("cp-riz", "cp-riz-grand")),
           (re.compile(r"\b(tajine|merguez|boulettes|orientale?)\b"), ("cp-semoule",))]


def completer_repas(calcul, recettes, fiches, options, repas, hasard=None):
    """Ajoute à chaque plat ce qui lui manque : féculent, légumes, pain, fruit ou laitage.
    repas : [{recette, moment, jour, personnes, avec}] ; seuls ceux dont « avec » vaut None sont complétés. Renvoie la liste des « avec »."""
    alea = hasard or random.Random()
    res = [list(r["avec"] or []) for r in repas]
    groupes = {g: [r["id"] for r in recettes.values() if r["type"] == complements.TYPE and r.get("groupe") == g and fiches[r["id"]]["chiffre"]
                   and permise(fiches[r["id"]], options)] for g in complements.GROUPES}
    vise = ((nutrition.repere(options.get("profil")) or {}).get("jour") or nutrition.JOUR_MOYEN) * nutrition.PART_REPAS
    accords = {}
    cases = []                                            # (repas, choix possibles)
    for k, r in enumerate(repas):
        if r["avec"] is not None or not r["recette"] or r["moment"] in nutrition.PARTS:
            continue
        f = fiches[r["recette"]]
        titre = normaliser(recettes[r["recette"]]["titre"])
        pain_seul = bool(AVEC_PAIN.search(titre))
        manque = f["feculent"] < 90 and not (DEJA_FECULENT.search(titre) and not re.search(r"\bsans pate", titre))
        accords[k] = {i for motif, ids in ACCORDS if motif.search(titre) for i in ids}
        if manque and not pain_seul:
            cases.append((k, groupes["féculent"]))
        if f["legumes"] < 120:
            cases.append((k, groupes["légumes"]))
        cases.append((k, groupes["pain"] if manque and pain_seul else [None] + groupes["pain"]))
        cases.append((k, groupes["dessert"]))
    cases = [c for c in cases if c[1]]
    if not cases:
        return res
    memo = {}

    def besoins(i, n):
        if (i, n) not in memo:
            memo[i, n] = calcul.besoins(recettes[i], n)[0]
        return memo[i, n]

    fixe = {}
    for r, avec in zip(repas, res):
        for i in [r["recette"]] + avec:
            for ing, q in (besoins(i, r["personnes"]) if i else {}).items():
                fixe[ing] = fixe.get(ing, 0) + q
    kcal0 = {k: fiches[repas[k]["recette"]]["kcal"] for k, _ in cases}
    humeur = {i: alea.uniform(0, .5) for l in groupes.values() for i in l}

    def energie(sol):
        tot, kcal, nb, desserts = dict(fixe), dict(kcal0), {}, {}
        for (k, _), i in zip(cases, sol):
            if not i:
                continue
            for ing, q in besoins(i, repas[k]["personnes"]).items():
                tot[ing] = tot.get(ing, 0) + q
            kcal[k] += fiches[i]["kcal"]
            if recettes[i]["groupe"] != "pain":
                nb[i] = nb.get(i, 0) + 1
            if recettes[i]["groupe"] == "dessert":
                desserts.setdefault(repas[k]["jour"], []).append(i in complements.LAITAGES)
        c = calcul.total(tot)
        e = c + 5 * max(0, c - options["budget"]) - 3 * calcul.usage_frigo(tot)
        e += sum(9 * max(0, abs(x - vise) / vise - .07) for x in kcal.values())
        e += sum(.4 * max(0, n - 2) ** 2 for n in nb.values())
        e += sum(.8 for d in desserts.values() if len(d) > 1 and len(set(d)) == 1)        # un fruit et un laitage dans la journée
        return e - sum(humeur.get(i, 0) + (2 if i in accords[k] else 0) for (k, _), i in zip(cases, sol))

    sol = [alea.choice(l) for _, l in cases]
    e = energie(sol)
    mieux, emin = list(sol), e
    tours = 700 + 60 * len(cases)
    for t in range(tours):
        k = alea.randrange(len(cases))
        ancien, sol[k] = sol[k], alea.choice(cases[k][1])
        n = energie(sol)
        if n <= e or alea.random() < math.exp((e - n) / (1.5 * (1 - t / tours) + .01)):
            e = n
            if e < emin:
                mieux, emin = list(sol), e
        else:
            sol[k] = ancien
    for (k, _), i in zip(cases, mieux):
        if i:
            res[k].append(i)
    return res


def planifier(calcul, recettes, fiches, options, cases, hasard=None, base=None):
    """Remplit les cases libres. cases : liste d'identifiants de recette ou None. base : besoins déjà prévus (petits déjeuners…).
    Renvoie (cases, message)."""
    alea = hasard or random.Random()
    pers, budget = options["personnes"], options["budget"]
    ok = []
    for r in recettes.values():
        f = fiches[r["id"]]
        if (r.get("type") != "plat" or r["id"] == options.get("eviter") or not permise(f, options)
                or (options.get("tempsMax") and (r.get("temps") or 0) > options["tempsMax"])):
            continue
        ok.append(r)
    # une recette au prix inconnu fausserait le budget : on l'écarte
    chiffrees = [r for r in ok if fiches[r["id"]]["chiffre"]]
    if not ok:
        return cases, "Aucune recette ne correspond à ces critères. Importez-en d'autres ou élargissez les critères."
    if not chiffrees:
        return cases, "Les recettes correspondantes ont toutes un prix manquant : complétez-les dans l'onglet Prix."
    repere, avis = nutrition.repere(options.get("profil")), ""
    cible = (repere or {}).get("plat")
    if cible:                                             # objectif maigrir : seulement les plats proches du repère
        legers = [r for r in chiffrees if fiches[r["id"]]["kcalComplet"] and fiches[r["id"]]["kcal"] <= cible * 1.1]
        if len(legers) < 3:
            legers = sorted((r for r in chiffrees if fiches[r["id"]]["kcalComplet"]), key=lambda r: fiches[r["id"]]["kcal"])[:5] or chiffrees
            avis = "Trop peu de plats légers pour ces critères : certains dépassent votre repère. Ajoutez des recettes légères."
        chiffrees = legers
    besoins = {r["id"]: calcul.besoins(r, pers)[0] for r in recettes.values()}
    libres = [k for k, c in enumerate(cases) if c is None]
    pas = 2 if options.get("restes") else 1
    groupes = [libres[k:k + pas] for k in range(0, len(libres), pas)]
    if not groupes:
        return cases, ""
    humeur = {r["id"]: alea.uniform(0, 1.5) for r in chiffrees}
    ids = [r["id"] for r in chiffrees]
    lasse = {r["id"]: lassitude(r, (options.get("recents") or {}).get(r["id"])) for r in chiffrees}

    def deplier(sol):
        res = list(cases)
        for g, i in zip(groupes, sol):
            for k in g:
                res[k] = i
        return res

    def cumul(sol):
        tot = dict(base or {})
        for i in deplier(sol):
            for ing, q in besoins.get(i, {}).items():
                tot[ing] = tot.get(ing, 0) + q
        return tot

    def cout(sol):
        return calcul.total(cumul(sol))

    fixes = [c for c in cases if c]

    def energie(sol, seul_cout=False, rigueur=6):
        tot = cumul(sol)
        c = calcul.total(tot)
        if seul_cout:                                     # économique, mais pas sept fois le même plat
            return c + 1.5 * (len(sol) - len(set(sol)))
        e = rigueur * max(0, c - budget) + .12 * c - 9 * calcul.usage_frigo(tot)
        tous = fixes + list(sol)
        e += 7 * (len(tous) - len(set(tous)))
        suite = [fiches[i]["principal"] for i in tous]
        e += sum(1.2 for a, b in zip(suite, suite[1:]) if a == b)
        e += sum(.8 * max(0, suite.count(p) - max(2, len(suite) // 3)) for p in set(suite))
        for i in sol:
            r = recettes[i]
            e -= 1.5 * ((r.get("note") or 4) - 4) + (2 if r.get("favori") else 0) + humeur[i] - lasse[i]
            if cible:                                     # ni trop riche, ni trop peu nourrissant
                k = fiches[i]["kcal"] / cible
                e += 10 * max(0, k - 1) + 5 * max(0, .65 - k)
        return e

    def chercher(seul_cout=False, depart=None, rigueur=6):
        sol = depart or [alea.choice(ids) for _ in groupes]
        e = energie(sol, seul_cout, rigueur)
        mieux, emin = list(sol), e
        tours = 2500
        for t in range(tours):
            temp = 3 * (1 - t / tours) + .01
            k = alea.randrange(len(sol))
            ancien = sol[k]
            sol[k] = alea.choice(ids)
            n = energie(sol, seul_cout, rigueur)
            if n <= e or alea.random() < math.exp((e - n) / temp):
                e = n
                if e < emin:
                    mieux, emin = list(sol), e
            else:
                sol[k] = ancien
        return mieux

    sol = chercher()
    message = ""
    if cout(sol) > budget:
        eco = chercher(True, list(sol))
        if cout(eco) <= budget:                           # c'est faisable : on repart de là pour retrouver de la variété
            varie = chercher(False, list(eco), 60)
            sol = varie if cout(varie) <= budget else eco
        elif cout(eco) < cout(sol):
            sol = eco
        if cout(sol) > budget:
            message = ("Budget trop serré avec vos recettes actuelles : voici une proposition économique "
                       "(%s €). Cochez ce que vous avez déjà, ou ajoutez des recettes économiques." % ("%.2f" % cout(sol)).replace(".", ","))
    if not message and len(ids) < len(groupes):
        message = "Pas assez de recettes différentes pour ces critères : certaines reviennent plusieurs fois."
    if calcul.frigo:                                      # les restes d'abord : ils se gardent moins longtemps
        n = len(sol) - (len(groupes[-1]) != len(groupes[0]))
        sol = sorted(sol[:n], key=lambda i: -calcul.usage_frigo(besoins[i])) + sol[n:]
    return deplier(sol), " ".join(x for x in (message, avis) if x)
''')


_module('genres', r'''"""Range chaque recette par viande ou poisson et par type de plat, d'après son titre et ses ingrédients."""
import functools
import re

from moteur import PORC, normaliser

VIANDES = {"poulet": "Poulet", "dinde": "Dinde", "boeuf": "Bœuf", "porc": "Porc et lardons", "autre": "Veau, agneau, canard", "poisson": "Poisson",
           "mer": "Crevettes, fruits de mer", "vege": "Sans viande ni poisson"}
PLATS = {"pates": "Pâtes", "gratin": "Gratins", "riz": "Riz", "tarte": "Quiches et tartes", "soupe": "Soupes", "salade": "Salades", "pizza": "Pizzas",
         "burger": "Burgers et wraps", "legumineuse": "Lentilles, pois chiches", "epice": "Currys et tajines", "oeuf": "Omelettes et œufs",
         "farci": "Légumes farcis", "mijote": "Plats mijotés", "autre-plat": "Autres plats"}


def _mots(t):
    return re.compile(r"\b(?:%s)\b" % t)


_VIANDES = {
    "poulet": _mots("poulet|volaille|poularde|poule|coquelet|chapon|nugget"),
    "dinde": _mots("dinde|dindonneau"),
    "boeuf": _mots("boeuf|steak(?! vege| vegetal| de soja| de thon| de lentille)|bavette|rumsteck|entrecote|rosbif|bifteck|viande hachee|viande des grison|paleron|macreuse|faux filet|joue de boeuf"),
    "porc": PORC,
    "autre": _mots("veau|agneau|mouton|canard|magret|lapin|pintade|caille|merguez|cerf|sanglier|chevreuil|gigot|foie gra"),
    "poisson": _mots("poisson|saumon|thon|cabillaud|colin|lieu|merlu|truite|anchoi|sardine|maquereau|hareng|haddock|morue|lotte|dorade|daurade|sole|limande|raie|rouget|perche|eglefin"),
    "mer": _mots("crevette|gamba|(?<!le )(?<!du )(?<!un )(?<!de )moule(?! a | en |$)|moule mariniere|kg de moule|crabe|surimi|saint jacque|st jacque|calamar|encornet|poulpe|seiche|homard|langoustine|langouste|fruit de mer|palourde|huitre|scampi"),
}
# ce qui parle d'une viande sans en être
_FAUX = re.compile(r"\b(?:(?:bouillon|fond|fumet|cube|jus|kub|graisse|epice|sauce|gelatine|assaisonnement)s?(?: (?:a|de|d|du|pour|la|le|instantane|en poudre|degraisse|or))* (?:poulet|volaille|poule|boeuf|veau|poisson|huitre|canard|porc|crevette|homard|poissonnier)"
                   r"|(?:moule|poisson) (?:a|en) \w+|bouillon .*|oeuf de (?:poule|caille)|kub or .*|sauce poisson|graisse de canard|feuille de gelatine|gelatine|sans (?:viande|poisson|lardon|jambon|porc)|(?:jambon|lardon|chorizo|saucisse|bacon|steak|poulet|boeuf|thon|crevette|merguez|hache) (?:vegan|vegetal|vegetale|vegetarien|vegetarienne|vegetaux))\b")
_PATES = r"spaghetti\w*|spaghettoni|tagliatelle|taglierini|penne|pennette|lasagne|cannelloni|canneloni|linguine|macaroni|coquillette|gnocchi|gnocchetti|ravioli|raviole|raviolo|fusilli|farfalle|rigatoni|orecchiette|conchiglioni|conchiglie|capellini|fettuccine|fettucine|pappardelle|tortellini|tortelloni|cappelletti|vermicelle|torsade|torti|orzo|bucatini|casarecce|mac and cheese|nouille|ramen|udon|soba|pad thai|carbonara|bolognaise|pasta|one pot|fideua|crozet|spaetzle|spatzle"
_TITRES = {
    "gratin": _mots("gratin|gratine|gratinee|tartiflette|croziflette|parmentier|moussaka|crumble|parmigiana|truffade|au four gratine"),
    "riz": _mots("riz|risotto|paella|jambalaya|biryani|pilaf|cantonai|donburi|bibimbap|poke|poke bowl"),
    "tarte": _mots("quiche|tarte|tartelette|tourte|flammekueche|flamiche|feuillete|feuilletee|pissaladiere|tatin|pie"),
    "soupe": _mots("soupe|veloute|potage|minestrone|bisque|gazpacho|bouillon|garbure|chowder|ramen|pho|creme de (?:chou fleur|potiron|courge|champignon|courgette|poireau|lentille|asperge|brocoli)"),
    "salade": _mots("(?<!et )salade|taboule|poke|poke bowl|buddha bowl|cobb"),
    "pizza": _mots("pizza|calzone|focaccia|pinsa"),
    "burger": _mots("burger|hamburger|cheeseburger|croque|sandwich|wrap|taco|burrito|fajita|quesadilla|enchilada|panini|hot dog|kebab|bagel|pita|gyro|club|naan garni"),
    "legumineuse": _mots("lentille|pois chiche|poi chiche|haricot rouge|haricot blanc|haricot noir|dahl|dhal|dal|falafel|chili|cassoulet|feve|poi casse"),
    "epice": _mots("curry|cari|colombo|tajine|tagine|couscou|dahl|dhal|tandoori|tikka|massala|masala|korma|yassa|mafe|rougail|biryani|vindaloo"),
    "oeuf": _mots("omelette|frittata|tortilla de|tortilla espagnole|shakshuka|chakchouka|tchoutchouka|oeuf|soufflee?|souffle"),
    "farci": _mots("farci|farcie"),
    "mijote": _mots("mijote|mijotee|blanquette|bourguignon|potee|ragout|navarin|goulash|goulasch|osso|osso buco|daube|cassoulet|pot au feu|(?<!oeuf )(?<!oeuf en )cocotte|basquaise|marengo|coq au vin|carbonade|stroganoff|choucroute|chasseur|jarret|saute de"),
}
_RIZ = re.compile(r"\briz\b")
_PAS_RIZ = re.compile(r"\b(?:vinaigre|farine|galette|feuille|nouille|vermicelle|vin|creme|lait|sirop|son|papier) (?:de |a base de )?riz\b")


def classer(recette):
    """{"viandes": [...], "plats": [...]} ; un plat peut être rangé à plusieurs endroits."""
    viandes, plats = _classer(recette["titre"], tuple(recette["ingredients"]))
    return {"viandes": list(viandes), "plats": list(plats)}


def _premier(ligne):
    """« bœuf haché ou poulet » : seule la première viande citée compte."""
    debut = min((m.start() for m in (v.search(ligne) for v in _VIANDES.values()) if m), default=0)
    fin = ligne.find(" ou ", debut)
    return ligne[:fin] if fin > 0 else ligne


@functools.lru_cache(maxsize=5000)
def _classer(nom, ingredients):
    titre = normaliser(nom)
    lignes = [_FAUX.sub(" ", normaliser(x)) for x in (nom,) + ingredients]
    lignes = [lignes[0]] + [_premier(x) for x in lignes[1:] if "facultatif" not in x]
    viandes = [k for k, m in _VIANDES.items() if any(m.search(x) for x in lignes)] or ["vege"]
    # l'accompagnement (« … avec une salade ») ne donne pas son nom au plat
    principal = re.split(r"\b(?:avec|et sa|et son|accompagne|accompagnee|servi|servie|facon|sauce)\b", titre)[0] or titre
    plats = [k for k, m in _TITRES.items() if m.search(principal)]
    if re.search(r"\bp[âa]tes\b(?! (?:à|de|bris|feuill|filo))", nom, re.I) or re.search(r"\b(?:%s)\b" % _PATES, titre) \
            or any(re.search(r"\b(?:%s)\b" % _PATES, normaliser(x)) or re.search(r"\bp[âa]tes\b(?! (?:à|bris|feuill|filo|sabl|lev))", x, re.I) for x in ingredients):
        plats.insert(0, "pates")
    if "riz" not in plats and any(_RIZ.search(x) and not _PAS_RIZ.search(x) for x in map(normaliser, ingredients)):
        plats.append("riz")
    return tuple(viandes), tuple(plats or ["autre-plat"])
''')


_module('recettes', r'''"""Import de recettes depuis Marmiton, 750g, CuisineAZ… via les données structurées publiées par ces sites."""
import hashlib
import html
import ipaddress
import json
import re
import socket
import time
import urllib.error
import urllib.parse
import urllib.request

import appareils
from moteur import normaliser

AGENT = "Mozilla/5.0 (compatible; PanierMalin/1.0; usage personnel)"
MAXI = 5_000_000


class ErreurImport(Exception):
    pass


def _verifier(url):
    p = urllib.parse.urlsplit(url)
    if p.scheme not in ("http", "https") or not p.hostname:
        raise ErreurImport("Collez une adresse complète, commençant par https://")
    try:
        ips = {a[4][0] for a in socket.getaddrinfo(p.hostname, p.port or 443, type=socket.SOCK_STREAM)}
    except OSError:
        raise ErreurImport("Site introuvable : vérifiez l'adresse et votre connexion internet.")
    if not all(ipaddress.ip_address(i.split("%")[0]).is_global for i in ips):
        raise ErreurImport("Cette adresse n'est pas un site public.")


class _Redirections(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        _verifier(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_ouvreur = urllib.request.build_opener(_Redirections)
_robots, _pages = {}, {}


def _lire(url):
    _verifier(url)
    req = urllib.request.Request(urllib.parse.quote(url, safe=":/?&=%#+,;@~!$'()*"),
                                 headers={"User-Agent": AGENT, "Accept-Language": "fr"})
    with _ouvreur.open(req, timeout=20) as r:
        return r.read(MAXI).decode(r.headers.get_content_charset() or "utf-8", "replace")


def _autorise(url):
    """Respecte le robots.txt du site (règles « User-agent: * »)."""
    p = urllib.parse.urlsplit(url)
    if p.netloc not in _robots:
        regles, dans, entete = [], False, False
        try:
            txt = _lire("%s://%s/robots.txt" % (p.scheme, p.netloc))
        except (urllib.error.URLError, OSError, ErreurImport):
            txt = ""
        for l in txt.splitlines():
            k, _, v = l.split("#")[0].partition(":")
            k, v = k.strip().lower(), v.strip()
            if k == "user-agent":
                dans = (v == "*") or (dans and entete)
                entete = True
            elif k:
                entete = False
                if dans and k in ("allow", "disallow") and v:
                    motif = "^" + re.escape(v).replace(r"\*", ".*").replace(r"\$", "$")
                    regles.append((len(v), k == "allow", re.compile(motif)))
        _robots[p.netloc] = regles
    chemin = p.path + ("?" + p.query if p.query else "")
    applicables = [r for r in _robots[p.netloc] if r[2].search(chemin)]
    return not applicables or max(applicables, key=lambda r: (r[0], r[1]))[1]


def telecharger(url):
    if url in _pages and time.time() - _pages[url][0] < 1800:
        return _pages[url][1]
    try:
        _verifier(url)
        if not _autorise(url):
            raise ErreurImport("Ce site n'autorise pas la lecture automatique de cette page.")
        page = _lire(url)
    except urllib.error.HTTPError as e:
        raise ErreurImport("Le site a répondu par une erreur (%d)." % e.code)
    except (urllib.error.URLError, OSError):
        raise ErreurImport("Le site ne répond pas. Réessayez dans un instant.")
    if len(_pages) > 60:
        _pages.clear()
    _pages[url] = (time.time(), page)
    return page


def _jsonld(page):
    for bloc in re.findall(r"<script[^>]*ld\+json[^>]*>(.*?)</script>", page, re.S | re.I):
        try:
            yield json.loads(bloc.strip(), strict=False)
        except ValueError:
            continue


def _objets(o, type_):
    if isinstance(o, dict):
        t = o.get("@type")
        if type_ in (t if isinstance(t, list) else [t]):
            yield o
        for v in o.values():
            yield from _objets(v, type_)
    elif isinstance(o, list):
        for v in o:
            yield from _objets(v, type_)


def _texte(v):
    if isinstance(v, list):
        v = ", ".join(str(x) for x in v)
    return re.sub(r"\s+", " ", html.unescape(html.unescape(re.sub(r"<[^>]+>", " ", str(v or ""))))).strip()


def _minutes(v):
    m = re.match(r"^P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?", str(v or ""))
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (1440, 60, 1))) if m else 0


def _image(v, page=""):
    while isinstance(v, (list, dict)):
        v = (v[0] if v else "") if isinstance(v, list) else v.get("url") or v.get("contentUrl") or v.get("@id") or ""
    v = urllib.parse.urljoin(page, str(v or "").strip())  # « //site/photo.jpg » ou « /photo.jpg »
    return v if v.startswith(("https://", "http://")) else ""


def _type(categorie, titre):
    c, t = normaliser(categorie), normaliser(titre)
    for mots, nom in ((("dessert", "gateau", "patisserie", "biscuit", "buche", "gouter", "confiture"), "dessert"),
                      (("aperitif", "amuse bouche"), "apéritif"), (("boisson", "cocktail"), "boisson"),
                      (("sauce", "base"), "sauce"), (("petit dejeuner",), "petit déjeuner")):
        if any(m in c for m in mots):
            return nom
    if re.search(r"\b(tiramisu|crepe|cookie|gateau|mousse au chocolat|clafouti|brownie|muffin)\b", t) and "plat" not in c:
        return "dessert"
    if "aperitif" not in c and re.search(r"\b(quiche|tarte|soupe|veloute|omelette|salade|cake|croque)\b", t):
        return "plat"                                     # assez complet pour un repas
    if "accompagnement" in c:
        return "accompagnement"
    if "entree" in c and "plat" not in c:
        return "entrée"
    return "plat"


def _etapes(o):
    if isinstance(o, list):
        return " ".join(_etapes(x) for x in o)
    return _etapes(o.get("text") or o.get("itemListElement") or o.get("name") or "") if isinstance(o, dict) else str(o or "")


def importer(url):
    url = url.strip().split("#")[0]
    page = telecharger(url)
    r = next((x for j in _jsonld(page) for x in _objets(j, "Recipe") if x.get("recipeIngredient")), None)
    if not r:
        raise ErreurImport("Aucune recette trouvée sur cette page. Collez l'adresse d'une recette précise, pas d'une liste.")
    ingredients = r["recipeIngredient"]
    ingredients = [_texte(i) for i in (ingredients if isinstance(ingredients, list) else [ingredients])]
    m = re.search(r"\d+", _texte(r.get("recipeYield")))
    note = r.get("aggregateRating") or {}
    try:
        note = round(float(str(note.get("ratingValue", "")).replace(",", ".")), 1)
    except (ValueError, AttributeError):
        note = None
    avis = re.sub(r"\D", "", str(((r.get("aggregateRating") or {}) if note else {}).get("ratingCount") or (r["aggregateRating"].get("reviewCount") if note else "") or ""))
    titre = re.sub(r"\s*:\s*(?:la meilleure recette|recette facile).*$", "", _texte(r.get("name")), flags=re.I)
    temps = max(_minutes(r.get("totalTime")), _minutes(r.get("prepTime")) + _minutes(r.get("cookTime")))   # certains sites oublient la cuisson dans le total
    return {"id": hashlib.sha1(url.encode()).hexdigest()[:10], "titre": titre, "url": url,
            "site": re.sub(r"^www\.", "", urllib.parse.urlsplit(url).hostname), "image": _image(r.get("image"), url),
            "portions": min(max(int(m.group()), 1), 50) if m else 4, "temps": temps, "note": note,
            "type": _type(_texte(r.get("recipeCategory")), titre), "ingredients": [i for i in ingredients if i], "favori": False,
            "nb": int(avis or 0), "appareils": appareils.exiges(titre, _texte(_etapes(r.get("recipeInstructions"))))}


# ---------- découverte ----------
G = "https://www.750g.com/recettes-"
RUBRIQUES = {
    "750g": {"": G + "plats/", "viande": G + "plats/viandes/", "poisson": G + "plats/produits-mer/", "pate": G + "plats/pates/",
             "lasagne": G + "plats/pates/lasagnes/", "riz": G + "plats/riz/", "risotto": G + "plats/riz/risottos/",
             "legume": G + "plats/legumes/", "burger": G + "plats/restauration-rapide/hamburgers/", "traditionnel": G + "plats/traditionnels/",
             "soupe": G + "potages/", "dessert": G + "desserts/", "entree": G + "entrees/"},
    "cuisineaz": {"": "https://www.cuisineaz.com/categories/plats-cat48816", "pate": "https://www.cuisineaz.com/categories/plats/pates-cat48830",
                  "pomme de terre": "https://www.cuisineaz.com/categories/plats/pommes-de-terre-cat48835",
                  "wrap": "https://www.cuisineaz.com/categories/plats/wraps-cat48854", "quiche": "https://www.cuisineaz.com/categories/entrees/entrees-chaudes/quiches-cat48792",
                  "traditionnel": "https://www.cuisineaz.com/categories/plats-traditionnels-cat48868", "dessert": "https://www.cuisineaz.com/categories/desserts-cat48681"},
}
LIENS = {"750g": r'<a\s[^>]*href="(https://www\.750g\.com/[a-z0-9-]+-r\d+\.htm)"[^>]*>(.*?)</a>',
         "cuisineaz": r'<a\s[^>]*href="((?:https://www\.cuisineaz\.com)?/recettes/[a-z0-9-]+-\d+\.aspx)"[^>]*>(.*?)</a>'}


def chercher(texte, site):
    """Renvoie [{titre, url, image}]. Marmiton a une recherche ; les autres sont lus par rubrique."""
    if site == "marmiton":
        page = telecharger("https://www.marmiton.org/recettes/recherche.aspx?aqt=" + urllib.parse.quote(texte or "plat"))
        return [{"titre": _texte(e.get("name")), "url": e["url"], "image": _image(e.get("image"))} for j in _jsonld(page)
                for l in _objets(j, "ItemList") for e in l.get("itemListElement", []) if "/recettes/recette_" in str(e.get("url"))]
    if site not in RUBRIQUES:
        raise ErreurImport("Site inconnu.")
    mots = [m for m in normaliser(texte).split() if len(m) > 2]
    rub = next((u for k, u in RUBRIQUES[site].items() if k and k in normaliser(texte)), None)
    pages = [rub] if rub else [RUBRIQUES[site][k] for k in list(RUBRIQUES[site])[:7 if mots else 1]]
    vus = {}
    for u in pages:
        page = telecharger(u)
        page = page[page.rfind("subnav_li") + 1:]          # sans le menu du site
        for url, titre in re.findall(LIENS[site], page, re.S):
            url, titre = urllib.parse.urljoin(u, url), _texte(titre)
            if len(titre) > 5:
                vus.setdefault(url, titre)
    res = [{"titre": t, "url": u, "image": ""} for u, t in vus.items()]
    if mots and not rub:
        res = [r for r in res if all(m in normaliser(r["titre"]) for m in mots)]
    return res[:40]
''')


"""Panier Malin : recettes, planning et liste de courses aux prix du drive. Lancer : python3 app.py"""
import base64
import contextlib
import copy
import gzip
import hashlib
import hmac
import ipaddress
import json
import os
import re
import secrets
import signal
import socket
import subprocess
import sys
import threading
import urllib.parse
import webbrowser
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import complements
import comptes as mod_comptes
import matins
import moteur
import nutrition
import qr
import appareils
import genres
import recettes as imports

ICI = os.path.dirname(os.path.abspath(__file__))
# en ligne, tout est côte à côte, sans dossier ; sur le Mac, les données et les pages ont chacune le leur
DONNEES, PAGES = (os.path.join(ICI, d) if os.path.isdir(os.path.join(ICI, d)) else ICI for d in ("donnees", "static"))
ETAT = os.environ.get("PANIER_ETAT", os.path.join(DONNEES, "etat.json"))
PORT = int(os.environ.get("PORT", 8765))
# en ligne : nom(s) du site, sans https:// ; vide sur le Mac
HOTES = [h.strip().lower() for h in (os.environ.get("PANIER_HOTE") or os.environ.get("RENDER_EXTERNAL_HOSTNAME") or "").split(",") if h.strip()]
PUBLIC = bool(HOTES)
BASE = os.path.join(DONNEES, "base.json")          # recettes et prix communs à tous les comptes
DATE_RELEVE = "2026-12-25"
RECHERCHE = ("https://fd5-courses.leclercdrive.fr/magasin-626701-626701-Geispolsheim---Rond-point-La-Vigie/"
             "recherche.aspx?TexteRecherche=")
REGLAGES = {"budget": 60, "personnes": 2, "jours": 7, "moments": ["soir"], "regime": "", "sansPorc": False, "tempsMax": 0,
            "restes": False, "preference": "prix", "placard": ["sel", "poivre"], "choix": {}, "aimePas": [], "profil": None, "frigo": {}, "complets": False, "appareils": None}
AJOUTS = 4                                               # lots de recettes notées 4,5/5 ou plus et appareils des recettes d'origine
MOMENTS = ("petit déjeuner", "midi", "collation", "soir")
verrou = threading.RLock()


class Erreur(Exception):
    pass


def charger():
    if not os.path.exists(ETAT) and not os.path.exists(os.path.join(DONNEES, "catalogue_initial.txt")):
        with open(BASE, encoding="utf-8") as f:           # version sans dossier, essayée sur un ordinateur
            return {**json.load(f), "reglages": dict(REGLAGES), "plan": None, "coches": [], "poids": [], "tickets": []}
    e = _lire_etat()
    if e.get("matins", 0) < matins.VERSION:               # nouveautés livrées avec le site, sans toucher à ce qui existe
        with open(os.path.join(DONNEES, "catalogue_initial.txt"), encoding="utf-8") as f:
            for i, ing in moteur.lire_catalogue(f.read(), DATE_RELEVE).items():
                e["catalogue"].setdefault(i, ing)
        for i, r in matins.recettes().items():
            e["recettes"].setdefault(i, r)
        e["matins"] = matins.VERSION
    if e.get("complements", 0) < complements.VERSION:
        for i, r in complements.recettes().items():
            e["recettes"][i] = r                          # fournis par le site et non modifiables : on les remplace
        e["complements"] = complements.VERSION
    if e["recettes"]:
        for n in range(e.get("ajouts", 0) + 1, AJOUTS + 1):
            _ajouter_lot(e, "" if n == 1 else "_%d" % n)
        e["ajouts"] = AJOUTS
    e.setdefault("poids", [])
    if "tickets" not in e:                                # reprend les achats déjà rangés
        e["tickets"] = []
        for k, a in enumerate((e["plan"] or {}).get("achats", [])):
            a["ticket"] = "t%d" % k
            e["tickets"].append({"id": a["ticket"], "date": a["date"], "total": a["total"]})
    return e


def _ajouter_lot(e, suffixe):
    """Un lot livré une seule fois : prix, recettes, corrections, sans écraser ce que la personne a changé."""
    chemin = os.path.join(DONNEES, "catalogue_ajouts%s.txt" % suffixe)
    if os.path.exists(chemin):
        with open(chemin, encoding="utf-8") as f:
            for i, ing in moteur.lire_catalogue(f.read(), "2026-12-26").items():
                if i not in e["catalogue"]:
                    e["catalogue"][i] = ing
                elif not e["catalogue"][i]["produits"]:
                    e["catalogue"][i]["produits"] = ing["produits"]
    syn = e["catalogue"].get("poulet_filet", {}).get("synonymes")
    if syn is not None and "filet poulet" not in syn:
        syn.append("filet poulet")
    with open(os.path.join(DONNEES, "recettes_ajouts%s.json" % suffixe), encoding="utf-8") as f:
        lot = json.load(f)
    for r in lot["recettes"]:
        e["recettes"].setdefault(r["id"], r)
    for i, a in lot["appareils"].items():
        if i in e["recettes"]:
            e["recettes"][i].setdefault("appareils", a)
    for i, t in lot.get("temps", {}).items():             # cuisson oubliée par le site d'origine
        if i in e["recettes"]:
            e["recettes"][i]["temps"] = max(e["recettes"][i].get("temps") or 0, t)
    if lot.get("retirer"):
        plan = {c["recette"] for c in (e["plan"] or {}).get("cases", [])}
        for i in [i for i, r in e["recettes"].items() if r["type"] in lot["retirer"] and i not in plan]:
            del e["recettes"][i]


def _lire_etat():
    if os.path.exists(ETAT):
        with open(ETAT, encoding="utf-8") as f:
            e = json.load(f)
        e["reglages"] = {**REGLAGES, **e["reglages"]}
        return e
    with open(os.path.join(DONNEES, "catalogue_initial.txt"), encoding="utf-8") as f:
        cat = moteur.lire_catalogue(f.read(), DATE_RELEVE)
    return {"catalogue": cat, "recettes": {}, "reglages": dict(REGLAGES), "plan": None, "coches": []}


def enregistrer():
    """Écrit la semaine de ce Mac."""
    tmp = ETAT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(maison, f, ensure_ascii=False, indent=1)
    os.replace(tmp, ETAT)


etat = {} if PUBLIC else charger()
maison = etat                                             # semaine de ce Mac, d'avant les comptes ; « etat » désigne la personne en cours


# ---------- comptes ----------
ErreurCompte = mod_comptes.ErreurCompte
frein = mod_comptes.Frein()
base = None
accueil = {}
en_memoire = {}                                           # compte : (version, état), les derniers utilisés


def _comptes():
    """Clé et numéro de la base : variables d'environnement en ligne, fichier protégé sur le Mac."""
    bac, cle, fichier = os.environ.get("JSONBIN_BIN"), os.environ.get("JSONBIN_CLE"), os.path.join(DONNEES, "secret-jsonbin.json")
    if "PANIER_ETAT" not in os.environ and not (bac and cle) and os.path.exists(fichier):
        with open(fichier, encoding="utf-8") as f:
            d = json.load(f)
        bac, cle = d["bin"], d["cle"]
    if PUBLIC and not (bac and cle):
        sys.exit("JSONBIN_BIN et JSONBIN_CLE sont nécessaires en ligne : sans eux, les comptes seraient perdus à chaque redémarrage.")
    chemin = os.path.join(os.path.dirname(ETAT), "comptes.json")
    return mod_comptes.Comptes(chemin, mod_comptes.JsonBin(bac, cle) if bac and cle else None, int(os.environ.get("JSONBIN_MAX", 95_000)))


comptes = _comptes()


def _base():
    global base
    if base is None:
        if os.path.exists(BASE):
            with open(BASE, encoding="utf-8") as f:
                base = json.load(f)
        else:
            base = {"catalogue": copy.deepcopy(etat["catalogue"]), "recettes": {}}
    return base


def _ecarts(commun, a_soi):
    """Seulement ce qui diffère du fonds commun ; None pour ce qui a été retiré."""
    d = {i: {k: v for k, v in o.items() if i not in commun or k not in commun[i] or commun[i][k] != v} for i, o in a_soi.items() if commun.get(i) != o}
    return {**d, **{i: None for i in commun if i not in a_soi}}


def _reunir(commun, ecarts):
    res = {i: {**copy.deepcopy(o), **(ecarts.get(i) or {})} for i, o in commun.items() if ecarts.get(i, 0) is not None}
    res.update({i: o for i, o in ecarts.items() if o and i not in commun and "id" in o})
    return res


PROPRE = ("reglages", "plan", "coches", "poids", "tickets", "historique")


def plier(e):
    b = _base()
    return {**{k: e[k] for k in PROPRE if k in e}, "recettes": _ecarts(b["recettes"], e["recettes"]), "catalogue": _ecarts(b["catalogue"], e["catalogue"])}


def deplier(d):
    b = _base()
    e = {"plan": None, "coches": [], "poids": [], "tickets": [], **{k: d[k] for k in PROPRE if k in d},
         "reglages": {**copy.deepcopy(REGLAGES), **d.get("reglages", {})},
         "recettes": _reunir(b["recettes"], d.get("recettes", {})), "catalogue": _reunir(b["catalogue"], d.get("catalogue", {}))}
    for c in (e["plan"] or {"cases": []})["cases"]:       # plat retiré du fonds commun depuis
        if c["recette"] not in e["recettes"]:
            c["recette"] = None
        c["avec"] = [i for i in c.get("avec") or [] if i in e["recettes"]]
    return e


@contextlib.contextmanager
def chez(qui):
    """Le temps du bloc, « etat » est celui de la personne. qui : numéro de compte, "maison" ou None (visiteur)."""
    global etat
    with verrou:
        avant = etat
        if qui is None:
            etat = deplier({})
        elif qui != "maison":
            texte, maj = comptes.donnees(qui)
            if en_memoire.get(qui, (None,))[0] != maj:
                en_memoire[qui] = (maj, deplier(mod_comptes.decompresser(texte) if texte else {}))
            en_memoire[qui] = en_memoire.pop(qui)         # le plus récent en dernier
            while len(en_memoire) > 12:
                del en_memoire[next(iter(en_memoire))]
            etat = en_memoire[qui][1]
        else:
            etat = maison
        try:
            yield
        finally:
            etat = avant


def garder(qui):
    """Enregistre l'état en cours, à appeler dans « chez »."""
    if qui == "maison":
        return enregistrer()
    try:
        en_memoire[qui] = (comptes.garder(qui, mod_comptes.compresser(plier(etat))), etat)
    except ErreurCompte:
        en_memoire.pop(qui, None)                         # revient à la dernière version enregistrée
        raise


# ---------- accès depuis le téléphone (désactivé par défaut) ----------
class Ecoute(ThreadingHTTPServer):
    telephone = False                                     # vrai pour l'écoute ouverte sur le Wi-Fi
    hote = ""


wifi = None


def adresse_wifi():
    for carte in ("en0", "en1", "en2"):
        try:
            ip = subprocess.run(["ipconfig", "getifaddr", carte], capture_output=True, text=True, timeout=3).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            break
        if ip and ipaddress.ip_address(ip).is_private and not ip.startswith("169.254."):
            return ip
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 9))                  # n'envoie rien : donne seulement l'adresse de ce Mac
        ip = s.getsockname()[0]
    except OSError:
        ip = ""
    finally:
        s.close()
    if not ip or ip.startswith(("127.", "169.254.")) or not ipaddress.ip_address(ip).is_private:
        raise Erreur("Ce Mac n'est pas relié à votre Wi-Fi. Connectez-le, puis réessayez.")
    return ip


def fermer_wifi():
    global wifi
    if wifi:
        wifi.shutdown()
        wifi.server_close()
        wifi = None


def ouvrir_wifi():
    """Écoute sur l'adresse Wi-Fi du moment ; la rouvre si elle a changé."""
    global wifi
    ip = adresse_wifi()
    if wifi and wifi.hote == "%s:%d" % (ip, PORT):
        return
    fermer_wifi()
    try:
        s = Ecoute((ip, PORT), Serveur)
    except OSError:
        raise Erreur("L'accès n'a pas pu s'ouvrir sur le Wi-Fi. Relancez Panier Malin, puis réessayez.")
    s.telephone, s.hote = True, "%s:%d" % (ip, PORT)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    wifi = s


def a_telephone(d):
    if d.get("actif"):
        ouvrir_wifi()
        if not maison.get("telephone"):
            maison["telephone"] = secrets.token_urlsafe(18)
    else:                                                 # la clé est jetée : les téléphones déjà reliés n'ont plus accès
        fermer_wifi()
        maison["telephone"] = None


def lien_telephone():
    if not maison.get("telephone"):
        return {"actif": False}
    ouvrir_wifi()
    lien = "http://%s/ouvrir/%s" % (wifi.hote, maison["telephone"])
    return {"actif": True, "lien": lien, "qr": qr.svg(lien)}


def clos(c):
    """Repas cuisiné, ou passé sans être cuisiné : il ne demande plus rien."""
    return bool(c.get("fait") or c.get("saute"))


def depense():
    """Achats déjà rangés pour ce planning."""
    return round(sum(a["total"] for a in (etat["plan"] or {}).get("achats", [])), 2)


def menus(avant):
    """{recette: dates au menu} : semaines passées, plus les plats de ce planning cuisinés ou servis avant cette date."""
    res, plan = {i: set(l) for i, l in etat.get("historique", {}).items()}, etat["plan"]
    for c in plan["cases"] if plan else []:
        jour = (date.fromisoformat(plan["debut"]) + timedelta(days=c["jour"])).isoformat()
        if c["recette"] and c["moment"] not in nutrition.PARTS and not c.get("saute") and (c.get("fait") or jour < avant):
            res.setdefault(c["recette"], set()).add(jour)
    return res


def recents(debut):
    """{recette: nombre de jours écoulés depuis sa dernière venue au menu}, vu du début du planning."""
    d = date.fromisoformat(debut)
    return {i: max(0, (d - date.fromisoformat(max(l))).days) for i, l in menus(date.today().isoformat()).items() if l}


def servis(cases):
    """[(recette, personnes)] de tout ce qui reste à cuisiner, compléments compris."""
    return [(etat["recettes"][i], c["personnes"]) for c in cases if not clos(c) for i in [c["recette"]] + (c.get("avec") or []) if i in etat["recettes"]]


def vue(message="", ici=False, qui="maison"):
    """Tout ce que l'interface affiche, recalculé à partir de l'état."""
    calcul = moteur.Calcul(etat["catalogue"], etat["reglages"])
    auj = date.today().isoformat()
    vus = {i: max((j for j in l if j <= auj), default="") for i, l in menus(auj).items()}
    rec = [{**r, **calcul.fiche(r), **genres.classer(r), "dernier": vus.get(i, "")} for i, r in etat["recettes"].items()]
    rec.sort(key=lambda r: r["titre"].lower())
    plan = etat["plan"]
    repas = servis(plan["cases"]) if plan else []
    liste = calcul.liste(repas)
    liste["depense"] = depense()
    if plan and plan.get("achats"):                       # ce qui vient d'être acheté n'est pas une économie
        liste["economie"] = 0
    return {"recettes": rec, "reglages": etat["reglages"], "plan": plan, "coches": etat["coches"], "liste": liste,
            "catalogue": sorted(etat["catalogue"].values(), key=lambda i: i["nom"]), "rayons": moteur.RAYONS,
            "repere": nutrition.repere(etat["reglages"]["profil"]),
            "tickets": etat.get("tickets", []), "poids": etat.get("poids", []), "telephone": {"ici": ici, "possible": not ici and not PUBLIC}, "public": PUBLIC,
            "compte": {"nom": comptes.comptes[qui]["nom"], "panne": bool(comptes.panne)} if qui in comptes.comptes else None, "visiteur": qui is None, "message": message, "recherche": RECHERCHE, "appareils": appareils.NOMS, "genres": {"viandes": genres.VIANDES, "plats": genres.PLATS},
            "validite": {r: 7 if r in moteur.FRAIS else 30 for r in moteur.RAYONS}, "aujourdhui": date.today().isoformat()}


def entier(v, mini, maxi):
    try:
        return min(max(int(float(v)), mini), maxi)
    except (TypeError, ValueError, OverflowError):
        raise Erreur("Un nombre est attendu.")


def prix(v):
    try:
        p = moteur.nombre(re.sub(r"[€\s]", "", str(v)))
    except ValueError:
        raise Erreur("Prix illisible : écrivez par exemple 2,35")
    if not 0 < p < 10000:
        raise Erreur("Le prix doit être supérieur à 0.")
    return p


def ingredient(i):
    if i not in etat["catalogue"]:
        raise Erreur("Ingrédient introuvable.")
    return etat["catalogue"][i]


def recette(i):
    if i not in etat["recettes"]:
        raise Erreur("Recette introuvable.")
    return etat["recettes"][i]


# ---------- actions ----------
def a_importer(d, r=None):
    r = r or imports.importer(str(d.get("url", "")))
    with verrou:
        ancien = etat["recettes"].get(r["id"])
        if ancien:
            r.update(favori=ancien["favori"], type=ancien["type"], notes=ancien.get("notes", ""), ecarte=ancien.get("ecarte", False))
        etat["recettes"][r["id"]] = r
    return "« %s » ajoutée." % r["titre"]


def a_recette(d):
    r = recette(d.get("id"))
    if d.get("supprimer"):
        del etat["recettes"][r["id"]]
        for c in (etat["plan"] or {"cases": []})["cases"]:
            if c["recette"] == r["id"]:
                c.update(recette=None, avec=[], fait=False, saute=False)
        return "Recette supprimée."
    if "notes" in d:                                      # étapes écrites par l'utilisateur, gardées sur ce Mac
        r["notes"] = str(d["notes"]).strip()[:8000]
        return "Étapes enregistrées." if r["notes"] else "Étapes effacées."
    if "favori" in d:
        r["favori"] = bool(d["favori"])
        r["ecarte"] = r.get("ecarte", False) and not r["favori"]
    if "ecarte" in d:
        r["ecarte"] = bool(d["ecarte"])
        r["favori"] = r["favori"] and not r["ecarte"]
        n = _remplacer(lambda c, _: c["recette"] == r["id"]) if r["ecarte"] else 0
        return "« %s » %s%s." % (r["titre"], "ne sera plus proposé" if r["ecarte"] else "peut de nouveau être proposé", ", %d repas remplacé%s" % (n, "s" if n > 1 else "") if n else "")
    if "type" in d:
        r["type"] = str(d["type"])[:20]
    if "portions" in d:
        r["portions"] = entier(d["portions"], 1, 50)


def a_reglages(d):
    g = etat["reglages"]
    if "budget" in d:
        g["budget"] = prix(d["budget"])
    if "personnes" in d:
        g["personnes"] = entier(d["personnes"], 1, 20)
    if "jours" in d:
        g["jours"] = entier(d["jours"], 1, 14)
    if "tempsMax" in d:
        g["tempsMax"] = entier(d["tempsMax"], 0, 600)
    if "moments" in d:
        g["moments"] = [m for m in MOMENTS if m in d["moments"]]
        if not g["moments"]:
            raise Erreur("Choisissez au moins un repas.")
    if d.get("regime", 0) in ("", "sansviande", "vegetarien"):
        g["regime"] = d["regime"]
    if d.get("preference") in ("prix", "bio"):
        g["preference"] = d["preference"]
    for k in ("sansPorc", "restes"):
        if k in d:
            g[k] = bool(d[k])


def _remplir(cases, moments, eviter=None, avec=(), reserve=0, debut=None):
    """Petits déjeuners et collations d'abord, puis les plats avec le budget qui reste.
    avec : compléments déjà choisis, [(recette, personnes)] ; reserve : budget à garder pour ceux qui viendront ensuite."""
    g = {**etat["reglages"], "eviter": eviter, "recents": recents(debut or etat["plan"]["debut"])}
    g["budget"] = max(5, g["budget"] - reserve - depense())
    calcul = moteur.Calcul(etat["catalogue"], g)
    fiches = {i: calcul.fiche(r) for i, r in etat["recettes"].items()}
    cases = moteur.completer_journee(calcul, etat["recettes"], fiches, g, cases, moments)
    plats, base, message = [k for k, m in enumerate(moments) if m not in nutrition.PARTS], {}, ""
    for r, n in [(etat["recettes"][c], g["personnes"]) for c, m in zip(cases, moments) if m in nutrition.PARTS and c] + list(avec):
        for i, q in calcul.besoins(r, n)[0].items():
            base[i] = base.get(i, 0) + q
    if any(cases[k] is None for k in plats):
        remplies, message = moteur.planifier(calcul, etat["recettes"], fiches, g, [cases[k] for k in plats], base=base)
        for k, r in zip(plats, remplies):
            cases[k] = r
    return cases, message


def _avec(cases):
    return servis([{**c, "recette": None} for c in cases])


def _total(cases):
    return moteur.Calcul(etat["catalogue"], etat["reglages"]).liste(servis(cases))["total"]


def _completer(cases):
    """Complète les repas dont « avec » vaut None."""
    calcul = moteur.Calcul(etat["catalogue"], etat["reglages"])
    fiches = {i: calcul.fiche(r) for i, r in etat["recettes"].items()}
    g = {**etat["reglages"], "budget": max(5, etat["reglages"]["budget"] - depense())}
    repas = [{**c, "recette": None, "avec": []} if clos(c) else {**c, "avec": c.get("avec", [])} for c in cases]
    for c, a in zip(cases, moteur.completer_repas(calcul, etat["recettes"], fiches, g, repas)):
        if not clos(c):
            c["avec"] = a


def a_complets(d):
    """Ajoute ou retire ce qui complète les plats, sans changer les plats."""
    g, plan = etat["reglages"], etat["plan"]
    g["complets"] = bool(d.get("actif"))
    if not plan:
        return "Ce sera fait dans votre prochaine semaine." if g["complets"] else ""
    for c in plan["cases"]:
        if not clos(c):
            c["avec"] = None if g["complets"] else []
    plan["note"] = ""
    _completer(plan["cases"])
    if not g["complets"]:
        return "Compléments retirés."
    return "Repas complétés." + (" Le budget est dépassé : « Refaire ma semaine » réajuste les plats." if _total(plan["cases"]) + depense() > g["budget"] else "")


def a_planifier(d):
    a_reglages(d)
    g = etat["reglages"]
    if not etat["recettes"]:
        raise Erreur("Ajoutez d'abord des recettes.")
    debut = str(d.get("debut") or date.today().isoformat())[:10]
    try:
        date.fromisoformat(debut)
    except ValueError:
        raise Erreur("Date de début illisible.")
    etat["historique"] = {i: sorted(l)[-10:] for i, l in menus(max(debut, date.today().isoformat())).items()}
    gardees, finis = {}, {}
    if etat["plan"]:
        if etat["plan"]["debut"] == debut:                # même semaine : les repas cuisinés et les achats restent
            finis = {(c["jour"], c["moment"]): c for c in etat["plan"]["cases"] if clos(c) and c["recette"]}
        else:
            etat["plan"]["achats"] = []
        gardees = {(c["jour"], c["moment"]): c for c in etat["plan"]["cases"] if c.get("verrou") and c["recette"] and not clos(c)
                   # autre semaine : un plat gardé mais déjà mangé n'est pas reconduit
                   and (etat["plan"]["debut"] == debut or (date.fromisoformat(etat["plan"]["debut"]) + timedelta(days=c["jour"])).isoformat() >= max(debut, date.today().isoformat()))}
    paye = depense()
    creneaux = [(j, m) for j in range(g["jours"]) for m in g["moments"]]
    # un repas gardé conserve ses compléments ; les autres en reçoivent si l'option est active
    deja = {k: (c.get("avec") or None) if g["complets"] else c.get("avec") or [] for k, c in gardees.items()}
    a_completer = [k for k in creneaux if g["complets"] and k[1] not in nutrition.PARTS and not deja.get(k) and k not in finis]
    reserve, mieux = .7 * g["personnes"] * len(a_completer), None
    for _ in range(4):
        ids, message = _remplir(["" if k in finis else gardees[k]["recette"] if k in gardees else None for k in creneaux], [m for _, m in creneaux], reserve=reserve, debut=debut,
                                avec=_avec([{"personnes": g["personnes"], "avec": a} for a in deja.values() if a]))
        cases = [finis[j, m] if (j, m) in finis else {"jour": j, "moment": m, "recette": r, "personnes": g["personnes"], "verrou": (j, m) in gardees,
                  "avec": deja[j, m] if (j, m) in deja else None if (j, m) in a_completer else []} for (j, m), r in zip(creneaux, ids)]
        if not a_completer:
            mieux = (0, cases, message)
            break
        _completer(cases)
        total = _total(cases) + paye
        if mieux is None or total < mieux[0]:
            mieux = (total, cases, message)
        if total <= g["budget"]:
            break
        reserve += total - g["budget"] + 1
    total, cases, message = mieux
    if (a_completer or paye) and message.startswith("Budget trop serré"):
        message = "" if a_completer else "Budget dépassé avec ces changements."
    if total > g["budget"]:
        message = ("Budget trop serré pour des repas complets : voici une proposition à %s €. Cochez ce que vous avez déjà ou retirez des "
                   "compléments. " % ("%.2f" % total).replace(".", ",") + message).strip()
    etat["plan"] = {"debut": debut, "cases": cases, "note": message, "achats": (etat["plan"] or {}).get("achats", [])}
    etat["coches"] = []


def _mesure(v, mini, maxi, quoi):
    try:
        x = moteur.nombre(re.sub(r"[^\d.,]", "", str(v)))
    except ValueError:
        raise Erreur("%s : un nombre est attendu." % quoi)
    if quoi == "Taille" and x < 3:                         # 1,65 m
        x *= 100
    if not mini <= x <= maxi:
        raise Erreur("%s : vérifiez la valeur saisie." % quoi)
    return round(x, 1)


def a_profil(d):
    """Objectif maigrir. Les mesures restent dans le fichier de données de cet ordinateur."""
    g = etat["reglages"]
    if d.get("effacer"):
        g["profil"] = None
        return "Objectif et mesures effacés." + (" Votre courbe de poids reste dans Suivi, où vous pouvez l'effacer." if etat.get("poids") else "")
    p = {"maigrir": True, "poids": _mesure(d.get("poids"), 30, 350, "Poids"), "taille": _mesure(d.get("taille"), 120, 230, "Taille"),
         "age": int(_mesure(d.get("age"), 10, 110, "Âge")), "sexe": d.get("sexe") if d.get("sexe") in ("f", "h") else "",
         "activite": d.get("activite") if d.get("activite") in nutrition.ACTIVITES else "leger"}
    r = nutrition.repere(p)
    if "refus" in r:
        raise Erreur(r["refus"])
    g["profil"] = p
    if etat.get("poids"):                                 # courbe déjà commencée : elle reçoit la nouvelle mesure
        auj = date.today().isoformat()
        etat["poids"] = [x for x in etat["poids"] if x["date"] != auj] + [{"date": auj, "kg": p["poids"]}]
    if etat["plan"]:
        a_planifier({"debut": etat["plan"]["debut"]})
    return "Repère : %d kcal par jour, environ %d par plat." % (r["jour"], r["plat"])


def a_journee(d):
    """Ajoute ou retire petits déjeuners et collations sans toucher aux plats déjà prévus."""
    g, plan = etat["reglages"], etat["plan"]
    g["moments"] = [m for m in MOMENTS if (m in nutrition.PARTS and d.get("actif")) or (m not in nutrition.PARTS and m in g["moments"])] or ["soir"]
    if not plan:
        return "Ils seront prévus dans votre prochaine semaine."
    cases = [c for c in plan["cases"] if c["moment"] not in nutrition.PARTS or clos(c)]
    if d.get("actif"):
        cases += [{"jour": j, "moment": m, "recette": None, "personnes": g["personnes"], "verrou": False, "avec": []}
                  for j in sorted({c["jour"] for c in plan["cases"]}) for m in nutrition.PARTS
                  if (j, m) not in {(c["jour"], c["moment"]) for c in cases}]
        cases.sort(key=lambda c: (c["jour"], MOMENTS.index(c["moment"])))
        remplies, _ = _remplir(["" if clos(c) else c["recette"] or (None if c["moment"] in nutrition.PARTS else "") for c in cases], [c["moment"] for c in cases])
        for c, r in zip(cases, remplies):
            if not clos(c):
                c["recette"] = r or None
    plan["cases"], plan["note"] = cases, ""
    if not d.get("actif"):
        return "Petits déjeuners et collations retirés."
    total = _total(cases) + depense()
    return "Petits déjeuners et collations ajoutés." + (" Le budget est dépassé : « Refaire ma semaine » réajuste les plats." if total > g["budget"] else "")


def a_frigo(d):
    """Restes à finir : saisie libre (« 3 carottes, 500 g de poulet »), quantité corrigée, retrait."""
    g = etat["reglages"]
    frigo = dict(g["frigo"])
    message = ""
    if d.get("vider"):
        frigo = {}
    elif "retirer" in d:
        frigo.pop(d["retirer"], None)
    elif "id" in d:
        frigo[ingredient(d["id"])["id"]] = _mesure(d.get("qte"), .1, 50000, "Quantité")
    else:
        lecteur, inconnus = moteur.Lecteur(etat["catalogue"]), []
        for ligne in re.split(r"\n|;|,(?!\d)|\s+et\s+", str(d.get("texte", ""))[:2000]):
            ligne = re.sub(r"^\s*(?:(?:un|des|le|les)\s+)?restes?\s+(?:de\s+|d['’]\s*|du\s+)?", "", ligne, flags=re.I).strip()
            if not ligne:
                continue
            a = lecteur.analyser(ligne)
            if not a["ing"]:
                inconnus.append(ligne)
                continue
            ing = etat["catalogue"][a["ing"]]
            q = (1 if ing["base"] == "p" else ing["piece"]) if a["estime"] else a["qte"]
            if q > 0:
                frigo[a["ing"]] = round(min(q, 50000), 1)
        if inconnus:
            message = "Non reconnu : %s. Essayez un nom plus simple." % ", ".join(inconnus)
    g["frigo"] = frigo
    return message


def a_aime_pas(d):
    """Remplace la liste, puis change les repas concernés (sauf ceux que l'on a choisi de garder)."""
    mots = []
    for m in d.get("mots", [])[:60]:
        m = " ".join(str(m).split())[:40]
        if moteur.normaliser(m) and moteur.normaliser(m) not in map(moteur.normaliser, mots):
            mots.append(m)
    etat["reglages"]["aimePas"] = mots
    n = _remplacer(lambda c, calcul: not c["verrou"] and calcul.deteste(etat["recettes"][c["recette"]]))
    return "Liste enregistrée" + (", %d repas remplacé%s." % (n, "s" if n > 1 else "") if n else ".")


def a_appareils(d):
    """Appareils présents à la maison ; None : pas encore choisi, tout est proposé."""
    g = etat["reglages"]
    g["appareils"] = None if d.get("effacer") else [a for a in appareils.NOMS if a in d.get("liste", [])]
    n = _remplacer(lambda c, _: not c["verrou"] and appareils.manquants(etat["recettes"][c["recette"]].get("appareils"), g["appareils"]))
    return ("Tous les appareils sont acceptés" if g["appareils"] is None else "Appareils enregistrés") + (", %d repas remplacé%s." % (n, "s" if n > 1 else "") if n else ".")


def _remplacer(refuse):
    """Propose autre chose pour les repas à venir que « refuse » désigne ; renvoie leur nombre."""
    if not etat["plan"]:
        return 0
    calcul, cases, debut = moteur.Calcul(etat["catalogue"], etat["reglages"]), etat["plan"]["cases"], date.fromisoformat(etat["plan"]["debut"])
    complets = etat["reglages"]["complets"]
    a_venir = [c for c in cases if not clos(c) and debut + timedelta(days=c["jour"]) >= date.today()]
    for c in a_venir:                                     # compléments refusés : recalculés, ou seulement retirés
        avec = c.get("avec") or []
        reste = [i for i in avec if not calcul.deteste(etat["recettes"][i])]
        c["avec"] = None if complets and len(reste) < len(avec) else reste
    vises = [k for k, c in enumerate(cases) if any(c is x for x in a_venir) and c["recette"] and refuse(c, calcul)]
    if vises:
        nouvelles, note = _remplir([None if k in vises else "" if clos(c) else c["recette"] or "" for k, c in enumerate(cases)], [c["moment"] for c in cases],
                                   avec=_avec([c for k, c in enumerate(cases) if k not in vises]))
        for k in vises:
            cases[k].update(recette=nouvelles[k], avec=None if complets else [], verrou=False)
        etat["plan"]["note"] = note
    _completer(cases)
    return len(vises)


SEUILS = {"p": .1, "g": 2, "ml": 2}                       # en dessous, on considère que c'est fini


def _cuisiner(c, fait):
    """Retire du frigo ce que le repas utilise ; « pas cuisiné » remet exactement ce qui avait été retiré."""
    frigo = etat["reglages"]["frigo"] = dict(etat["reglages"]["frigo"])
    if c.get("fait"):
        for i, q in c.pop("pris", {}).items():
            if i in etat["catalogue"]:
                frigo[i] = round(frigo.get(i, 0) + q, 2)
    c["fait"] = c["saute"] = False
    if not fait:
        return
    calcul, besoins = moteur.Calcul(etat["catalogue"], etat["reglages"]), {}
    for r, n in servis([c]):
        for i, q in calcul.besoins(r, n)[0].items():
            besoins[i] = besoins.get(i, 0) + q
    c["fait"], c["pris"] = True, {}
    for i, q in besoins.items():
        if not frigo.get(i):
            continue
        ing, dispo = etat["catalogue"][i], frigo[i]
        reste = round(dispo - q, 2)
        if reste < (.3 if ing["rayon"] in moteur.FONDS and ing["base"] != "p" else SEUILS[ing["base"]]):
            del frigo[i]
            reste = 0
        else:
            frigo[i] = reste
        c["pris"][i] = round(dispo - reste, 2)


def a_cuisines(d):
    """Réponse groupée : quels repas passés ont été cuisinés."""
    cases = (etat["plan"] or {"cases": []})["cases"]
    for cle in ("faits", "non"):
        for n in d.get(cle, [])[:100]:
            c = cases[entier(n, 0, len(cases) - 1)] if cases else {}
            if c.get("recette") and not clos(c):
                if cle == "faits":
                    _cuisiner(c, True)
                else:
                    c["saute"] = True
    return "Frigo mis à jour."


def _ticket(jour, total):
    l = etat.setdefault("tickets", [])
    t = {"id": "t%d" % (1 + max([int(x["id"][1:]) for x in l], default=-1)), "date": jour, "total": total}
    l.append(t)
    l.sort(key=lambda x: x["date"])
    return t


def _jour(v):
    try:
        j = date.fromisoformat(str(v or date.today().isoformat())[:10])
    except ValueError:
        raise Erreur("Date illisible.")
    if j > date.today():
        raise Erreur("Cette date n'est pas encore arrivée.")
    return j.isoformat()


def a_depense(d):
    """Dépenses réelles : ajout à la main, correction ou suppression d'un ticket."""
    if "id" not in d:
        _ticket(_jour(d.get("date")), prix(d.get("total")))
        return "Dépense ajoutée."
    t = next((x for x in etat.get("tickets", []) if x["id"] == d["id"]), None)
    if not t:
        raise Erreur("Dépense introuvable.")
    lie = next((a for a in (etat["plan"] or {}).get("achats", []) if a.get("ticket") == t["id"]), None)
    if d.get("supprimer"):
        if lie:
            raise Erreur("Ces courses sont rangées dans votre frigo : annulez le rangement dans la page Courses.")
        etat["tickets"].remove(t)
        return "Dépense supprimée."
    t["total"], t["date"] = prix(d.get("total")), _jour(d.get("date") or t["date"])
    etat["tickets"].sort(key=lambda x: x["date"])
    if lie:                                               # le budget restant de la semaine suit le montant payé
        lie["total"], lie["date"] = t["total"], t["date"]
    return "Montant corrigé."


def a_poids(d):
    """Courbe de poids, facultative. Reste dans le fichier de données de cet ordinateur."""
    l, g = etat.get("poids", []), etat["reglages"]
    if d.get("effacer"):
        etat["poids"] = []
        return "Courbe de poids effacée."
    if d.get("supprimer"):
        etat["poids"] = [p for p in l if p["date"] != d["supprimer"]]
        return "Pesée supprimée."
    jour, kg = _jour(d.get("date")), _mesure(d.get("kg"), 30, 350, "Poids")
    etat["poids"] = l = sorted([p for p in l if p["date"] != jour] + [{"date": jour, "kg": kg}], key=lambda p: p["date"])
    if g.get("profil") and l[-1]["date"] == jour:         # le repère de calories suit la dernière pesée
        p = {**g["profil"], "poids": kg}
        r = nutrition.repere(p)
        if "refus" in r:
            g["profil"] = None
            return "Pesée enregistrée. Votre objectif « maigrir » est arrêté : votre poids passe sous la zone recommandée. Parlez-en à votre médecin."
        g["profil"] = p
        return "Pesée enregistrée. Votre repère passe à %d kcal par jour pour vos prochains menus." % r["jour"]
    return "Pesée enregistrée."


def a_ranger(d):
    """Courses faites : les paquets achetés entrent au frigo. « annuler » défait le dernier rangement."""
    g, plan = etat["reglages"], etat["plan"]
    if not plan:
        raise Erreur("Créez d'abord un planning.")
    frigo = dict(g["frigo"])
    if d.get("annuler"):
        if not plan.get("achats"):
            raise Erreur("Aucun achat à annuler.")
        achat = plan["achats"].pop()
        etat["tickets"] = [t for t in etat.get("tickets", []) if t["id"] != achat.get("ticket")]
        for i, q in achat["quantites"].items():
            reste = round(frigo.get(i, 0) - q, 2)
            frigo.pop(i, None)
            if reste > SEUILS[etat["catalogue"][i]["base"]]:
                frigo[i] = reste
        g["frigo"] = frigo
        return "Rangement annulé : la liste est revenue."
    choisis = set(d["ids"]) if "ids" in d else None
    achats = [a for a in vue()["liste"]["articles"] if not a["placard"] and (choisis is None or a["id"] in choisis)]
    if not achats:
        raise Erreur("Rien à ranger : cochez d'abord vos articles.")
    quantites = {}
    for a in achats:
        ing = etat["catalogue"][a["id"]]
        tailles = {p["nom"]: moteur.en_base(ing, p["qte"], p["unite"]) for p in ing["produits"]}
        # un paquet à peine trop petit est accepté par la liste : il compte alors pour le besoin entier
        quantites[a["id"]] = round(max(sum(tailles[x["nom"]] * x["nb"] for x in a["achats"]), a["besoin"]), 2)
        frigo[a["id"]] = round(frigo.get(a["id"], 0) + quantites[a["id"]], 2)
        _basculer(etat["coches"], a["id"], False)
    g["frigo"] = frigo
    ticket = _ticket(date.today().isoformat(), round(sum(a["prix"] or 0 for a in achats), 2))
    plan.setdefault("achats", []).append({"date": ticket["date"], "total": ticket["total"], "quantites": quantites, "ticket": ticket["id"]})
    return "%d produit%s rangé%s. Cochez vos repas au fur et à mesure : le frigo se met à jour." % (
        len(achats), "s" if len(achats) > 1 else "", "s" if len(achats) > 1 else "")


def a_case(d):
    if not etat["plan"]:
        raise Erreur("Créez d'abord un planning.")
    n = entier(d.get("index"), 0, len(etat["plan"]["cases"]) - 1)
    c = etat["plan"]["cases"][n]
    if "fait" in d:
        if not c["recette"]:
            raise Erreur("Choisissez d'abord un plat.")
        _cuisiner(c, bool(d["fait"]))
        return "Repas cuisiné : frigo mis à jour." if c["fait"] else "Repas remis à cuisiner."
    if clos(c):
        raise Erreur("Ce repas est terminé. Pour le modifier, indiquez d'abord qu'il reste à cuisiner.")
    etat["plan"]["note"] = ""
    if "personnes" in d:
        c["personnes"] = entier(d["personnes"], 1, 20)
    if "verrou" in d:
        c["verrou"] = bool(d["verrou"])
    if "echanger" in d:
        autre = etat["plan"]["cases"][entier(d["echanger"], 0, len(etat["plan"]["cases"]) - 1)]
        if clos(autre):
            raise Erreur("Ce repas est terminé : il ne peut plus être échangé.")
        if (c["moment"] in nutrition.PARTS or autre["moment"] in nutrition.PARTS) and c["moment"] != autre["moment"]:
            raise Erreur("Ces deux repas ne s'échangent pas.")
        for x in (c, autre):
            x.setdefault("avec", [])
        for k in ("recette", "verrou", "avec"):
            c[k], autre[k] = autre[k], c[k]
        return "Repas échangés."
    if "recette" in d:
        c["recette"] = recette(d["recette"])["id"] if d["recette"] else None
        c["avec"] = None if c["recette"] and etat["reglages"]["complets"] else []
        _completer(etat["plan"]["cases"])
    if "avec" in d:                                       # choix à la main, ou « auto » pour une nouvelle proposition
        if not c["recette"] or c["moment"] in nutrition.PARTS:
            raise Erreur("Choisissez d'abord un plat.")
        if d["avec"] == "auto":
            c["avec"] = None
            _completer(etat["plan"]["cases"])
        else:
            c["avec"] = [i for i in dict.fromkeys(map(str, d["avec"])) if recette(i)["type"] == complements.TYPE][:8]
    if d.get("auto"):
        ancien = c["recette"]
        cases = ["" if clos(x) else x["recette"] or "" for x in etat["plan"]["cases"]]
        cases[n] = None
        nouvelles, message = _remplir(cases, [x["moment"] for x in etat["plan"]["cases"]], ancien,
                                       avec=_avec([x for x in etat["plan"]["cases"] if x is not c]))
        if not nouvelles[n]:
            return "Pas d'autre recette pour ces critères."
        c["recette"], c["avec"] = nouvelles[n], None if etat["reglages"]["complets"] else []
        _completer(etat["plan"]["cases"])
        return message


def _basculer(liste, v, actif):
    if actif and v not in liste:
        liste.append(v)
    elif not actif and v in liste:
        liste.remove(v)


def a_placard(d):
    _basculer(etat["reglages"]["placard"], ingredient(d.get("id"))["id"], d.get("actif"))


def a_coche(d):
    _basculer(etat["coches"], ingredient(d.get("id"))["id"], d.get("actif"))


def a_choix(d):
    i = ingredient(d.get("id"))["id"]
    etat["reglages"]["choix"].pop(i, None)
    if d.get("produit"):
        etat["reglages"]["choix"][i] = str(d["produit"])


def a_produits(d):
    """Ajoute ou met à jour des produits : saisie à la main ou relevé depuis la page Leclerc."""
    n = 0
    for p in d.get("produits", [])[:200]:
        ing, nom = ingredient(p.get("ing")), str(p.get("nom", "")).strip()[:120]
        if not nom:
            raise Erreur("Indiquez le nom du produit.")
        neuf = moteur.produit(nom, prix(p.get("prix")), str(p.get("pu", ""))[:60], date.today().isoformat())
        cle = moteur.normaliser(nom)
        meme = [k for k, x in enumerate(ing["produits"]) if moteur.normaliser(x["nom"]) == cle
                or (x["qte"] == neuf["qte"] and _proches(x["nom"], nom))]
        if meme:
            vieux = ing["produits"][meme[0]]
            if vieux["prix"] != neuf["prix"]:
                neuf["avant"] = vieux["prix"]
            elif "avant" in vieux:
                neuf["avant"] = vieux["avant"]
            if etat["reglages"]["choix"].get(ing["id"]) == ing["produits"][meme[0]]["nom"]:
                etat["reglages"]["choix"][ing["id"]] = nom
            ing["produits"][meme[0]] = neuf
        else:
            ing["produits"].append(neuf)
        n += 1
    return "%d prix enregistré%s." % (n, "s" if n > 1 else "")


def a_verifier(d):
    """Réponse de la vérification guidée pour un produit : prix inchangé, nouveau prix, ou introuvable au drive."""
    ing = ingredient(d.get("ing"))
    p = next((x for x in ing["produits"] if x["nom"] == d.get("nom")), None)
    if not p:
        raise Erreur("Ce produit n'est plus dans la liste.")
    p["date"] = date.today().isoformat()
    if d.get("absent"):
        p["absent"] = True
        return
    p.pop("absent", None)
    if "prix" in d:
        neuf = round(prix(d["prix"]), 2)
        if not p["prix"] / 4 <= neuf <= p["prix"] * 4 and not d.get("sur"):
            raise Erreur("%s € au lieu de %s € : vérifiez, c'est bien le prix du paquet ?" % tuple(("%.2f" % x).replace(".", ",") for x in (neuf, p["prix"])))
        if neuf != p["prix"]:                             # la contenance ne change pas : le prix au kilo suit
            p["pu"] = re.sub(r"\d+(?:[.,]\d+)?", lambda m: ("%.2f" % (moteur.nombre(m.group()) * neuf / p["prix"])).replace(".", ","), p["pu"], count=1)
            p["avant"], p["prix"] = p["prix"], neuf


def _proches(a, b):
    """Même produit écrit un peu différemment (ordre des mots, tirets)."""
    vide = {"de", "a", "en", "et", "la", "le", "au", "surgele", "sachet"}
    x, y = (set(moteur.normaliser(t).split()) - vide for t in (a, b))
    return len(x & y) >= .8 * max(len(x | y), 1)


def a_supprimer_produit(d):
    ing = ingredient(d.get("id"))
    ing["produits"] = [p for p in ing["produits"] if p["nom"] != d.get("produit")]


def a_associer(d):
    """Apprend un ingrédient non reconnu : rattaché à un existant ou créé."""
    _, _, reste = moteur.lire_ligne(str(d.get("texte", "")))
    mot = moteur.normaliser(re.sub(r"\([^)]*\)", " ", str(d.get("mot") or reste)))
    if not mot:
        raise Erreur("Indiquez le nom de l'ingrédient.")
    if d.get("id") == "__ignorer":
        ident = "ignore_" + re.sub(r"\W+", "_", mot)
        etat["catalogue"][ident] = {"id": ident, "nom": mot.capitalize(), "rayon": "Divers", "base": "p", "piece": 100, "mesures": {}, "tags": [],
                                    "synonymes": [mot], "produits": []}
        _basculer(etat["reglages"]["placard"], ident, True)
        return "Ingrédient ignoré : considéré comme déjà chez vous."
    if d.get("id"):
        ing = ingredient(d["id"])
    else:
        ident = "perso_" + re.sub(r"\W+", "_", mot)
        rayon = d.get("rayon") if d.get("rayon") in moteur.RAYONS else "Divers"
        ing = etat["catalogue"].setdefault(ident, {"id": ident, "nom": str(d.get("mot") or reste).strip().capitalize()[:60], "rayon": rayon,
                                                   "base": "g", "piece": 100, "mesures": {}, "tags": [], "synonymes": [], "produits": []})
    if mot not in ing["synonymes"]:
        ing["synonymes"].append(mot)
    return "« %s » est maintenant reconnu." % mot


ACTIONS = {"importer": a_importer, "recette": a_recette, "reglages": a_reglages, "planifier": a_planifier, "case": a_case, "placard": a_placard,
           "coche": a_coche, "choix": a_choix, "produits": a_produits, "verifier": a_verifier, "supprimer-produit": a_supprimer_produit, "associer": a_associer,
           "profil": a_profil, "aime-pas": a_aime_pas, "frigo": a_frigo, "journee": a_journee, "complets": a_complets, "ranger": a_ranger, "cuisines": a_cuisines, "depense": a_depense, "poids": a_poids, "appareils": a_appareils, "telephone": a_telephone}
TYPES = {".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml"}


def _scripts():
    """Seuls les scripts écrits dans index.html peuvent s'exécuter : chacun est reconnu à son empreinte."""
    with open(os.path.join(PAGES, "index.html"), encoding="utf-8", newline="") as f:
        l = re.findall(r"<script>(.*?)</script>", f.read(), re.S)
    return "".join(" 'sha256-%s'" % base64.b64encode(hashlib.sha256(t.encode()).digest()).decode() for t in l)


CSP = ("default-src 'self'; script-src 'self'" + _scripts() + "; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; "
       "img-src 'self' https: http: data:; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'; object-src 'none'")


def compte(action, d, qui, adresse, jeton):
    """Inscription, connexion, etc. Renvoie (compte, nouveau témoin ou None, code de secours à montrer, message)."""
    txt = {k: d.get(k) if isinstance(d.get(k), str) else "" for k in ("nom", "mdp", "neuf", "code")}
    if action in ("connexion", "secours"):
        frein.passer(("ip", adresse), 40, 900)
        frein.passer(("nom", txt["nom"].strip().casefold()[:40], adresse), 8, 900)
        frein.passer(("nom", txt["nom"].strip().casefold()[:40]), 60, 900)
        if action == "connexion":
            i, t = comptes.connecter(txt["nom"], txt["mdp"])
            return i, t, "", "Bonjour %s." % comptes.comptes[i]["nom"]
        i, t, code = comptes.recuperer(txt["nom"], txt["code"], txt["neuf"])
        return i, t, code, "Mot de passe changé."
    if action == "inscription":
        mod_comptes.lire_mdp(txt["mdp"], mod_comptes.lire_nom(txt["nom"]))   # une faute de frappe ne compte pas comme un essai
        frein.passer(("inscription", adresse), 20, 3600)
        reprendre = bool(d.get("reprendre")) and qui == "maison"
        with chez("maison" if reprendre else None):
            donnees = mod_comptes.compresser(plier(etat)) if reprendre else ""
        i, t, code = comptes.inscrire(txt["nom"], txt["mdp"], donnees)
        if reprendre:
            with verrou:
                maison["reprise"] = comptes.comptes[i]["nom"]
                enregistrer()
        return i, t, code, ""
    if qui in (None, "maison"):
        raise ErreurCompte("Connectez-vous d'abord.")
    if action == "deconnexion":
        comptes.deconnecter(qui, jeton)
        return None, "", "", "Vous êtes déconnecté."
    frein.passer(("mdp", qui), 8, 900)
    if action == "mot-de-passe":
        return qui, comptes.changer(qui, txt["mdp"], txt["neuf"]), "", "Mot de passe changé. Vos autres appareils sont déconnectés."
    if action == "supprimer":
        comptes.supprimer(qui, txt["mdp"])
        with verrou:
            en_memoire.pop(qui, None)
        return None, "", "", "Votre compte et ses données sont supprimés."
    raise ErreurCompte("Action inconnue.")


class Serveur(BaseHTTPRequestHandler):
    server_version = "PanierMalin"
    timeout = 30
    jeton = None

    def log_message(self, *a):
        pass

    def repondre(self, code, corps, type_="application/json"):
        if not isinstance(corps, bytes):
            corps = json.dumps(corps, ensure_ascii=False, separators=(",", ":")).encode()
        self.send_response(code)
        if len(corps) > 2000 and "gzip" in self.headers.get("Accept-Encoding", "") and (PUBLIC or self.server.telephone):
            corps = gzip.compress(corps, 5)
            self.send_header("Content-Encoding", "gzip")
        self.send_header("Content-Type", type_ + "; charset=utf-8")
        self.send_header("Content-Length", str(len(corps)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", CSP)
        if PUBLIC:
            self.send_header("Strict-Transport-Security", "max-age=31536000")
        if self.jeton is not None:                        # connexion : témoin illisible par la page ; vide : déconnexion
            self.send_header("Set-Cookie", "session=%s; Path=/; Max-Age=%d; HttpOnly; SameSite=Lax%s" % (self.jeton, mod_comptes.SESSION if self.jeton else 0, "; Secure" if PUBLIC else ""))
        self.end_headers()
        self.wfile.write(corps)

    def _cookie(self, nom):
        m = re.search(r"(?:^|;\s*)%s=([\w-]+)" % nom, self.headers.get("Cookie", ""))
        return m.group(1) if m else ""

    def _qui(self):
        """Compte connecté, sinon la semaine de ce Mac tant que personne ne l'a reprise, sinon simple visiteur."""
        return comptes.qui(self._cookie("session")) or (None if PUBLIC or maison.get("reprise") else "maison")

    def _adresse(self):
        """Adresse du visiteur, pour limiter les essais. En ligne, elle est ajoutée en dernier par l'hébergeur."""
        return self.headers.get("X-Forwarded-For", "").split(",")[-1].strip() if PUBLIC else self.client_address[0]

    def _local(self):
        """Seule cette page peut piloter l'application : sur cet ordinateur, ou sur un téléphone qui a la clé."""
        if self.server.telephone:
            origine = self.headers.get("Origin")
            m = re.search(r"(?:^|;\s*)panier=([\w-]+)", self.headers.get("Cookie", ""))
            return (self.headers.get("Host") == self.server.hote and (not origine or origine == "http://" + self.server.hote)
                    and bool(m and maison.get("telephone")) and hmac.compare_digest(m.group(1), maison["telephone"]))
        origine = self.headers.get("Origin")
        if PUBLIC:
            return self.headers.get("Host", "").lower() in HOTES and (not origine or origine.lower() in ["https://" + h for h in HOTES])
        hotes = {"localhost:%d" % PORT, "127.0.0.1:%d" % PORT}
        return self.headers.get("Host") in hotes and (not origine or urllib.parse.urlsplit(origine).netloc in hotes)

    def _ouvrir(self, cle):
        """Lien du code à scanner : dépose la clé dans le navigateur du téléphone, puis ouvre la liste."""
        if self.headers.get("Host") != self.server.hote or not maison.get("telephone") or not hmac.compare_digest(cle.encode(), maison["telephone"].encode()):
            return self._refus()
        self.send_response(303)
        self.send_header("Set-Cookie", "panier=%s; Path=/; Max-Age=31536000; HttpOnly; SameSite=Lax" % maison["telephone"])
        self.send_header("Location", "/#courses")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _refus(self):
        page = ('<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Panier Malin</title>'
                '<body style="font:18px system-ui;padding:40px 24px"><h1>Téléphone non relié</h1><p>Sur votre Mac, ouvrez Panier Malin, puis Courses, '
                '« Sur mon téléphone », et scannez le code affiché.</p>')
        self.repondre(403, page.encode(), "text/html")

    def do_GET(self):
        self.jeton = None
        if self.path == "/sante":                         # l'hébergeur vérifie que le site répond
            return self.repondre(200, {"ok": True})
        if self.server.telephone and self.path.startswith("/ouvrir/"):
            return self._ouvrir(self.path[8:])
        if not self._local():
            return self._refus() if self.server.telephone and not self.path.startswith("/api/") else self.repondre(403, {"erreur": "Accès refusé."})
        url = urllib.parse.urlsplit(self.path)
        if url.path == "/api/etat":
            comptes.rafraichir()
            qui = self._qui()
            if qui is None and not self.server.telephone:  # même page pour tous les visiteurs : calculée une fois par jour
                with verrou:
                    if accueil.get("jour") != date.today().isoformat() or accueil.get("base") is not _base():
                        with chez(None):
                            accueil.update(jour=date.today().isoformat(), base=_base(), corps=json.dumps({**vue("", False, None), "version": ""}, ensure_ascii=False).encode())
                return self.repondre(200, accueil["corps"])
            with chez(qui):
                # la page redemande souvent : rien n'est renvoyé si rien n'a changé
                version = "%s.%s.%s" % (qui or "", date.today().isoformat(), comptes.donnees(qui)[1]) if qui in comptes.comptes else ""
                if version and dict(urllib.parse.parse_qsl(url.query)).get("v") == version:
                    return self.repondre(200, {"pareil": True})
                corps = {**vue("", self.server.telephone, qui), "version": version}
            return self.repondre(200, corps)
        if url.path == "/api/compte/donnees":
            qui = comptes.qui(self._cookie("session"))
            if not qui:
                return self.repondre(401, {"erreur": "Connectez-vous d'abord."})
            with chez(qui):
                c = comptes.comptes[qui]
                return self.repondre(200, {"nom": c["nom"], "inscription": c["cree"], **plier(etat)})
        if url.path == "/api/telephone" and not self.server.telephone and not PUBLIC:
            if self._qui() is None:
                return self.repondre(401, {"erreur": "Connectez-vous pour relier un téléphone."})
            try:
                with verrou:
                    return self.repondre(200, lien_telephone())
            except Erreur as e:
                return self.repondre(400, {"erreur": str(e)})
        if url.path == "/api/chercher":
            q, qui = dict(urllib.parse.parse_qsl(url.query)), self._qui()
            if qui is None:
                return self.repondre(401, {"erreur": "Créez un compte pour chercher et ajouter des recettes."})
            try:
                if PUBLIC:
                    frein.passer(("recherche", qui), 40, 3600)
                return self.repondre(200, {"resultats": imports.chercher(q.get("q", "").strip()[:80], q.get("site", "marmiton"))})
            except (imports.ErreurImport, ErreurCompte) as e:
                return self.repondre(400, {"erreur": str(e)})
        nom = "index.html" if url.path == "/" else url.path.lstrip("/")
        chemin = os.path.join(PAGES, nom)
        if re.match(r"^[\w-]+\.(html|css|js|svg)$", nom) and os.path.isfile(chemin):
            with open(chemin, "rb") as f:
                return self.repondre(200, f.read(), TYPES[os.path.splitext(nom)[1]])
        self.repondre(404, {"erreur": "Page introuvable."})

    def do_POST(self):
        self.jeton = None
        nom = self.path.replace("/api/", "", 1)
        action = ACTIONS.get(nom)
        if not self._local() or self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            return self.repondre(403, {"erreur": "Accès refusé."})
        if not (action or nom.startswith("compte/")) or (action is a_telephone and (self.server.telephone or PUBLIC)):
            return self.repondre(404, {"erreur": "Action inconnue."})
        try:
            corps = self.rfile.read(min(max(int(self.headers.get("Content-Length", 0)), 0), 1_000_000))
            d, qui, ici = json.loads(corps or b"{}"), self._qui(), self.server.telephone
            if not isinstance(d, dict):
                raise ValueError("objet attendu")
            if nom.startswith("compte/"):
                qui, jeton, code, message = compte(nom[7:], d, qui, self._adresse(), self._cookie("session"))
                with chez(qui):
                    corps = {**vue(message, ici, qui), "code": code}
                self.jeton = jeton
                return self.repondre(200, corps)
            if qui is None:
                return self.repondre(401, {"erreur": "Créez un compte ou connectez-vous pour continuer."})
            extra = ()
            if action is a_importer:                      # le téléchargement ne doit pas bloquer le reste
                if PUBLIC:
                    frein.passer(("recherche", qui), 40, 3600)
                extra = (imports.importer(str(d.get("url", ""))),)
            with chez(qui):
                message = action(d, *extra)
                enregistrer() if action is a_telephone else garder(qui)
                corps = vue(message or "", ici, qui)
            self.repondre(200, corps)
        except (Erreur, ErreurCompte, imports.ErreurImport) as e:
            self.repondre(400, {"erreur": str(e)})
        except (ValueError, TypeError, AttributeError, KeyError) as e:
            print("Requête invalide :", repr(e)[:200], file=sys.stderr)
            self.repondre(400, {"erreur": "Demande invalide."})


if __name__ == "__main__":
    adresse = "http://localhost:%d" % PORT
    try:
        serveur = Ecoute(("0.0.0.0" if PUBLIC else "127.0.0.1", PORT), Serveur)
    except OSError:
        print("Le site semble déjà ouvert : " + adresse)
        webbrowser.open(adresse)
        sys.exit(0)
    print("Panier Malin est ouvert : %s\nLaissez cette fenêtre ouverte. Pour arrêter : Ctrl+C" % adresse)
    if maison.get("telephone"):
        try:
            ouvrir_wifi()
        except Erreur as e:
            print("Accès téléphone : %s" % e)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    if "--sans-navigateur" not in sys.argv and not PUBLIC:
        webbrowser.open(adresse)
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        if comptes.sales:                                 # dernière sauvegarde avant l'arrêt
            comptes.synchroniser()
