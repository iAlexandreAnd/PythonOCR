import unittest

import pymupdf

from pdf_processing import render_pdf_pages


class PDFProcessingTest(unittest.TestCase):
    def test_renders_pages_in_document_order(self):
        document = pymupdf.open()
        document.new_page(width=200, height=200)
        document.new_page(width=200, height=200)
        pdf_bytes = document.tobytes()
        document.close()

        result = render_pdf_pages(pdf_bytes, dpi=72)

        self.assertIsNone(result.error)
        self.assertEqual([page.page_number for page in result.pages], [1, 2])
        self.assertTrue(all(page.image is not None for page in result.pages))
        self.assertTrue(all(page.error is None for page in result.pages))

    def test_invalid_pdf_reports_a_document_error(self):
        result = render_pdf_pages(b"not a pdf")

        self.assertEqual(result.pages, ())
        self.assertIsNotNone(result.error)
        self.assertIn("Could not open PDF", result.error)


if __name__ == "__main__":
    unittest.main()