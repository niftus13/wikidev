#!/usr/bin/env python3
"""project.md, rules, skills 폴더로 AI 도구별 지침과 Skill 파일을 만든다. Python 3.8 이상, 추가 설치 없음.

사용법:
  python3 ai-rules/build.py            상위 폴더(저장소 루트)에 생성
  python3 ai-rules/build.py --check    생성 파일이 최신인지 검사만 함 (CI용)
  python3 ai-rules/build.py --force    직접 만든 기존 파일을 .bak으로 옮기고 생성
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MARK = "<!-- ai-rules/build.py가 생성함. 직접 고치지 말고 ai-rules 폴더의 원본을 고칠 것 -->"
EMPTY = "(미입력)"
CHAT_LIMIT = 1500
AGENTS_MAX_LINES = 200
AGENTS_MAX_BYTES = 32 * 1024
# project.md의 경로 항목과, 그 경로의 파일을 다룰 때 자동으로 들어갈 지침
SCOPED_RULES = {"백엔드 경로": "backend", "프론트엔드 경로": "frontend", "테스트 경로": "test"}
SKILL_FOLDERS = [".agents/skills", ".claude/skills"]
GEMINI_FILES = ["AGENTS.md", "GEMINI.md"]
RULE_ORDER = ["common.md", "backend.md", "frontend.md", "design-patterns.md", "test.md", "docs.md", "collaboration.md"]


def read(path):
    return path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").strip()


def nest(text):
    """합친 문서에서 제목 단계가 맞도록 한 단계씩 내린다."""
    return re.sub(r"^(#+ )", r"#\1", text, flags=re.M)


def read_rules():
    """rules 폴더의 지침을 (파일 이름, 내용) 목록으로 돌려준다. 목록에 없는 파일은 이름순으로 뒤에 둔다."""
    found = {path.name: read(path) for path in (HERE / "rules").glob("*.md")}
    if "common.md" not in found:
        sys.exit("오류: rules/common.md가 없음")
    names = [name for name in RULE_ORDER if name in found] + sorted(set(found) - set(RULE_ORDER))
    return [(name, found[name]) for name in names]


def rule_index(rules):
    """공통 지침이 가리키지 않는, 팀이 추가한 지침을 언제 읽을지 알려 주는 표를 만든다. 각 파일의 첫 문단이 읽을 때를 설명한다."""
    rows = []
    for name, text in rules:
        scope = re.match(r"# .+\n\n([^#\n].*)", text)
        if not scope:
            sys.exit(f"오류: rules/{name}은 제목과 언제 적용하는지 적은 문단으로 시작해야 함")
        rows.append(f"| `{HERE.name}/rules/{name}` | {scope[1]} |")
    return (
        "## 추가로 읽을 지침\n\n"
        "\"진행 방법\"의 2단계에서 이번 작업에 해당하는 아래 파일도 읽는다.\n\n"
        "| 파일 | 언제 읽나 |\n| :- | :- |\n" + "\n".join(rows)
    )


def build_scoped_rules(project, rules):
    """해당 경로의 파일을 다룰 때 Claude Code와 Copilot이 자동으로 읽는 지침 파일을 만든다."""
    outputs, texts = {}, dict(rules)
    for label, area in SCOPED_RULES.items():
        line = re.search(rf"^- {label}: (.+)$", project, flags=re.M)
        patterns = re.findall(r"`([^`]+)`", line[1]) if line else []
        text = texts.get(f"{area}.md")
        if not patterns or not text:
            continue
        if any(char in pattern for pattern in patterns for char in "{},"):
            sys.exit(f"오류: project.md의 {label}에는 중괄호와 쉼표를 쓸 수 없음. 경로마다 백틱으로 따로 적을 것")
        paths = "\n".join(f"  - {json.dumps(p, ensure_ascii=False)}" for p in patterns)
        apply_to = json.dumps(",".join(patterns), ensure_ascii=False)
        # 경로 설정이 첫 줄부터 나와야 하므로 안내 문구는 그 뒤에 넣는다.
        outputs[f".claude/rules/ai-rules-{area}.md"] = f"---\npaths:\n{paths}\n---\n\n{MARK}\n\n{text}\n"
        outputs[f".github/instructions/ai-rules-{area}.instructions.md"] = (
            f"---\napplyTo: {apply_to}\n---\n\n{MARK}\n\n{text}\n"
        )
    return outputs


def find_leftovers(root, outputs):
    """전에 생성했지만 이제 원본이 없는 파일을 찾는다. 직접 만든 파일은 찾지 않는다."""
    patterns = [".claude/rules/ai-rules-*.md", ".github/instructions/ai-rules-*.instructions.md"]
    patterns += [f"{folder}/*/SKILL.md" for folder in SKILL_FOLDERS]
    found = [path for pattern in patterns for path in sorted(root.glob(pattern))]
    return [p for p in found if p.relative_to(root).as_posix() not in outputs and MARK in p.read_text(encoding="utf-8-sig")]


def build_skills(root):
    """skills 폴더의 Skill을 도구별 위치에 둘 내용으로 만든다. 저장소가 같은 이름의 Skill을 이미 갖고 있으면 그것을 쓴다."""
    outputs = {}
    for source in sorted((HERE / "skills").glob("*/SKILL.md")):
        name, text = source.parent.name, read(source)
        header = re.match(r"---\n(.*?)\n---\n", text, flags=re.S)
        if not header or not re.search(rf"^name: {re.escape(name)}$", header[1], flags=re.M) \
                or not re.search(r"^description: \S", header[1], flags=re.M):
            sys.exit(f"오류: skills/{name}/SKILL.md 맨 위에 폴더 이름과 같은 name과 description이 필요함")
        paths = [f"{folder}/{name}/SKILL.md" for folder in SKILL_FOLDERS]
        custom = [p for p in paths if (root / p).exists() and MARK not in (root / p).read_text(encoding="utf-8-sig")]
        if custom:
            print(f"유지   {custom[0]} (저장소에 있던 Skill을 사용)")
            continue
        # name과 description이 첫 줄부터 나와야 하므로 안내 문구는 그 뒤에 넣는다.
        for path in paths:
            outputs[path] = f"{header[0]}\n{MARK}\n{text[header.end():]}\n"
    return outputs


def build_outputs(warnings):
    source = re.sub(r"<!--.*?-->\n?", "", read(HERE / "project.md"), flags=re.S)
    lines = source.split("\n")
    missing = [l.split(":")[0].lstrip("- ") for l in lines if EMPTY in l]
    if missing:
        warnings.append("project.md에 비어 있는 항목: " + ", ".join(missing))
    project = re.sub(r"\n{3,}", "\n\n", "\n".join(l for l in lines if EMPTY not in l)).strip()
    if missing:
        project += "\n- 여기에 없는 정보는 저장소의 설정 파일에서 확인한다. 확인할 수 없으면 추측하지 말고 \"확인할 점\"에 적는다."

    rules = read_rules()
    common, areas = nest(rules[0][1]), rules[1:]
    head = f"{MARK}\n\n# AI 개발 지침\n\n{project}\n\n"
    extra = [(name, text) for name, text in areas if name not in RULE_ORDER]
    agents = head + common + "\n" + ("\n" + rule_index(extra) + "\n" if extra else "")
    everything = head + "\n\n".join([common] + [nest(text) for _, text in areas]) + "\n"
    if agents.count("\n") > AGENTS_MAX_LINES:
        warnings.append(f"AGENTS.md가 {AGENTS_MAX_LINES}줄을 넘어 규칙 준수율이 떨어질 수 있음")
    if len(agents.encode("utf-8")) > AGENTS_MAX_BYTES:
        warnings.append("AGENTS.md가 32KiB를 넘어 Codex에서 일부가 빠질 수 있음")

    chat = read(HERE / "chat.md")
    if len(chat) > CHAT_LIMIT:
        sys.exit(f"오류: chat.md가 {len(chat)}자임. {CHAT_LIMIT}자 이하로 줄일 것")

    return {
        "AGENTS.md": agents,
        "CLAUDE.md": f"{MARK}\n\n@AGENTS.md\n",
        ".github/copilot-instructions.md": agents,
        f"{HERE.name}/all.md": everything,
        **build_scoped_rules(project, rules),
    }


def gemini_settings(path):
    """기존 Gemini 설정을 유지하면서 AGENTS.md를 읽게 한 새 내용을 돌려준다. 바꿀 것이 없으면 None."""
    data = json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}
    context = data.setdefault("context", {})
    names = context.get("fileName", [])
    names = [names] if isinstance(names, str) else list(names)
    if "AGENTS.md" in names:
        return None
    context["fileName"] = ["AGENTS.md"] + names if names else GEMINI_FILES
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def main():
    parser = argparse.ArgumentParser(description="AI 도구별 지침 파일 생성")
    parser.add_argument("--check", action="store_true", help="최신인지 검사만 함")
    parser.add_argument("--force", action="store_true", help="기존 파일을 .bak으로 옮기고 생성")
    args = parser.parse_args()
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")

    root = HERE.parent
    warnings, problems = [], []
    outputs = {**build_outputs(warnings), **build_skills(root)}
    for name, text in outputs.items():
        path = root / name
        current = path.read_text(encoding="utf-8-sig") if path.exists() else None
        if current == text:
            print(f"최신   {name}")
            continue
        if name == "CLAUDE.md" and current and MARK not in current and re.search(r"^@AGENTS\.md\s*$", current, flags=re.M):
            print("유지   CLAUDE.md (AGENTS.md를 불러오고 있음)")
            continue
        if args.check:
            problems.append(f"{name}: 원본과 다름. build.py를 다시 실행할 것")
            continue
        own = current is None or MARK in current
        if not own and not args.force:
            problems.append(f"{name}: 직접 만든 파일이 있어 건드리지 않음. 필요한 내용을 project.md로 옮긴 뒤 --force로 실행할 것")
            continue
        if not own:
            backup = path.with_name(path.name + ".bak")
            if backup.exists():
                problems.append(f"{name}: 백업 {backup.name}이 이미 있어 건드리지 않음")
                continue
            path.rename(backup)
            print(f"백업   {name}.bak")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
        print(f"생성   {name}")

    for path in find_leftovers(root, outputs):
        name = path.relative_to(root).as_posix()
        if args.check:
            problems.append(f"{name}: 원본이 없는 생성 파일. build.py를 다시 실행할 것")
            continue
        path.unlink()
        print(f"삭제   {name} (원본이 없는 생성 파일)")

    name = ".gemini/settings.json"
    path = root / name
    try:
        text = gemini_settings(path)
    except (ValueError, AttributeError, TypeError):
        problems.append(f'{name}: 자동으로 수정할 수 없음. context.fileName에 "AGENTS.md"를 직접 추가할 것')
    else:
        if text is None:
            print(f"최신   {name}")
        elif args.check:
            problems.append(f"{name}: AGENTS.md 설정이 없음")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text.encode("utf-8"))
            print(f"생성   {name}")

    for w in warnings:
        print(f"주의   {w}", file=sys.stderr)
    for p in problems:
        print(f"문제   {p}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
