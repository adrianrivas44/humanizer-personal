"""Behaviour contracts for scan.py. Run: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import io
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import scan  # noqa: E402

AI_ES = """# La Importancia De La Logística En El Mundo Actual

En el mundo actual, la logística juega un papel fundamental. No se trata solo de mover mercancía, sino de crear valor, optimizando procesos y potenciando la experiencia del cliente.

Es importante destacar que los expertos coinciden en que la innovación, la eficiencia y la sostenibilidad son clave.

- **Eficiencia:** Las rutas optimizadas reducen costos de manera significativa.
- **Sostenibilidad:** Las flotas eléctricas contribuyen a un futuro más verde.

¿El resultado? Clientes felices. Más lealtad. Más crecimiento.

En definitiva, invertir en logística es invertir en el futuro. ¡Espero que esta información te sea de utilidad!
"""

HUMAN_ES = """La empresa entrega en 48 horas en Monterrey y en cinco días en el resto del país. El año pasado perdió dos clientes por retrasos en diciembre, cuando la paquetería subcontratada no tuvo choferes suficientes.

Para enero, el director de operaciones propuso contratar una segunda paquetería (más cara, pero con cobertura en el norte) y dejar la primera solo para el centro. Lo aprobaron en marzo. Desde entonces no ha habido otro retraso de más de un día, aunque el costo por envío subió once por ciento.

Nadie sabe todavía si los clientes perdidos van a volver. Uno ya pidió cotización.
"""


class ScanContracts(unittest.TestCase):
    def test_ai_spanish_is_flagged_and_human_is_clean(self):
        ai = scan.scan_text(AI_ES)
        human = scan.scan_text(HUMAN_ES)
        self.assertEqual(ai.lang, "es")
        self.assertEqual(ai.verdict, "high")
        self.assertEqual(human.verdict, "low")
        rules = {h.rule for h in ai.hits}
        for expected in ("es.no_solo", "es.residuo", "es.cierre", "es.apertura", "es.atribucion_vaga",
                         "es.pregunta_retorica", "fmt.bold_list", "fmt.title_case", "struct.fragments"):
            self.assertIn(expected, rules)

    def test_spanish_dialogue_dash_is_not_penalised(self):
        text = "—¿Vienes mañana? —preguntó Ana.\n\n—No lo sé —dijo él, y se fue sin cerrar la puerta. " * 20
        rep = scan.scan_text(text, lang="es")
        self.assertNotIn("punct.dashes", {h.rule for h in rep.hits})

    def test_quoted_and_code_text_is_ignored(self):
        text = "El informe cita la frase «En el mundo actual, juega un papel fundamental» como ejemplo.\n\n" \
               "```\nEspero que esto te sea útil\n```\n"
        rules = {h.rule for h in scan.scan_text(text, lang="es").hits}
        self.assertNotIn("es.apertura", rules)
        self.assertNotIn("es.residuo", rules)

    def test_line_numbers_survive_code_blocks(self):
        text = "Texto normal.\n```\nuno\ndos\n```\nEn definitiva, terminamos."
        hit = next(h for h in scan.scan_text(text, lang="es").hits if h.rule == "es.cierre")
        self.assertEqual(hit.line, 6)

    def test_isolated_lexicon_does_not_score(self):
        rep = scan.scan_text(HUMAN_ES + "\nEl dato clave es el costo.", lang="es")
        self.assertEqual(sum(h.weight for h in rep.hits if h.category == "vocabulary"), 0)

    def test_english_corrective_framing(self):
        rep = scan.scan_text("It's not just a tool, it's a mindset. Treat it as a draft rather than a final answer.", lang="en")
        rules = {h.rule for h in rep.hits}
        self.assertIn("en.contrast", rules)
        self.assertIn("en.rather_than", rules)

    def test_docx_is_read(self):
        xml = ('<w:document xmlns:w="w"><w:body><w:p><w:r><w:t>En definitiva, cerramos.</w:t></w:r></w:p>'
               '</w:body></w:document>')
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "t.docx"
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("word/document.xml", xml)
            self.assertIn("En definitiva", scan.read_source(str(p)))

    def test_fail_above_sets_exit_code(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "ai.md"
            p.write_text(AI_ES)
            out = io.StringIO()
            old, sys.stdout = sys.stdout, out
            try:
                self.assertEqual(scan.main([str(p), "--fail-above", "25"]), 1)
                self.assertEqual(scan.main([str(p), "--fail-above", "100000"]), 0)
            finally:
                sys.stdout = old


if __name__ == "__main__":
    unittest.main()
