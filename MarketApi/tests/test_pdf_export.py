import re
import unittest
from unittest.mock import patch

from reportlab.platypus import Paragraph, Table

from utils.pdf_export import generate_strategy_pdf


class CapturingDoc:
    def __init__(self):
        self.elements = []

    def build(self, elements):
        self.elements = elements


def _story_text(elements):
    text = []
    for element in elements:
        if isinstance(element, Paragraph):
            text.append(element.getPlainText())
        elif isinstance(element, Table):
            for row in element._cellvalues:
                for cell in row:
                    if isinstance(cell, Paragraph):
                        text.append(cell.getPlainText())
    return "\n".join(text)


class StrategyPdfTests(unittest.TestCase):
    def test_business_content_is_dynamic_ordered_and_limited(self):
        capture = CapturingDoc()
        result = {
            "diagnosis": [
                "Diagnosis satu",
                "Diagnosis dua",
                "Diagnosis tiga",
                "Diagnosis empat",
                "Diagnosis lima",
            ],
            "marketing_impacts": [
                "Dampak satu",
                "Dampak dua",
                "Dampak tiga",
                "Dampak empat",
            ],
            "strategies": [
                {
                    "priority": 3,
                    "title": "Strategi ketiga",
                    "impact": "Dampak strategi ketiga",
                    "steps": ["Langkah c satu", "Langkah c dua"],
                    "example": "Contoh strategi ketiga",
                },
                {
                    "priority": 1,
                    "title": "Strategi pertama",
                    "impact": "Dampak strategi pertama",
                    "steps": ["Langkah a satu", "Langkah a dua", "Langkah a tiga"],
                    "example": "Contoh strategi pertama",
                },
                {
                    "priority": 2,
                    "title": "Strategi kedua",
                    "impact": "Dampak strategi kedua",
                    "steps": ["Langkah b satu"],
                    "example": "Contoh strategi kedua",
                },
                {
                    "priority": 4,
                    "title": "Strategi keempat",
                    "impact": "Dampak strategi keempat",
                    "steps": [],
                    "example": "Contoh strategi keempat",
                },
            ],
        }

        with patch("utils.pdf_export.SimpleDocTemplate", return_value=capture):
            generate_strategy_pdf(
                "Makanan & Minuman",
                14.25,
                "kenaikan",
                result,
                report_context={
                    "analysis": {
                        "conclusion": "SHAP dan LIME teknis tidak boleh dicetak."
                    }
                },
            )

        text = _story_text(capture.elements)
        section_positions = [
            text.index("Kondisi Bisnis"),
            text.index("Potensi Dampak Marketing"),
            text.rindex("Rekomendasi Strategi Digital Marketing"),
        ]
        self.assertEqual(section_positions, sorted(section_positions))
        self.assertIn("Makanan & Minuman", text)
        self.assertIn("14.25%", text)
        self.assertIn("Diagnosis empat", text)
        self.assertNotIn("Diagnosis lima", text)
        self.assertIn("Dampak tiga", text)
        self.assertNotIn("Dampak empat", text)
        self.assertLess(
            text.index("Strategi ketiga"),
            text.index("Strategi pertama"),
        )
        self.assertLess(
            text.index("Strategi pertama"),
            text.index("Strategi kedua"),
        )
        self.assertNotIn("Strategi keempat", text)
        self.assertIn("a. Langkah a satu", text)
        self.assertIn("c. Langkah a tiga", text)
        self.assertIn("Contoh strategi ketiga", text)
        self.assertNotIn("SHAP", text)
        self.assertNotIn("LIME", text)

    def test_pdf_builds_with_missing_optional_data_and_invalid_prediction(self):
        pdf = generate_strategy_pdf(
            "Kategori aktual",
            float("nan"),
            None,
            {},
            report_context=None,
        )

        self.assertTrue(pdf.getvalue().startswith(b"%PDF-"))
        self.assertIn(b"%%EOF", pdf.getvalue())

    def test_long_business_copy_flows_onto_multiple_pages(self):
        long_text = "Business recommendation detail " * 1200
        pdf = generate_strategy_pdf(
            "Makanan & Minuman",
            12.5,
            "kenaikan",
            {
                "diagnosis": [long_text],
                "marketing_impacts": [long_text],
                "strategies": [
                    {
                        "priority": 1,
                        "title": "Strategi aktual",
                        "impact": long_text,
                        "steps": [long_text, long_text, long_text],
                        "example": long_text,
                    }
                ],
            },
        )

        page_count = len(re.findall(rb"/Type\s*/Page\b", pdf.getvalue()))
        self.assertGreater(page_count, 1)


if __name__ == "__main__":
    unittest.main()
