# lcel_no_json_example.py

from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from parsers import (
    parse_subq_runnable,
    run_answers_runnable,
    format_runnable,
)

# 1) Decomposer: ask LLM to return numbered sub-questions like:
# "1. ...\n2. ...\n3. ..."

decompose_prompt = PromptTemplate.from_template(
    "Split the question into up to 3 concise sub-questions. "
    "Return them as a numbered list (1., 2., 3.), nothing else.\n\nQuestion:\n{question}"
)

decomposer = decompose_prompt | ChatOpenAI(model="gpt-3.5-turbo", temperature=0.0)

# 2) Answer each sub-question returning plain text with label lines:
# "Answer: <one-line answer>\nSteps:\n- step1\n- step2"

answer_prompt = PromptTemplate.from_template(
    "You are a concise assistant. For the sub-question below, produce:\n"
    "Answer: <one-line answer>\nSteps:\n- <step1>\n- <step2>\nKeep it short.\n\nSub-question: {subq}"
)

answer_chain = answer_prompt | ChatOpenAI(model="gpt-3.5-turbo", temperature=0.2)

# 3) Combiner: synthesize final short answer from the list of plain sub-answers

combine_prompt = PromptTemplate.from_template(
    "Synthesize a single concise final answer from these numbered sub-answer blocks.\n\n"
    "Input (each item is like 'Answer: ...' and 'Steps: - ...'):\n{subanswers_text}\n\n"
    "Return exactly three lines:\n1) Final Answer: <one line>\n2) Key points: - <p1>; - <p2>\n3) Confidence: <low/medium/high>"
)

combiner = format_runnable | combine_prompt | ChatOpenAI(model="gpt-3.5-turbo", temperature=0.0)

# Pipeline composition
pipeline = decomposer | parse_subq_runnable | run_answers_runnable | combiner

if __name__ == "__main__":
    q = "How can I reduce latency in a web app that serves ML predictions?"
    final = pipeline.invoke({"question": q})
    print(getattr(final, "content", str(final)))