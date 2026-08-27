#!/usr/bin/env python3
"""
Checkpoint test script - runs pipeline on two questions and captures outputs
Requires OPENAI_API_KEY in environment or .env file
"""

import os
from dotenv import load_dotenv

# Load .env if exists
load_dotenv()

# Check for API key
if not os.getenv("OPENAI_API_KEY"):
    print("ERROR: OPENAI_API_KEY not set. Create a .env file with your API key:")
    print("  OPENAI_API_KEY=your_key_here")
    exit(1)

from lcel_no_json_example import (
    decomposer, parse_subq_runnable, run_answers_runnable, combiner, pipeline
)


def run_question(question):
    print(f"\n{'='*60}")
    print(f"QUESTION: {question}")
    print(f"{'='*60}")

    # Step 1: Decompose
    print("\n1. DECOMPOSED SUB-QUESTIONS:")
    decomposed = decomposer.invoke({"question": question})
    subqs = parse_subq_runnable.invoke(decomposed)
    for i, q in enumerate(subqs, 1):
        print(f"   {i}. {q}")

    # Step 2: Answer sub-questions
    print("\n2. SUB-ANSWERS:")
    answers = run_answers_runnable.invoke(subqs)
    for i, a in enumerate(answers, 1):
        print(f"   {i}. Answer: {a['answer']}")
        print(f"      Steps:")
        for s in a["steps"]:
            print(f"      - {s}")

    # Step 3: Combine
    print("\n3. FINAL SYNTHESIS:")
    formatted = {"subanswers_text": "\n".join([
        f"{i}. Answer: {a['answer']}\n   Steps:\n" + "\n".join(f"   - {s}" for s in a["steps"])
        for i, a in enumerate(answers, 1)
    ])}
    combined = combiner.invoke(formatted)
    final = getattr(combined, "content", str(combined))
    print(final)

    return {
        "question": question,
        "subquestions": subqs,
        "subanswers": answers,
        "final": final
    }


if __name__ == "__main__":
    # Two test questions
    questions = [
        "How can I reduce latency in a web app that serves ML predictions?",
        "What are the best practices for securing a REST API?"
    ]

    results = []
    for q in questions:
        results.append(run_question(q))

    # Print summary for README
    print("\n\n" + "="*60)
    print("README SUMMARY")
    print("="*60)
    print("LCEL pipes (|) used:")
    print("  - decompose_prompt | ChatOpenAI")
    print("  - answer_prompt | ChatOpenAI")
    print("  - format_runnable | combine_prompt | ChatOpenAI")
    print("  - Full pipeline: decomposer | parse_subq_runnable | run_answers_runnable | combiner")
    print("\nbatch() helps by running all sub-question answers in parallel,")
    print("reducing total latency from sequential N calls to ~1 call time.")