"""loj-notes の検査。

1. 各ファイルが schema/note.schema.json に合う。
2. ファイルの置き場所が notes/<record>/<relation または revision>.yaml である。
3. 一つのファイルに、同じ kind の説明が二つない。「いわゆる」を含む一言（通称）に出典がある。
4. --registry と --laws を与えたとき、target の record が登録台帳にあり、その法令リポジトリの
   history.yaml に target の relation（または revision）がある。

    python scripts/check.py [--registry DIR --laws DIR]

--laws は、法令リポジトリを Record ID の名前で置いたディレクトリ。4 は、登録台帳と history.yaml が
検査器（loj-validator）の検査に合格していることを前提とし、その形は検査しない。CI では先に検査器を
実行する（README.md の「検査」）。

一言が機械の変更一覧と食い違わないこと、出典が説明を裏付けることは、検査せずレビューで確かめる。
"""
import argparse
import json
import pathlib
import sys

import yaml
from jsonschema import Draft202012Validator

ROOT = pathlib.Path(__file__).resolve().parents[1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--registry")
    ap.add_argument("--laws")
    args = ap.parse_args()
    validator = Draft202012Validator(json.loads((ROOT / "schema/note.schema.json").read_text(encoding="utf-8")))
    errors = []
    files = sorted((ROOT / "notes").glob("*/*.yaml"))
    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        for e in validator.iter_errors(data):
            errors.append(f"{rel}: schema: {e.message}")
        if not isinstance(data, dict) or "target" not in data:
            continue
        t = data["target"]
        name = t.get("relation") or t.get("revision")
        if path.parent.name != t.get("record") or path.stem != name:
            errors.append(f"{rel}: place it at notes/{t.get('record')}/{name}.yaml")
        for n in data.get("notes", []):
            if (isinstance(n, dict) and n.get("kind") == "headline" and isinstance(n.get("text"), str)
                    and "いわゆる" in n["text"] and not n.get("sources")):
                errors.append(f"{rel}: a headline with a popular name (いわゆる) needs sources")
        kinds = [n.get("kind") for n in data.get("notes", []) if isinstance(n, dict)]
        for k in set(kinds):
            if kinds.count(k) > 1:
                errors.append(f"{rel}: two notes of kind {k}")
        if args.registry and args.laws:
            record = pathlib.Path(args.registry) / "records" / f"{t.get('record')}.yaml"
            if not record.is_file():
                errors.append(f"{rel}: record {t.get('record')} is not in the registry")
                continue
            history = pathlib.Path(args.laws) / t["record"] / "history.yaml"
            if not history.is_file():
                errors.append(f"{rel}: no history.yaml for {t['record']}")
                continue
            h = yaml.safe_load(history.read_text(encoding="utf-8"))
            if "relation" in t and t["relation"] not in {r["id"] for r in h.get("relations", [])}:
                errors.append(f"{rel}: relation {t['relation']} is not in {t['record']}/history.yaml")
            if "revision" in t and t["revision"] not in {r["id"] for r in h.get("revisions", [])}:
                errors.append(f"{rel}: revision {t['revision']} is not in {t['record']}/history.yaml")
    for e in errors:
        print(e)
    print(f"{len(files)} files, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
