"""Read the static course data without executing browser JavaScript."""

import json
from pathlib import Path
import re


def js_data(root: Path, filename: str, name: str):
    source = (root / "docs" / filename).read_text(encoding="utf-8")
    return json.loads(source.split(f"const {name} = ", 1)[1].strip().removesuffix(";"))


def questions_for(root: Path, chapter_ids: set):
    bank = js_data(root, "questions.js", "questions")
    if set(bank) != chapter_ids:
        raise ValueError(f"Quiz coverage mismatch: {set(bank) ^ chapter_ids}")
    prompts = set()
    for key, items in bank.items():
        if len(items) != 3:
            raise ValueError(f"Expected three questions in {key}")
        for item in items:
            choices = item["choices"]
            if len(choices) != 3 or len(set(choices)) != 3 or not all(c.strip() for c in choices):
                raise ValueError(f"Invalid choices in {key}")
            if type(item["correct"]) is not int or item["correct"] not in range(3):
                raise ValueError(f"Missing answer in {key}")
            if not item["why"].strip() or not item["prompt"].strip() or item["prompt"] in prompts:
                raise ValueError(f"Duplicate or incomplete question in {key}")
            prompts.add(item["prompt"])
    return bank


def audit_study(root: Path, items):
    chapters = {s["id"] for s in items if re.fullmatch(r"[FS]\d\d", s["id"])}
    bank = questions_for(root, chapters)
    models = (root / "docs/models.js").read_text(encoding="utf-8")
    legacy = (root / "docs/lab.js").read_text(encoding="utf-8")
    generated = re.findall(r"^\s+([SF]\d\d): \[", models, flags=re.M)
    custom = set(re.findall(r'id === "([SF]\d\d)"', legacy))
    if len(set(generated)) != len(generated) or set(generated) & custom or set(generated) | custom != chapters:
        raise ValueError("Each chapter needs exactly one interactive model")
    homes = {step["id"]: step["track"] for step in items}
    for step in items:
        key = step["id"]
        if step["track"] != "extra" and any(homes[x] != step["track"] for x in step["needs"]):
            raise ValueError(f"Cross-track prerequisite in {key}")
        if key in chapters:
            source = (root / step["doc"]).read_text(encoding="utf-8")
            for part in ("lab", "quiz"):
                if f"book.html#{key}/{part}" not in source:
                    raise ValueError(f"Missing {part} link for {key}")
    print(f"PASS: {len(chapters)} interactive chapters, {sum(map(len, bank.values()))} questions.")
