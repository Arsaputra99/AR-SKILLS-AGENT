"""Valid documents and deliberately broken copies, shared by the Python tests and the Ajv cross-check."""
import copy
from pathlib import Path

from ar_data_contract import load_json

ROOT = Path(__file__).resolve().parent.parent


def positives():
    out = [("message", load_json(ROOT / "examples/message.json")),
           ("error", load_json(ROOT / "examples/error.json")),
           ("voice_over.output", load_json(ROOT / "examples/failed_output.json"))]
    for path in sorted((ROOT / "examples").glob("*/*.json")):
        doc = load_json(path)
        if path.name == "project_config.json":
            out.append(("project_config", doc))
            continue
        skill, kind = path.name[3:-5].rsplit(".", 1)
        out.append((f"{skill}.{kind}", doc))
        if kind == "output":
            out.append((skill, doc["data"]))
    return out


def _paths(node, prefix=()):
    if isinstance(node, dict):
        for k, v in node.items():
            yield prefix + (k,)
            yield from _paths(v, prefix + (k,))
    elif isinstance(node, list) and node:
        yield from _paths(node[0], prefix + (0,))


def _at(doc, path):
    for key in path[:-1]:
        doc = doc[key]
    return doc


def mutations():
    """(label, schema_name, broken_document); every one must be rejected."""
    seen = set()
    for name, doc in positives():
        if name in seen or name.endswith(".input") or name.endswith(".output"):
            continue
        seen.add(name)
        for path in _paths(doc):
            where = f"{name}:{'.'.join(map(str, path))}"
            optional = path[-1] in ("field_path", "scheduled_at", "video_url")
            freeform = path[0] == "output"
            if freeform and len(path) > 1:
                continue
            if not optional:
                bad = copy.deepcopy(doc)
                del _at(bad, path)[path[-1]]
                yield f"missing {where}", name, bad
            bad = copy.deepcopy(doc)
            _at(bad, path)[path[-1]] = 12.5 if isinstance(_at(doc, path)[path[-1]], (str, dict, list, bool)) else "x"
            if not isinstance(_at(doc, path)[path[-1]], float):
                yield f"type {where}", name, bad
        bad = dict(copy.deepcopy(doc), extra_field=1)
        yield f"extra field {name}", name, bad
    for skill_kind in ("research.input", "research.output"):
        doc = next(d for n, d in positives() if n == skill_kind)
        for key in doc:
            bad = copy.deepcopy(doc)
            del bad[key]
            yield f"envelope missing {key} ({skill_kind})", skill_kind, bad
    base = dict(positives())
    def bad(name, label, change):
        doc = copy.deepcopy(base[name])
        change(doc)
        return label, name, doc
    yield bad("research", "fact without source", lambda d: d["facts"][0].update(claim_type="fact", source_ids=[]))
    yield bad("trend_research", "verified without url", lambda d: d["ideas"][0].update(evidence_status="verified"))
    yield bad("quality_control", "approved with fail", lambda d: d["checks"][0].update(result="fail"))
    yield bad("publishing", "scheduled without time", lambda d: d.update(publish_state="scheduled"))
    yield bad("video_editing", "path traversal", lambda d: d.update(output_path="../x.mp4"))
    yield bad("research.output", "newline in id", lambda d: d.update(project_id="prj_abc\n"))
    yield bad("research.output", "success without data", lambda d: d.update(data=None))
    yield bad("research.output", "failed without errors", lambda d: d.update(status="failed", data=None))
