"""Contract API: schema validation plus the cross-reference rules JSON Schema cannot express."""
from datetime import datetime, timezone

from .validator import SCHEMA_DIR, ContractError, Registry, load_json

_REGISTRY = Registry()
_TABLE = load_json(SCHEMA_DIR / "contracts.json")["skills"]
SKILLS = [row["skill_name"] for row in _TABLE]
DEPENDS_ON = {row["skill_name"]: row["depends_on"] for row in _TABLE}
HEADER = ("schema_version", "project_id", "content_id", "content_format")
TOLERANCE = 0.05   # total duration against target
EPS = 0.05         # seconds


def validate(name, instance):
    errors = _REGISTRY.errors(name, instance)
    if errors:
        raise ContractError(errors)
    return instance


def make_error(code, message, skill_name, severity="error", retryable=False, field_path=None):
    error = {"code": code, "message": message, "severity": severity, "skill_name": skill_name,
             "retryable": retryable, "occurred_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    if field_path:
        error["field_path"] = field_path
    return validate("error", error)


def _ids(rows, key, problems):
    ids = [r[key] for r in rows]
    if len(ids) != len(set(ids)):
        problems.append(f"duplicate {key}")
    return set(ids)


def _known(values, allowed, label, problems):
    for value in sorted(set(values) - set(allowed)):
        problems.append(f"unknown {label} '{value}'")


def _contiguous(rows, label, problems):
    clock = 0
    for row in rows:
        if abs(row["start_seconds"] - clock) > EPS:
            problems.append(f"{label}: gap or overlap at {row['start_seconds']}s, expected {clock}s")
        clock = row["start_seconds"] + row["duration_seconds"]
    return clock


def _duration(total, target, label, problems):
    if abs(total - target) > target * TOLERANCE:
        problems.append(f"{label}: total {total}s is outside 5% of {target}s")


def check_consistency(data, content_format, config):
    """data maps skill_name -> that skill's data. Rules run when their inputs are present."""
    p = []
    fmt = config["formats"][content_format]
    target = fmt.get("duration_seconds")
    strategy = data.get("content_strategy")
    if strategy:
        planned = strategy["target_duration_seconds"]
        if content_format == "long" and planned != target:
            p.append(f"long video target must be {target}s")
        if content_format == "short" and planned > fmt["max_duration_seconds"]:
            p.append("short exceeds max_duration_seconds")
        target = planned
        if strategy["niche"] not in config["niches"]:
            p.append("niche not enabled in config")
    if target is None:
        # Shorts without content_strategy in the payload: follow the nearest upstream plan.
        for skill, key in (("story_architecture", "sections"), ("script_writing", "segments"),
                           ("voice_over", "tracks")):
            if skill in data:
                target = sum(r["duration_seconds"] for r in data[skill][key])
                break
    if "trend_research" in data:
        ids = _ids(data["trend_research"]["ideas"], "idea_id", p)
        if strategy:
            _known([strategy["selected_idea_id"]], ids, "idea_id", p)
    facts = None
    if "research" in data:
        sources = _ids(data["research"]["sources"], "source_id", p)
        facts = _ids(data["research"]["facts"], "fact_id", p)
        for fact in data["research"]["facts"]:
            _known(fact["source_ids"], sources, "source_id", p)
    sections = None
    if "story_architecture" in data:
        rows = data["story_architecture"]["sections"]
        sections = _ids(rows, "section_id", p)
        if target:
            _duration(sum(r["duration_seconds"] for r in rows), target, "story", p)
        if facts is not None:
            _known([f for r in rows for f in r["fact_ids"]], facts, "fact_id", p)
    segments = None
    if "script_writing" in data:
        rows = data["script_writing"]["segments"]
        segments = _ids(rows, "segment_id", p)
        if target:
            _duration(sum(r["duration_seconds"] for r in rows), target, "script", p)
        if sections is not None:
            _known([r["section_id"] for r in rows], sections, "section_id", p)
        if facts is not None:
            _known([f for r in rows for f in r["fact_ids"]], facts, "fact_id", p)
    hook = data.get("hook_retention")
    if hook and segments is not None:
        _known([r["segment_id"] for r in hook["retention_points"]], segments, "segment_id", p)
    tracks = None
    if "voice_over" in data:
        rows = data["voice_over"]["tracks"]
        tracks = _ids(rows, "track_id", p)
        end = _contiguous(rows, "voice_over", p)
        if target:
            _duration(end, target, "voice_over", p)
        if segments is not None:
            used = [r["segment_id"] for r in rows]
            _known(used, segments, "segment_id", p)
            if segments - set(used):
                p.append("voice_over does not cover every script segment")
        if hook and not rows[0]["text"].startswith(hook["hook_text"]):
            p.append("first voice track must start with hook_text")
    prompts = None
    if "visual_prompt" in data:
        visual = data["visual_prompt"]
        characters = _ids(visual["characters"], "character_id", p)
        prompts = _ids(visual["prompts"], "prompt_id", p)
        for row in visual["prompts"]:
            _known(row["character_ids"], characters, "character_id", p)
        if segments is not None:
            used = {r["segment_id"] for r in visual["prompts"]}
            _known(used, segments, "segment_id", p)
            if segments - used:
                p.append("visual_prompt does not cover every script segment")
    for name in ("visual_prompt", "storyboard", "video_editing"):
        if name in data and data[name]["aspect_ratio"] != fmt["aspect_ratio"]:
            p.append(f"{name}: aspect_ratio must be {fmt['aspect_ratio']}")
    if content_format == "short":
        for skill, key in (("story_architecture", "sections"), ("script_writing", "segments"),
                           ("voice_over", "tracks"), ("storyboard", "scenes")):
            if skill in data and sum(r["duration_seconds"] for r in data[skill][key]) > fmt["max_duration_seconds"]:
                p.append(f"{skill}: longer than the short maximum")
    scenes = None
    if "storyboard" in data:
        rows = data["storyboard"]["scenes"]
        scenes = _ids(rows, "scene_id", p)
        end = _contiguous(rows, "storyboard", p)
        if target:
            _duration(end, target, "storyboard", p)
        if prompts is not None:
            _known([r["prompt_id"] for r in rows], prompts, "prompt_id", p)
        if tracks is not None:
            used = {r["track_id"] for r in rows}
            _known(used, tracks, "track_id", p)
            if tracks - used:
                p.append("storyboard does not cover every voice track")
    video = data.get("video_editing")
    if video:
        end = _contiguous(video["timeline"], "video_editing", p)
        if abs(end - video["duration_seconds"]) > EPS:
            p.append("timeline length differs from duration_seconds")
        if target:
            _duration(video["duration_seconds"], target, "video", p)
        if content_format == "short" and video["duration_seconds"] > fmt["max_duration_seconds"]:
            p.append("short video too long")
        wide, tall = (int(x) for x in video["aspect_ratio"].split(":"))
        if video["width"] * tall != video["height"] * wide:
            p.append("width/height do not match aspect_ratio")
        if scenes is not None:
            used = [r["scene_id"] for r in video["timeline"]]
            _known(used, scenes, "scene_id", p)
            if scenes - set(used):
                p.append("timeline does not cover every scene")
    qc = data.get("quality_control")
    if qc:
        names = [c["check_id"] for c in qc["checks"]]
        if len(set(names)) != 7 or len(names) != 7:
            p.append("quality_control needs each of the 7 checks exactly once")
    pub = data.get("publishing")
    if pub:
        if not qc or qc["verdict"] != "approved":
            p.append("publishing requires an approved quality_control")
        if video:
            if video["render_status"] != "rendered":
                p.append("video is not rendered")
            if pub["video_path"] != video["output_path"]:
                p.append("publishing video_path differs from rendered output")
        needs_human = config["automation"]["manual_publish_approval"] or pub["privacy_status"] == "public"
        if needs_human and not pub["human_approved"]:
            p.append("human approval required")
    return p


def _raise_if(problems):
    if problems:
        raise ContractError(problems, "cross_reference_failed")


def validate_input(envelope):
    skill = envelope.get("skill_name") if isinstance(envelope, dict) else None
    if skill not in SKILLS:
        raise ContractError([f"unknown skill_name {skill!r}"])
    validate(f"{skill}.input", envelope)
    if envelope["config"]["project_id"] != envelope["project_id"]:
        _raise_if(["config.project_id differs from envelope project_id"])
    _raise_if(check_consistency(envelope["payload"], envelope["content_format"], envelope["config"]))
    return envelope


def validate_output(envelope, input_envelope):
    """Validate an output against the input that produced it."""
    validate_input(input_envelope)
    skill = input_envelope["skill_name"]
    validate(f"{skill}.output", envelope)
    _raise_if([f"{k} differs from input" for k in HEADER if envelope[k] != input_envelope[k]])
    if envelope["status"] != "failed":
        data = dict(input_envelope["payload"], **{skill: envelope["data"]})
        problems = check_consistency(data, envelope["content_format"], input_envelope["config"])
        # publishing needs the QC and video carried in its own payload
        _raise_if(problems)
    return envelope


def build_input(skill_name, config, outputs, content_id, content_format):
    """Build the next skill's input. outputs maps skill_name -> (output, the input that produced it)."""
    payload = {}
    for dep in DEPENDS_ON[skill_name]:
        if dep not in outputs:
            raise ContractError([f"{skill_name} needs output of {dep}"], "missing_dependency")
        output, produced_by = outputs[dep]
        validate_output(output, produced_by)
        expected = (config["project_id"], content_id, content_format)
        actual = (output["project_id"], output["content_id"], output["content_format"])
        if output["skill_name"] != dep or actual != expected:
            _raise_if([f"output of {dep} belongs to another skill, project, content or format"])
        if output["status"] != "success":
            raise ContractError([f"{dep} status is {output['status']}"], "missing_dependency")
        payload[dep] = output["data"]
    return validate_input({
        "schema_version": "1.0.0", "project_id": config["project_id"], "content_id": content_id,
        "content_format": content_format, "skill_name": skill_name, "status": "success",
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "config": config, "payload": payload, "errors": []})


def validate_message(message, input_envelope):
    validate("message", message)
    output = validate_output(message["output"], input_envelope)
    problems = [f"message {k} differs from output" for k in HEADER[:3] if message[k] != output[k]]
    if message["from_skill"] != output["skill_name"]:
        problems.append("from_skill differs from output skill_name")
    if message["from_skill"] not in DEPENDS_ON[message["to_skill"]]:
        problems.append("to_skill does not consume from_skill")
    if output["status"] != "success":
        problems.append("only success outputs may be forwarded")
    _raise_if(problems)
    return message
