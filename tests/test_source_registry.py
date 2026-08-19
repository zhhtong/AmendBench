import unittest

from app.source_registry import SourceRegistry


class SourceRegistryTests(unittest.TestCase):
    def test_literature_can_support_context_but_not_compliance_determination(self) -> None:
        registry = SourceRegistry.load_default()

        self.assertTrue(registry.allows("pubmed_pmc", "scientific_context"))
        self.assertFalse(registry.allows("pubmed_pmc", "compliance_determination"))
