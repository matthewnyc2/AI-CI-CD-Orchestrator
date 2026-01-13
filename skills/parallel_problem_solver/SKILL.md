---
name: Parallel Problem Solver
description: Decomposes a complex task into multiple perspectives, runs parallel analysis sessions for each perspective, and synthesizes the results into a comprehensive document.
author: Jules
version: 1.0.0
---

# Parallel Problem Solver

This skill enables you to tackle complex problems by leveraging a swarm of 12 parallel "Jules" sessions, each approaching the task from a unique angle. A 13th session monitors the progress and compiles the final result.

## Usage

When a user presents a complex task that requires multi-faceted analysis or brainstorming, use this skill.

1.  **Clarify the Task**: If the user's request is vague, ask for clarification to define a clear task.
2.  **Execute the Solver**: Run the `solver.py` script located in this directory. Pass the task description as an argument.

## Script Usage

```bash
python3 skills/parallel_problem_solver/solver.py "Your detailed task description here"
```

## How it works

1.  **Perspective Generation**: The system generates 12 distinct "angles" or personas relevant to the task.
2.  **Parallel Execution**: 12 independent sessions are launched. Each session adopts one of the generated angles and produces a report or solution.
3.  **Monitoring & Synthesis**: A monitor session oversees the process and, once all sessions complete, synthesizes their outputs into a final, cohesive document.
4.  **Output**: The script prints the final document to stdout and saves it to a file.
