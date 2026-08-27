"""Parser utilities for LCEL pipeline"""
import re
from langchain_core.runnables import RunnableLambda


def parse_numbered_subquestions(base_msg):
    text = getattr(base_msg, "content", str(base_msg)).strip()
    lines = re.split(r"\r?\n", text)
    subqs = []
    for line in lines:
        m = re.match(r"\s*\d+\s*[.)]\s*(.*\S.*)$", line)
        if m:
            subqs.append(m.group(1).strip())
        if len(subqs) >= 3:
            break
    if not subqs and text:
        subqs = [text]
    return subqs


parse_subq_runnable = RunnableLambda(parse_numbered_subquestions)


def run_answers(subquestions):
    from lcel_no_json_example import answer_chain
    inputs = [{"subq": q} for q in subquestions]
    outputs = answer_chain.batch(inputs)
    parsed = []
    for out in outputs:
        text = getattr(out, "content", str(out)).strip()
        answer_line = None
        steps = []
        for line in text.splitlines():
            if line.lower().startswith("answer:"):
                answer_line = line.split(":", 1)[1].strip()
            elif re.match(r"\s*[-•]\s+", line):
                steps.append(re.sub(r"^\s*[-•]\s+", "", line).strip())
        parsed.append({"answer": answer_line or text, "steps": steps or ["(no steps parsed)"], "raw": text})
    return parsed


run_answers_runnable = RunnableLambda(run_answers)


def format_subanswers_block(ans_list):
    blocks = []
    for i, a in enumerate(ans_list, start=1):
        blocks.append(f"{i}. Answer: {a['answer']}")
        blocks.append("   Steps:")
        for s in a["steps"]:
            blocks.append(f"   - {s}")
    return "\n".join(blocks)


format_runnable = RunnableLambda(lambda answers: {"subanswers_text": format_subanswers_block(answers)})