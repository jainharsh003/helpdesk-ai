# Day 8 - LangGraph Workflow

## Architecture

```text
START
  |
classify
  |
  +---- question ----> answer_from_docs ----> END
  |
  +---- issue --------> create_ticket -------> END