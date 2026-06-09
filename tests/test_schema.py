import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from schema_check import validate  # noqa: E402


class MiniValidator(unittest.TestCase):
    def test_type_ok_and_fail(self):
        self.assertEqual(validate(3, {"type": "integer"}), [])
        self.assertTrue(validate("x", {"type": "integer"}))
        self.assertTrue(validate(True, {"type": "integer"}))  # bool is not int here

    def test_type_union_with_null(self):
        self.assertEqual(validate(None, {"type": ["integer", "null"]}), [])
        self.assertEqual(validate(5, {"type": ["integer", "null"]}), [])

    def test_const_and_enum(self):
        self.assertEqual(validate(2, {"const": 2}), [])
        self.assertTrue(validate(1, {"const": 2}))
        self.assertEqual(validate("DOU", {"enum": ["DOU", "Other"]}), [])
        self.assertTrue(validate("X", {"enum": ["DOU", "Other"]}))

    def test_required_and_additional(self):
        schema = {"type": "object", "required": ["a"], "additionalProperties": False,
                  "properties": {"a": {"type": "string"}}}
        self.assertEqual(validate({"a": "hi"}, schema), [])
        self.assertTrue(validate({}, schema))           # missing required
        self.assertTrue(validate({"a": "hi", "b": 1}, schema))  # extra prop

    def test_items_and_minimum(self):
        schema = {"type": "array", "items": {"type": "integer", "minimum": 0}}
        self.assertEqual(validate([0, 1, 2], schema), [])
        self.assertTrue(validate([0, -1], schema))

    def test_ref(self):
        root = {"$defs": {"x": {"type": "string"}}, "type": "object",
                "properties": {"a": {"$ref": "#/$defs/x"}}}
        self.assertEqual(validate({"a": "ok"}, root), [])
        self.assertTrue(validate({"a": 1}, root))


class RealSchema(unittest.TestCase):
    def test_schema_parses_and_sample_conforms(self):
        schema = json.loads((ROOT / "schema" / "vacancy.schema.json").read_text())
        sample = json.loads((ROOT / "data" / "vacancies.sample.json").read_text())
        self.assertEqual(validate(sample, schema), [])


if __name__ == "__main__":
    unittest.main()
