from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

from PIL import Image


@dataclass(frozen=True)
class PDFPageResult:
    page_number: int
    image: Image.Image | None = None
    error: str | None = None


@dataclass(frozen=True)
class PDFDocumentResult:
    pages: tuple[PDFPageResult, ...]
    error: str | None = None


def render_pdf_pages(
    pdf_source: bytes | str | Path | BinaryIO,
    dpi: int = 150,
) -> PDFDocumentResult:
    try:
        import pymupdf
    except ImportError as exc:
        return PDFDocumentResult(
            pages=(),
            error="PDF support is unavailable: PyMuPDF is not installed.",
        )

    try:
        if hasattr(pdf_source, "read"):
            pdf_bytes = pdf_source.read()
            document = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        elif isinstance(pdf_source, (bytes, bytearray)):
            document = pymupdf.open(stream=bytes(pdf_source), filetype="pdf")
        else:
            document = pymupdf.open(str(Path(pdf_source)))
    except Exception as exc:
        return PDFDocumentResult(
            pages=(),
            error=f"Could not open PDF: {exc}",
        )

    scale = dpi / 72.0
    matrix = pymupdf.Matrix(scale, scale)
    pages: list[PDFPageResult] = []
    try:
        for page_index in range(document.page_count):
            page_number = page_index + 1
            try:
                page = document.load_page(page_index)
                pixmap = page.get_pixmap(matrix=matrix, alpha=False)
                image = Image.frombytes(
                    "RGB",
                    (pixmap.width, pixmap.height),
                    pixmap.samples,
                )
                pages.append(PDFPageResult(page_number=page_number, image=image))
            except Exception as exc:
                pages.append(
                    PDFPageResult(
                        page_number=page_number,
                        error=f"Could not render page {page_number}: {exc}",
                    )
                )
    finally:
        document.close()

    return PDFDocumentResult(pages=tuple(pages))
