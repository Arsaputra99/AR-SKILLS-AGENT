"""Stdlib validator for the JSON Schema 2020-12 keywords used by these contracts.
Not a general validator: an unknown keyword raises, so nothing is silently skipped."""
import json
import math
import re
from pathlib import Path

SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schemas"
ANNOTATIONS = {"$schema", "$id", "$defs", "title", "description"}
KEYWORDS = {"$ref", "type", "const", "enum", "properties", "required", "additionalProperties",
            "items", "minItems", "maxItems", "uniqueItems", "minLength", "maxLength", "pattern",
            "minimum", "maximum", "exclusiveMinimum", "allOf", "if", "then"}


class ContractError(ValueError):
    def __init__(self, errors, code="schema_validation_failed"):
        self.errors, self.code = list(errors), code
        super().__init__(f"{code}: " + "; ".join(self.errors[:10]))


def _no_duplicates(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ContractError([f"duplicate key '{key}'"], "invalid_json")
        out[key] = value
    return out


def _reject(token):
    raise ContractError([f"non-standard number {token}"], "invalid_json")


def load_json(path):
    try:
        text = Path(path).read_text(encoding="utf-8")
        return json.loads(text, object_pairs_hook=_no_duplicates, parse_constant=_reject)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ContractError([f"{path}: {exc}"], "invalid_json") from exc


def _is_type(v, t):
    number = isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
    return {"object": isinstance(v, dict), "array": isinstance(v, list),
            "string": isinstance(v, str), "boolean": isinstance(v, bool), "null": v is None,
            "number": number, "integer": number and float(v).is_integer()}[t]


def _equal(a, b):
    """JSON equality: true is not 1."""
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(_equal, a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_equal(a[k], b[k]) for k in a)
    return a == b


class Registry:
    def __init__(self, directory=SCHEMA_DIR):
        self.schemas = {}
        for path in sorted(Path(directory).glob("*.schema.json")):
            schema = load_json(path)
            self.schemas[schema["$id"]] = schema

    def resolve(self, ref):
        base, _, pointer = ref.partition("#")
        node = self.schemas[base]
        for part in filter(None, pointer.split("/")):
            node = node[part]
        return node

    def errors(self, name, instance):
        return list(self._check(self.schemas[f"urn:arsk:schema:1:{name}"], instance, "$"))

    def _check(self, s, v, at):
        unknown = set(s) - KEYWORDS - ANNOTATIONS
        if unknown:
            raise RuntimeError(f"unsupported schema keyword(s): {sorted(unknown)}")
        if "$ref" in s:
            yield from self._check(self.resolve(s["$ref"]), v, at)
        if "type" in s:
            types = s["type"] if isinstance(s["type"], list) else [s["type"]]
            if not any(_is_type(v, t) for t in types):
                yield f"{at}: expected type {'/'.join(types)}"
                return
        if "const" in s and not _equal(v, s["const"]):
            yield f"{at}: must equal {s['const']!r}"
        if "enum" in s and not any(_equal(v, e) for e in s["enum"]):
            yield f"{at}: value not in {s['enum']}"
        if isinstance(v, dict):
            for key in s.get("required", []):
                if key not in v:
                    yield f"{at}: missing required field '{key}'"
            props = s.get("properties", {})
            for key, value in v.items():
                if key in props:
                    yield from self._check(props[key], value, f"{at}.{key}")
                elif s.get("additionalProperties") is False:
                    yield f"{at}: unknown field '{key}'"
        if isinstance(v, list):
            if len(v) < s.get("minItems", 0):
                yield f"{at}: needs at least {s['minItems']} item(s)"
            if "maxItems" in s and len(v) > s["maxItems"]:
                yield f"{at}: allows at most {s['maxItems']} item(s)"
            if s.get("uniqueItems") and any(_equal(a, b) for i, a in enumerate(v) for b in v[i + 1:]):
                yield f"{at}: items must be unique"
            if "items" in s:
                for i, item in enumerate(v):
                    yield from self._check(s["items"], item, f"{at}[{i}]")
        if isinstance(v, str):
            if len(v) < s.get("minLength", 0):
                yield f"{at}: string too short"
            if "maxLength" in s and len(v) > s["maxLength"]:
                yield f"{at}: string too long"
            if "pattern" in s:
                pattern = s["pattern"]
                if pattern.endswith("$"):
                    pattern = pattern[:-1] + r"\Z"  # Python's $ also matches before "\n"
                if not re.search(pattern, v):
                    yield f"{at}: does not match pattern {s['pattern']}"
        if _is_type(v, "number"):
            if "minimum" in s and v < s["minimum"]:
                yield f"{at}: below minimum {s['minimum']}"
            if "maximum" in s and v > s["maximum"]:
                yield f"{at}: above maximum {s['maximum']}"
            if "exclusiveMinimum" in s and v <= s["exclusiveMinimum"]:
                yield f"{at}: must be greater than {s['exclusiveMinimum']}"
        for sub in s.get("allOf", []):
            yield from self._check(sub, v, at)
        if "if" in s and "then" in s and not list(self._check(s["if"], v, at)):
            yield from self._check(s["then"], v, at)
