#!/usr/bin/env python3
"""Find common model-writing patterns in English or Spanish prose, for revision.

Usage / Uso:
  scan.py FILE... [--lang auto|es|en] [--json] [--fail-above DENSITY]
  cat draft.md | scan.py -

Reads .md/.txt, .docx, .html and .pdf (PDF needs `pdftotext`). Ignores code,
URLs, YAML front matter and quoted text. Density = weighted pattern hits per
1,000 words. This is a revision aid, not an AI detector: it does not estimate
authorship and a low density does not make a text "undetectable".

Encuentra patrones habituales de escritura de modelos para revisarlos. No es un
detector de IA ni estima autoría. Python 3.8+, solo biblioteca estándar.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import statistics
import subprocess
import sys
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

I = re.IGNORECASE | re.MULTILINE
START = r"(?:^|(?<=[.!?]\s)|(?<=[.!?]\s\s)|(?<=^[-*>] ))"
L = r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]"

# (id, categoría, peso, patrón, sugerencia)
RULES_ES = [
    ("es.contraste", "structure", 3,
     r"\bno (?:es|son|era|fue|será|se trata de|consiste en)(?: (?:solo|sólo|solamente|simplemente|únicamente|tan solo|un simple|una simple))? "
     r"[^.;:!?\n]{1,80}?[,;]\s*(?:sino|es|son|se trata)\b",
     "Contraste «no es X, es Y»: di Y directamente."),
    ("es.no_solo", "structure", 3,
     r"\bno (?:se trata |es |son |consiste |busca |pretende )?(?:solo|sólo|solamente|únicamente|simplemente)\b[^.!?\n]{1,120}?\bsino\b",
     "«No solo X, sino Y»: elige la idea que importa."),
    ("es.en_lugar_de", "structure", 2, r"\ben (?:lugar|vez) de\b",
     "«En lugar de»: ¿el lector iba a suponer lo que descartas? Si no, quítalo."),
    ("es.mas_que", "structure", 2, r"\bmás que (?:un|una|unos|unas|simple|simples|mero|mera|meros|meras)\b",
     "«Más que un X»: contraste correctivo."),
    ("es.no_punto_es", "structure", 3,
     r"\bno [^.!?\n]{3,80}\.\s+(?:Es|Son|Fue|Fueron|Era|Eran) (?:el|la|los|las|lo|un|una)\b",
     "Negación seguida de «Es/Son…» en la oración siguiente: contraste correctivo partido en dos."),
    ("es.antes_que", "structure", 1,
     r"\b(?:es|era|fue|son) (?:de|un|una)? ?[a-záéíóúñ]+ (?:de )?[a-záéíóúñ]* ?antes que (?:de )?[a-záéíóúñ]+\b",
     "«X antes que Y»: contraste correctivo suave; ¿hace falta Y?"),
    ("es.lejos_de", "structure", 2, r"\blejos de (?:ser|limitarse|quedarse)\b", "«Lejos de ser»: contraste correctivo."),
    ("es.distinguir", "structure", 2,
     r"\b(?:debe(?:n|ría|rían)? (?:tratarse|entenderse|leerse|interpretarse) como|no debe(?:n)? confundirse con|conviene distinguir|no (?:permite|basta para) (?:afirmar|establecer|concluir))\b",
     "Advertencia correctiva sobre fuentes (patrón de 2026)."),
    ("es.pregunta_retorica", "structure", 2,
     r"¿(?:El|La|Los|Las|Lo|Y|Por qué|Qué|Cómo|Cuál|Resultado|La clave|La respuesta)[^?\n]{0,45}\?\s+[A-ZÁÉÍÓÚÑ]",
     "Pregunta retórica que se responde sola: afirma."),
    ("es.gerundio_final", "significance", 2,
     r",\s+(?:destacando|reflejando|consolidando|subrayando|evidenciando|demostrando|potenciando|fomentando|garantizando|"
     r"contribuyendo|posicionando|resaltando|marcando|impulsando|promoviendo|aportando|reafirmando|simbolizando)\b",
     "Gerundio de remate: añade falsa profundidad; corta o haz otra oración."),
    ("es.importancia", "significance", 2,
     r"\b(?:marca(?:ndo|ría)? un (?:hito|antes y un después|punto de inflexión)|un hito|sienta(?:n|ndo)? las bases|"
     r"pone(?:n)? de (?:manifiesto|relieve)|subraya(?:n)? la importancia|juega(?:n)? un papel|desempeña(?:n)? un papel|"
     r"papel (?:crucial|fundamental|clave|esencial|vital|protagónico|determinante)|en constante evolución|"
     r"panorama (?:actual|cambiante)|(?:un|es) testimonio de|deja(?:ndo)? (?:una )?huella|sin precedentes|"
     r"un paso (?:decisivo|fundamental|clave|importante|significativo)|un referente|hace(?:n)? la diferencia|"
     r"(?:ha sido|fue|resultó) (?:revelador|transformador|fundamental|clave|decisivo))\b",
     "Importancia inflada: sustituye por el hecho concreto."),
    ("es.atribucion_vaga", "significance", 2,
     r"\b(?:los expertos|diversos (?:estudios|expertos|análisis)|numerosos (?:estudios|expertos)|muchos expertos|"
     r"según (?:los )?(?:expertos|especialistas)|los especialistas (?:coinciden|señalan|afirman))\b",
     "Atribución vaga: nombra la fuente o quita la frase."),
    ("es.apertura", "opening/closing", 2,
     START + r"(?:En el mundo (?:actual|de hoy|empresarial actual)|En la era (?:digital|actual|moderna)|Hoy en día|En la actualidad|"
     r"En un mundo (?:cada vez más|donde|en el que)|En el (?:dinámico|cambiante|vertiginoso|competitivo|complejo) "
     r"(?:mundo|entorno|panorama|escenario))\b",
     "Arranque de plantilla: empieza por el dato."),
    ("es.es_importante", "filler", 2,
     r"\b(?:es (?:importante|fundamental|crucial|esencial|clave|vital) (?:destacar|señalar|mencionar|recordar|tener en cuenta|"
     r"subrayar|resaltar|entender|comprender)|cabe (?:destacar|señalar|mencionar|resaltar|recordar)|"
     r"vale la pena (?:destacar|mencionar|señalar|resaltar))\b",
     "Relleno anunciador: di la cosa."),
    ("es.conector_inicio", "filler", 0.5,
     START + r"(?:Además|Asimismo|Por otro lado|En este sentido|Por consiguiente|De igual (?:manera|forma)|Adicionalmente|"
     r"Del mismo modo|Por su parte|No obstante)\b",
     "Conector de arranque: si se repite, empieza por el sujeto."),
    ("es.cierre", "opening/closing", 2,
     START + r"(?:En definitiva|En resumen|En conclusión|En síntesis|En última instancia|Sin duda(?: alguna)?|"
     r"Al final del día|En pocas palabras|Para concluir|En suma)\b",
     "Cierre redondo: termina cuando acaba la información."),
    ("es.residuo", "chat residue", 4,
     r"(?:Espero que [^.!?\n]{0,40}?(?:sea|ayude|sirva|resulte)\b|¡(?:Por supuesto|Claro que sí|Excelente|Gran pregunta|"
     r"Con gusto)|(?:Excelente|Buena|Gran|Muy buena) pregunta|Tienes (?:toda la )?razón|¿(?:Te|Le|Les) gustaría que|"
     r"Si (?:quieres|lo deseas|gustas|prefieres),? (?:puedo|te)|No dudes en|Aquí (?:tienes|te dejo|está tu)|"
     r"[Cc]omo (?:modelo de lenguaje|inteligencia artificial|IA)\b)",
     "Residuo de conversación con un chatbot: elimínalo."),
    ("es.tranquilizador", "filler", 2,
     r"\b(?:y eso está bien|y no pasa nada|es completamente normal|no estás sol[oa]|no hay nada de malo en)\b",
     "Consuelo no pedido: confía en el lector."),
    ("es.cobertura", "filler", 1,
     r"\b(?:podría potencialmente|de alguna manera|en cierta medida|podría decirse que|de algún modo)\b",
     "Cobertura excesiva: afirma o calla."),
    ("es.superlativo", "significance", 1,
     r"\b(?:verdaderamente|realmente (?:importante|único|clave)|increíblemente|absolutamente|sumamente|"
     r"(?:el|la|los|las) (?:más|mayor|mejor) [a-záéíóúñ]+ de (?:todos|todas)|más [a-záéíóúñ]+ de (?:todos|todas|todo el|toda la)|lo que más [a-záéíóúñ]+ de (?:todo|toda)|"
     r"(?:la|el) (?:lección|aprendizaje|secreto|clave) más (?:importante|valios[oa])|cada uno de los)\b",
     "Intensificador o superlativo de modelo."),
    ("es.lexico", "vocabulary", 1,
     r"\b(?:clave|fundamental(?:es)?|crucial(?:es)?|esencial(?:es)?|integral(?:es)?|robust[oa]s?|vibrantes?|"
     r"intrincad[oa]s?|innovador(?:a|es|as)?|transformador(?:a|es|as)?|significativ[oa]s?|desafíos?|matices|"
     r"paisaje|profundiz\w*|sumerg\w*|potenciar|potencia(?:ndo|n)|desbloque\w*|sinergias?|holístic[oa]s?|"
     r"fascinantes?|cautivador(?:a|es|as)?|meticulos[oa]s?|arrojar luz|cada vez más|en el corazón de|"
     r"ecosistema|empoder\w*|aprovech(?:ar|ando)|optimizar|enriquecedor(?:a|es)?|apasionante|"
     r"impulsar|fomentar|garantizar|integral|exhaustiv[oa]s?|perfectamente)\b",
     "Léxico sobrerrepresentado en IA: una sola no importa; varias juntas sí."),
]

RULES_EN = [
    ("en.contrast", "structure", 3,
     r"\b(?:it's|it is|this is|that's|they're|we're|this isn't|it isn't) not (?:just|only|merely|simply|about)\b"
     r"[^.!?\n]{1,80}?[,;:—–-]\s*(?:it's|it is|but|they're|this is)\b",
     "«It's not X, it's Y»: say Y."),
    ("en.not_only", "structure", 3, r"\bnot (?:only|just|merely)\b[^.!?\n]{1,120}?\bbut(?: also)?\b",
     "«Not only X but Y»."),
    ("en.rather_than", "structure", 2, r"\b(?:rather than|instead of)\b", "Corrective framing: keep only if readers assume X."),
    ("en.corrective", "structure", 2,
     r"\b(?:not (?:simply|necessarily)|should (?:be treated|be read|be understood) as|should not be confused with|"
     r"does not establish|need not)\b",
     "Corrective/disclaimer framing (2026 pattern)."),
    ("en.rhetorical", "structure", 2,
     r"\b(?:The result|The answer|The catch|The kicker|The real question|Why|What)\?\s+[A-Z]",
     "Question answered immediately: state it."),
    ("en.ing_tail", "significance", 2,
     r",\s+(?:highlighting|underscoring|emphasizing|ensuring|reflecting|symbolizing|contributing to|cultivating|"
     r"fostering|encompassing|showcasing|solidifying|cementing|paving the way)\b",
     "Participle tail: adds fake depth."),
    ("en.significance", "significance", 2,
     r"\b(?:stands as|serves as (?:a|an|the)|(?:is )?a testament to|a (?:pivotal|crucial|vital|key|significant) (?:role|moment)|"
     r"plays? a (?:crucial|pivotal|vital|key|significant) role|underscor\w+ (?:the|its) (?:importance|significance)|"
     r"reflects? broader|setting the stage|marking a (?:shift|turning point)|evolving landscape|indelible mark|"
     r"deeply rooted|enduring legacy|rich (?:cultural )?heritage|a powerful reminder)\b",
     "Inflated significance."),
    ("en.vague", "significance", 2,
     r"\b(?:experts (?:say|argue|believe|note|agree)|industry reports|observers have|some critics|several sources|"
     r"studies (?:show|suggest)|research shows)\b",
     "Vague attribution: name the source."),
    ("en.opener", "opening/closing", 2,
     START + r"(?:In today's|In a world where|In the ever-evolving|In an era of|When it comes to|In the realm of)\b",
     "Template opener."),
    ("en.filler", "filler", 2,
     r"\b(?:it is (?:important|worth|crucial|essential) to (?:note|mention|remember)|it's worth noting|in order to|"
     r"due to the fact|at this point in time|has the ability to)\b",
     "Filler."),
    ("en.signpost", "filler", 2,
     r"\b(?:let's (?:dive|explore|break|take a (?:closer )?look|unpack)|here's (?:what you need to know|the thing)|"
     r"without further ado|dive into|deep dive)\b",
     "Signposting: do it instead of announcing it."),
    ("en.closing", "opening/closing", 2,
     START + r"(?:In conclusion|In summary|Ultimately|At the end of the day|The future looks bright|Exciting times|"
     r"All in all|In essence)\b",
     "Round closing."),
    ("en.residue", "chat residue", 4,
     r"(?:I hope this helps|Certainly!|Of course!|Great question|You're absolutely right|Would you like me to|"
     r"Let me know if|As an AI|I do not have personal|feel free to|Happy to help)",
     "Chatbot residue."),
    ("en.reassure", "filler", 2, r"\b(?:and that's (?:okay|ok|fine)|nothing wrong with that|you're not alone|no shame in)\b",
     "Reassurance kicker."),
    ("en.authority", "filler", 2,
     r"\b(?:the real question is|at its core|what really matters|the heart of the matter|make no mistake|let me be clear)\b",
     "Authority trope."),
    ("en.superlative", "significance", 1,
     r"\b(?:single most|every single|arguably the most|the most powerful|genuinely|incredibly|absolutely|truly)\b",
     "Model intensifier/superlative."),
    ("en.lexicon", "vocabulary", 1,
     r"\b(?:delv\w*|tapestry|testament|intricat\w*|pivotal|showcas\w*|underscor\w*|boasts?|vibrant|garner\w*|"
     r"interplay|meticulous\w*|bolster\w*|enduring|foster\w*|realm|landscape|crucial|robust|seamless\w*|"
     r"leverag\w*|navigat\w*|embark\w*|elevat\w*|unlock\w*|empower\w*|game-changer|nestled|groundbreaking|"
     r"transformative|additionally|furthermore|moreover|comprehensive|align(?:s|ed)? with|enhanc\w*)\b",
     "AI-overrepresented vocabulary: one is fine, clusters are the tell."),
]

STOP_ES = {"de", "la", "que", "el", "en", "y", "los", "se", "del", "las", "por", "un", "para", "con", "una", "es", "su", "al", "lo", "como"}
STOP_EN = {"the", "and", "of", "to", "is", "in", "that", "it", "for", "with", "as", "on", "are", "this", "be", "by", "an", "was", "or", "you"}
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2705]")
WORD = re.compile(rf"{L}+(?:[-'’]{L}+)*")

# Mensajes de las comprobaciones estructurales y de la salida, por idioma del texto.
MSG = {
    "fmt.bold_list": {"es": "Lista con encabezado en negrita y dos puntos: conviértela en prosa o en tabla.",
                      "en": "Bold-label bullet list: turn it into prose or a table."},
    "fmt.emoji": {"es": "Emoji decorativo en título o viñeta.", "en": "Decorative emoji in a heading or bullet."},
    "fmt.title_case": {"es": "Mayúscula en cada palabra del título: calco del inglés; usa tipo oración.",
                       "en": "Title Case heading: use sentence case."},
    "fmt.bold": {"es": "Negritas mecánicas: deja solo las imprescindibles.", "en": "Mechanical bold: keep only what must stand out."},
    "punct.dashes": {"es": "Demasiadas rayas para el género.", "en": "Too many em dashes for the genre."},
    "punct.flat": {"es": "Puntuación plana (patrón de modelos recientes): un paréntesis o dos puntos donde toque.",
                   "en": "Flat punctuation (a pattern of recent models): use a parenthesis or colon where it fits."},
    "struct.triads": {"es": "Regla de tres: rompe los tríos que no sean listas reales.",
                      "en": "Rule of three: break up triads that are not real lists."},
    "struct.fragments": {"es": "Racha de frases de 1-4 palabras: dramatismo de anuncio.",
                         "en": "Run of 1-4 word sentences: ad-copy drama."},
    "struct.uniform": {"es": "Frases de longitud casi igual: mezcla cortas y largas.",
                       "en": "Sentences of near-identical length: mix short and long."},
    "struct.kickers": {"es": "Párrafos que terminan con frase corta de efecto: intégrala o córtala.",
                       "en": "Paragraphs ending on a short punchline: fold it in or cut it."},
    "and": {"es": "y", "en": "and"},
    "verdict.low": {"es": "pocos patrones", "en": "few patterns"},
    "verdict.review": {"es": "revisar", "en": "review"},
    "verdict.high": {"es": "muchos patrones", "en": "many patterns"},
    "header": {"es": "idioma={lang}  palabras={words}  densidad={score}  resultado={verdict}",
               "en": "lang={lang}  words={words}  density={score}  result={verdict}"},
    "metrics": {"es": "métricas", "en": "metrics"},
    "none": {"es": "sin patrones", "en": "no patterns"},
    "doc": {"es": "doc", "en": "doc"},
    "chat residue": {"es": "residuo de chat", "en": "chat residue"},
    "structure": {"es": "estructura", "en": "structure"},
    "significance": {"es": "importancia inflada", "en": "inflated significance"},
    "opening/closing": {"es": "apertura/cierre", "en": "opening/closing"},
    "filler": {"es": "relleno", "en": "filler"},
    "format": {"es": "formato", "en": "format"},
    "punctuation": {"es": "puntuación", "en": "punctuation"},
    "vocabulary": {"es": "léxico", "en": "vocabulary"},
}


def T(key: str, lang: str) -> str:
    return MSG[key]["es" if lang == "es" else "en"]


@dataclass
class Hit:
    rule: str
    category: str
    weight: float
    line: int
    text: str
    hint: str


@dataclass
class Report:
    source: str
    lang: str
    words: int
    hits: list = field(default_factory=list)
    metrics: dict = field(default_factory=dict)

    @property
    def score(self) -> float:
        if not self.words:
            return 0.0
        return round(sum(h.weight for h in self.hits) * 1000 / max(self.words, 150), 1)

    @property
    def verdict(self) -> str:
        s = self.score
        return "low" if s < 10 else "review" if s < 25 else "high"


# ---------- lectura ----------

def read_source(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    p = Path(path)
    suf = p.suffix.lower()
    if suf == ".docx":
        with zipfile.ZipFile(p) as z:
            xml = z.read("word/document.xml").decode("utf-8", "ignore")
        xml = re.sub(r"</w:p>", "\n\n", xml)
        xml = re.sub(r"<w:tab/>", "\t", xml)
        return html.unescape(re.sub(r"<[^>]+>", "", xml))
    if suf in {".html", ".htm"}:
        t = p.read_text(errors="ignore")
        t = re.sub(r"(?is)<(script|style)\b.*?</\1>", "", t)
        t = re.sub(r"(?i)</(p|div|h[1-6]|li|br|tr)>|<br\s*/?>", "\n\n", t)
        return html.unescape(re.sub(r"<[^>]+>", "", t))
    if suf == ".pdf":
        exe = shutil.which("pdftotext")
        if not exe:
            raise SystemExit("pdftotext not found: extract the PDF text first / extrae primero el texto del PDF.")
        return subprocess.run([exe, "-layout", str(p), "-"], capture_output=True, text=True, check=True).stdout
    return p.read_text(errors="ignore")


def clean(text: str) -> str:
    """Neutraliza lo que no es prosa sin cambiar el número de líneas."""
    def blank(m):
        return "\n" * m.group(0).count("\n")
    text = re.sub(r"\A---\n.*?\n---\n", blank, text, flags=re.S)
    text = re.sub(r"```.*?```|~~~.*?~~~", blank, text, flags=re.S)
    text = re.sub(r"`[^`\n]+`", "X", text)
    text = re.sub(r"https?://\S+", "URL", text)
    text = re.sub(r"(?m)^\s*>\s?", "", text)
    # Lo citado no es voz del autor: «...», “...” y "..." cortos se neutralizan.
    text = re.sub(r"«[^»\n]{1,200}»|“[^”\n]{1,200}”|\"[^\"\n]{1,200}\"", "«cita»", text)
    return text


def detect_lang(text: str) -> str:
    words = [w.lower() for w in WORD.findall(text)]
    es = sum(w in STOP_ES for w in words)
    en = sum(w in STOP_EN for w in words)
    return "es" if es >= en else "en"


# ---------- métricas estructurales ----------

def prose_lines(text: str):
    for n, line in enumerate(text.split("\n"), 1):
        s = line.strip()
        if not s or s.startswith(("#", "|")) or re.fullmatch(r"[-*_=]{3,}", s):
            continue
        yield n, s


def sentences(par: str):
    par = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", par)
    parts = re.split(r"(?<=[.!?…])\s+(?=[¿¡\"«(A-ZÁÉÍÓÚÑ])", par)
    return [p for p in parts if WORD.search(p)]


def paragraphs(text: str):
    """Párrafos de prosa con su línea inicial; listas y títulos quedan fuera."""
    buf, start = [], 0
    for n, line in enumerate(text.split("\n") + [""], 1):
        s = line.strip()
        is_prose = bool(s) and not s.startswith(("#", "|", "-", "*", "+")) and not re.match(r"\d+[.)]\s", s)
        if is_prose:
            if not buf:
                start = n
            buf.append(s)
        elif buf:
            yield start, " ".join(buf)
            buf = []


def structural(text: str, lang: str, words: int):
    hits, metrics = [], {}
    lines = text.split("\n")

    for n, line in enumerate(lines, 1):
        if re.match(r"^\s*(?:[-*+]|\d+\.)\s+\*\*[^*\n]{1,60}?(?::\*\*|\*\*\s*:)", line):
            hits.append(Hit("fmt.bold_list", "format", 1.5, n, line.strip()[:90],
                            T("fmt.bold_list", lang)))
        if EMOJI.search(line) and (line.lstrip().startswith(("#", "-", "*", "+")) or EMOJI.match(line.strip())):
            hits.append(Hit("fmt.emoji", "format", 2, n, line.strip()[:90], T("fmt.emoji", lang)))
        m = re.match(r"^\s*#{1,6}\s+(.+)$", line)
        if m and lang == "en":
            ws = [w for w in WORD.findall(m.group(1)) if len(w) > 3]
            if len(ws) >= 3 and all(w[0].isupper() for w in ws):
                hits.append(Hit("fmt.title_case", "format", 1, n, line.strip()[:90], T("fmt.title_case", lang)))
        if m and lang == "es":
            ws = [w for w in WORD.findall(m.group(1)) if len(w) > 3]
            if len(ws) >= 3 and sum(w[0].isupper() for w in ws[1:]) >= 2:
                hits.append(Hit("fmt.title_case", "format", 1, n, line.strip()[:90],
                                T("fmt.title_case", lang)))

    prose = "\n".join(s for _, s in prose_lines(text))
    bold = len(re.findall(r"\*\*[^*\n]+\*\*", text))
    metrics["bold_per_1000"] = round(bold * 1000 / max(words, 1), 1)
    if words >= 150 and metrics["bold_per_1000"] > 12:
        hits.append(Hit("fmt.bold", "format", 3, 0, f"{bold} **bold**", T("fmt.bold", lang)))

    dashes = prose.count("—")
    metrics["em_dashes_per_1000"] = round(dashes * 1000 / max(words, 1), 1)
    if lang == "en" and words >= 150 and metrics["em_dashes_per_1000"] > 6:
        hits.append(Hit("punct.dashes", "punctuation", 2, 0, f"{dashes} —", T("punct.dashes", lang)))
    varied = len(re.findall(r"[;:()—–…]", prose))
    metrics["varied_punct_per_1000"] = round(varied * 1000 / max(words, 1), 1)
    if words >= 600 and metrics["varied_punct_per_1000"] < 1.5:
        hits.append(Hit("punct.flat", "punctuation", 1, 0, ", .",
                        T("punct.flat", lang)))

    triad = re.compile(rf"\b{L}+(?: {L}+){{0,2}}, {L}+(?: {L}+){{0,2}},? (?:y|e|and) {L}+")
    tri = len(triad.findall(prose))
    metrics["triads_per_1000"] = round(tri * 1000 / max(words, 1), 1)
    if words >= 150 and metrics["triads_per_1000"] > 7:
        hits.append(Hit("struct.triads", "structure", 3, 0, f"{tri} × (A, B {T('and', lang)} C)",
                        T("struct.triads", lang)))

    lens, kickers, eligible, runs = [], 0, 0, 0
    for start, par in paragraphs(text):
        sents = sentences(par)
        sl = [len(WORD.findall(s)) for s in sents]
        lens.extend(sl)
        if len(sl) >= 3:
            eligible += 1
            if sl[-1] <= 5:
                kickers += 1
        streak = 0
        for k in sl:
            streak = streak + 1 if k <= 4 else 0
            if streak == 3:
                runs += 1
                hits.append(Hit("struct.fragments", "structure", 2, start, par[:90],
                                T("struct.fragments", lang)))
    if len(lens) >= 15:
        mean = statistics.mean(lens)
        cv = statistics.pstdev(lens) / mean if mean else 0
        metrics["sentences"] = len(lens)
        metrics["mean_sentence_len"] = round(mean, 1)
        metrics["sentence_len_cv"] = round(cv, 2)
        if cv < 0.38:
            hits.append(Hit("struct.uniform", "structure", 4, 0, f"CV={cv:.2f}",
                            T("struct.uniform", lang)))
    metrics["paragraphs_with_kicker"] = f"{kickers}/{eligible}"
    if eligible >= 4 and kickers / eligible > 0.3:
        hits.append(Hit("struct.kickers", "structure", 3, 0, f"{kickers}/{eligible}",
                        T("struct.kickers", lang)))
    return hits, metrics


# ---------- escaneo ----------

def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def scan_text(raw: str, source: str = "-", lang: str = "auto") -> Report:
    text = clean(raw)
    lang = detect_lang(text) if lang == "auto" else lang
    words = len(WORD.findall("\n".join(s for _, s in prose_lines(text))))
    rep = Report(source, lang, words)
    rules = RULES_ES if lang == "es" else RULES_EN
    heading_lines = {n for n, l in enumerate(text.split("\n"), 1) if l.lstrip().startswith("#")}
    for rid, cat, w, pat, hint in rules:
        for m in re.finditer(pat, text, I):
            n = line_of(text, m.start())
            if n in heading_lines and cat != "vocabulary":
                continue
            rep.hits.append(Hit(rid, cat, w, n, m.group(0).strip()[:90], hint))
    s_hits, rep.metrics = structural(text, lang, words)
    rep.hits.extend(s_hits)
    lex = [h for h in rep.hits if h.category == "vocabulary"]
    rep.metrics["vocabulary_per_1000"] = round(len(lex) * 1000 / max(words, 1), 1)
    # El léxico pesa solo cuando se acumula: menos de 3 apariciones o de 6/1000 no suma.
    if len(lex) < 3 or rep.metrics["vocabulary_per_1000"] < 6:
        for h in lex:
            h.weight = 0
    rep.hits.sort(key=lambda h: (h.line, h.rule))
    return rep


ORDER = ["chat residue", "structure", "significance", "opening/closing", "filler", "format", "punctuation", "vocabulary"]


def render(rep: Report) -> str:
    lang = rep.lang
    head = T("header", lang).format(lang=rep.lang, words=rep.words, score=rep.score,
                                    verdict=T("verdict." + rep.verdict, lang))
    out = [f"== {rep.source}  {head}"]
    out.append(f"   {T('metrics', lang)}: " + ", ".join(f"{k}={v}" for k, v in rep.metrics.items()))
    for cat in ORDER:
        hs = [h for h in rep.hits if h.category == cat]
        if not hs:
            continue
        out.append(f"-- {T(cat, lang)} ({len(hs)})")
        seen = set()
        for h in hs:
            loc = f"L{h.line}" if h.line else T("doc", lang)
            out.append(f"   {loc}: «{h.text}»")
            if h.rule not in seen:
                out.append(f"      → {h.hint}")
                seen.add(h.rule)
    if not rep.hits:
        out.append("   " + T("none", lang))
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--lang", default="auto", choices=["auto", "es", "en"])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail-above", type=float, default=None, help="exit 1 if any density is above this value")
    a = ap.parse_args(argv)
    reports = [scan_text(read_source(p), p, a.lang) for p in a.paths]
    if a.json:
        print(json.dumps([{"source": r.source, "lang": r.lang, "words": r.words, "score": r.score, "verdict": r.verdict,
                           "metrics": r.metrics, "hits": [h.__dict__ for h in r.hits]} for r in reports],
                         ensure_ascii=False, indent=2))
    else:
        print("\n\n".join(render(r) for r in reports))
    if a.fail_above is not None and any(r.score > a.fail_above for r in reports):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
