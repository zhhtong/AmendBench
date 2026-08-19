import unittest

from app.assessment import assess_documents
from app.context import StudyContext
from app.documents import DocumentIngestionError, extract_document


class DocumentExtractionTests(unittest.TestCase):
    def test_plain_text_is_split_into_traceable_line_fragments(self) -> None:
        document = extract_document("protocol.txt", b"Inclusion: ECOG 0-1.\nDose: 100 mg once daily.")

        self.assertEqual(document.text, "Inclusion: ECOG 0-1.\nDose: 100 mg once daily.")
        self.assertEqual(document.fragments[1].location, "line:2")

    def test_unsupported_document_type_is_rejected(self) -> None:
        with self.assertRaises(DocumentIngestionError):
            extract_document("protocol.exe", b"not a protocol")

    def test_assessment_carries_document_locations_into_change_object(self) -> None:
        v1 = extract_document("v1.txt", b"Dose: 100 mg once daily.")
        v2 = extract_document("v2.txt", b"Dose: 150 mg once daily.")

        result = assess_documents(v1, v2, StudyContext("global_demo", "phase_2"))

        self.assertEqual(result.changes[0].prior_location, "line:1")
        self.assertEqual(result.changes[0].current_location, "line:1")
