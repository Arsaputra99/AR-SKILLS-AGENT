import copy
import json
import tempfile
import unittest
from pathlib import Path

from ar_data_contract import (SKILLS, DEPENDS_ON, ContractError, Registry, build_input, load_json,
                              make_error, validate, validate_input, validate_message, validate_output)
from tests.cases import ROOT, mutations, positives

REG = Registry()


def ex(skill, kind, fmt="long"):
    return load_json(ROOT / "examples" / fmt / f"{SKILLS.index(skill) + 1:02d}_{skill}.{kind}.json")


class SyntaxAndSchema(unittest.TestCase):
    def test_all_json_parses(self):
        for path in ROOT.rglob("*.json"):
            with self.subTest(path=path.name):
                load_json(path)

    def test_schema_declarations_and_refs(self):
        def refs(node):
            if isinstance(node, dict):
                if "$ref" in node:
                    yield node["$ref"]
                for v in node.values():
                    yield from refs(v)
            elif isinstance(node, list):
                for v in node:
                    yield from refs(v)
        for schema in REG.schemas.values():
            self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
            for ref in refs(schema):
                REG.resolve(ref)

    def test_thirteen_skills_have_contracts(self):
        self.assertEqual(len(SKILLS), 13)
        for i, skill in enumerate(SKILLS):
            self.assertTrue(set(DEPENDS_ON[skill]) <= set(SKILLS[:i]))
            for kind in ("input", "output"):
                self.assertIn(f"urn:arsk:schema:1:{skill}.{kind}", REG.schemas)

    def test_bad_syntax_rejected(self):
        for text in ('{"a":1,}', '{"a":1,"a":2}', '{"a":NaN}'):
            with tempfile.TemporaryDirectory() as d:
                path = Path(d, "x.json")
                path.write_text(text)
                with self.assertRaises(ContractError):
                    load_json(path)


class Examples(unittest.TestCase):
    def test_positive_schema(self):
        for name, instance in positives():
            with self.subTest(name=name):
                validate(name, instance)

    def test_production_data_and_compatibility(self):
        for fmt in ("long", "short"):
            done = {}
            config = load_json(ROOT / "examples" / fmt / "project_config.json")
            for skill in SKILLS:
                with self.subTest(fmt=fmt, skill=skill):
                    given, out = ex(skill, "input", fmt), ex(skill, "output", fmt)
                    validate_output(out, given)
                    built = build_input(skill, config, done, out["content_id"], fmt)
                    self.assertEqual(built["payload"], given["payload"])
                    done[skill] = (out, given)

    def test_message_and_failed_output(self):
        validate_message(load_json(ROOT / "examples/message.json"), ex("script_writing", "input"))
        validate_output(load_json(ROOT / "examples/failed_output.json"), ex("voice_over", "input"))


class Rejection(unittest.TestCase):
    def test_mutations_rejected(self):
        for label, name, bad in mutations():
            with self.subTest(label=label):
                self.assertTrue(REG.errors(name, bad), label)

    def reject(self, skill, change):
        given, out = ex(skill, "input"), ex(skill, "output")
        change(out, given)
        with self.assertRaises(ContractError):
            validate_output(out, given)

    def test_cross_reference_rules(self):
        cases = {
            "unknown idea": ("content_strategy", lambda o, i: o["data"].update(selected_idea_id="idea_999")),
            "wrong long target": ("content_strategy", lambda o, i: o["data"].update(target_duration_seconds=300)),
            "unknown source": ("research", lambda o, i: o["data"]["facts"][0].update(source_ids=["src_999"])),
            "unknown fact": ("script_writing", lambda o, i: o["data"]["segments"][0].update(fact_ids=["fact_999"])),
            "short script": ("script_writing", lambda o, i: o["data"].update(segments=o["data"]["segments"][:2])),
            "duplicate id": ("script_writing", lambda o, i: o["data"]["segments"][1].update(segment_id="seg_001")),
            "missing hook": ("voice_over", lambda o, i: o["data"]["tracks"][0].update(text="Halo")),
            "timeline gap": ("storyboard", lambda o, i: o["data"]["scenes"][1].update(start_seconds=150)),
            "wrong ratio": ("visual_prompt", lambda o, i: o["data"].update(aspect_ratio="9:16")),
            "wrong size": ("video_editing", lambda o, i: o["data"].update(width=1080)),
            "repeated qc check": ("quality_control", lambda o, i: o["data"]["checks"][1].update(check_id="audio")),
            "no approval": ("publishing", lambda o, i: o["data"].update(human_approved=False)),
            "not rendered": ("publishing", lambda o, i: i["payload"]["video_editing"].update(render_status="planned")),
            "other project": ("research", lambda o, i: o.update(project_id="prj_other")),
        }
        for label, (skill, change) in cases.items():
            with self.subTest(label=label):
                self.reject(skill, change)

    def test_short_over_limit_rejected(self):
        given, out = ex("story_architecture", "input", "short"), ex("story_architecture", "output", "short")
        for section in out["data"]["sections"]:
            section["duration_seconds"] = 100
        with self.assertRaises(ContractError):
            validate_output(out, given)

    def test_failed_dependency_blocks_next_skill(self):
        given, out = ex("trend_research", "input"), ex("trend_research", "output")
        out.update(status="failed", data=None,
                   errors=[make_error("timeout", "habis waktu", "trend_research", retryable=True)])
        with self.assertRaises(ContractError) as ctx:
            build_input("content_strategy", given["config"], {"trend_research": (out, given)},
                        out["content_id"], "long")
        self.assertEqual(ctx.exception.code, "missing_dependency")

    def test_message_to_wrong_skill(self):
        message = load_json(ROOT / "examples/message.json")
        message["to_skill"] = "publishing"
        with self.assertRaises(ContractError):
            validate_message(message, ex("script_writing", "input"))


if __name__ == "__main__":
    unittest.main()
