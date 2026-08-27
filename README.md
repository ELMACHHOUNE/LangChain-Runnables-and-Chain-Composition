# LangChain LCEL Checkpoint Solution

This directory contains the solution for the LangChain Runnables and Chain Composition checkpoint.

## Files

- `lcel_no_json_example.py` - Main pipeline implementation using LCEL
- `parsers.py` - Parser utilities (extracted for testability)
- `test_decomposer.py` - Unit tests (asserts decomposer returns ≤3 sub-questions)
- `test_checkpoint.py` - Integration test running two questions through pipeline
- `.env.example` - Template for OpenAI API key

## Setup

1. Install dependencies:
   ```bash
   pip install langchain-openai langchain-core python-dotenv
   ```

2. Create `.env` file with your OpenAI API key:
   ```bash
   cp .env.example .env
   # Edit .env and add your OPENAI_API_KEY
   ```

## Running the Checkpoint

Run the full pipeline on two test questions:
```bash
python test_checkpoint.py
```

Run unit tests:
```bash
python test_decomposer.py -v
```

## LCEL Pipeline Composition

The pipeline uses LCEL pipes (`|`) to compose:
1. `decompose_prompt | ChatOpenAI` - Decomposes question into ≤3 sub-questions
2. `parse_subq_runnable` - Parses numbered list output
3. `run_answers_runnable` - Runs `answer_chain.batch()` for parallel sub-question answering
4. `format_runnable | combine_prompt | ChatOpenAI` - Synthesizes final answer

## Why `batch()` Helps

`answer_chain.batch(inputs)` runs all sub-questions in parallel, reducing total latency from sequential N×call_time to ~1×call_time.