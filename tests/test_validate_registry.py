import unittest

from tools.validate_registry import validate_data


class RegistryValidatorTests(unittest.TestCase):
    def setUp(self):
        self.vocab = {
            "entries": [{
                "id": "emoji.clean",
                "symbol": "🧹",
                "category": "workflow",
                "meaning": "normalize text",
                "platform": "portable",
            }]
        }
        self.caps = {
            "status_values": ["planned", "implemented", "tested"],
            "capabilities": [{
                "id": "text.normalize",
                "version": "1.0.0",
                "inputs": {"text": "STR"},
                "outputs": {"text": "STR"},
                "implementation": "text.normalize",
                "permissions": ["capability.execute"],
                "platforms": ["portable"],
                "status": "tested",
                "tests": {"status": "passed", "cases": []},
            }]
        }

    def test_valid_registry_has_no_errors(self):
        self.assertEqual(validate_data(self.vocab, self.caps), [])

    def test_non_object_top_level_is_reported_not_raised(self):
        errors = validate_data([], None)
        self.assertIn("vocabulary: top-level value must be an object", errors)
        self.assertIn("capabilities: top-level value must be an object", errors)

    def test_non_list_entries_and_capabilities_are_reported(self):
        vocab = {"entries": {}}
        caps = {"status_values": [], "capabilities": {}}
        errors = validate_data(vocab, caps)
        self.assertIn("vocabulary: entries must be a list", errors)
        self.assertIn("capabilities: capabilities must be a list", errors)

    def test_non_object_items_are_reported_not_raised(self):
        errors = validate_data({"entries": [None]}, {
            "status_values": [], "capabilities": [None]
        })
        self.assertTrue(any("vocabulary entry 0: must be an object" in e for e in errors))
        self.assertTrue(any("capability 0: must be an object" in e for e in errors))

    def test_tested_capability_requires_passed_test_record(self):
        caps = dict(self.caps)
        caps["capabilities"] = [dict(self.caps["capabilities"][0], tests=[])]
        self.assertTrue(any("tested status requires passing tests" in e
                            for e in validate_data(self.vocab, caps)))

    def test_required_fields_have_strict_types(self):
        caps = dict(self.caps)
        caps["capabilities"] = [dict(self.caps["capabilities"][0],
                                     inputs=[], permissions="all", platforms=[])]
        errors = validate_data(self.vocab, caps)
        self.assertTrue(any("inputs must be an object" in e for e in errors))
        self.assertTrue(any("permissions must be a non-empty list of strings" in e for e in errors))
        self.assertTrue(any("platforms must be a non-empty list of strings" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
