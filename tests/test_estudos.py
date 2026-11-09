"""Os materiais ficam no aplicativo de estudos e podem ser abertos separadamente."""

import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


class TestEstudos(unittest.TestCase):
    def test_todos_os_materiais_abrem(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "estudar.py"),
                                default_timeout=30).run()
        self.assertEqual(len(app.exception), 0)
        self.assertIn("Defesa oral", app.markdown[0].value)
        for material in app.selectbox[0].options:
            app.selectbox[0].set_value(material).run()
            self.assertEqual(len(app.exception), 0, material)
            self.assertTrue(app.markdown[0].value.strip(), material)
