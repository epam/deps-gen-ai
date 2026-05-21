import io

import pypdfium2

from deps_gen_ai.common import PageSpan

from ..abstract import AbstractPageExtractor

__all__ = ["PDFPageExtractor"]


class PDFPageExtractor(AbstractPageExtractor):
    pdf_file_type = "application/pdf"

    def extract(self, span: PageSpan) -> bytes:
        initial_file = pypdfium2.PdfDocument(self._bytes_stream)
        extracted_pages_file = pypdfium2.PdfDocument.new()

        span = span.bounded_to(len(initial_file))

        extracted_pages_file.import_pages(initial_file, span.indexes())

        with io.BytesIO() as extracted_pages_stream:
            extracted_pages_file.save(extracted_pages_stream)

            initial_file.close()
            extracted_pages_file.close()

            return extracted_pages_stream.getvalue()

    @classmethod
    def supports(cls, file_type: str) -> bool:
        return file_type.lower() == cls.pdf_file_type
