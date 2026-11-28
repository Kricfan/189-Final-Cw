# Development Log

## Overview

The code was first written in VS Code between the 27th October and 24th November 2026, before a Git
repository was set up. VS Code's Local History saved a timestamped copy of
`wm189_main_starter.py` on every save, shown in Part 1. Due to a work licence limitation - this had to be transferred to another device

The code was then rebuilt in this repository in stages on 26–27 Nov 2026, committing
and testing each stage. Part 2 is the true commit log and Part 3 describes each commit.

---

## Part 1: Original timeline (VS Code Local History)

| Date | Saves | Times | File length (lines) | Work done |
|---|---|---|---|---|
| 27 Oct 2026 | 1–8 | 14:59 – 15:21 | 147–150 | Adjusted score: Created formula, printed scores for validation |
| 16 Nov 2026 | 9–14 | 11:38 – 13:23 | 227–234 | Greedy strategy: Created score-per-hour ranking, prerequisites, mandatory tasks order and hour/task limits |
| 17 Nov 2026 | 15 | 11:53 | 235 | Started the second strategy as Dynamic Programming (`dynamic_programming_strategy`): graph, scores and mandatory tasks |
| 18 Nov 2026 | 16 | 08:44 | 246 | Switched the second strategy from Dynamic Programming to backtracking - then moved the setup (i.e. task lookup, prerequisites, mandatory tasks) into `backtracking_strategy` |
| 22 Nov 2026 | 17 | 11:22 | 278 | Refactored setup into `prepare_task_data` for usability and efficiency |
| 23 Nov 2026 | 18–21 | 10:41 – 10:46 | 339–342 | Backtracking Strategy: Recursive backtracking search with pruning alongside task handling in compliance with policy |
| 23 Nov 2026 | 22–23 | 12:36 – 12:42 | 361–365 | `validate_dependencies`; `main` runs and validates both strategies ensuring all criteria is met |
| 24 Nov 2026 | 24–43 | 09:28 – 10:32 | 400–450 | Test 4 (cycle detection), Test 5 (strategy comparison), output formatting |

A screenshot of the VS Code Timeline panel is included as supporting evidence.

---

## Part 2: True commit log

Output of `git log --reverse --format="%h | %ad | %an | %s"`:

```
e53b2b0 | 26 Nov 2026 18:41 | karthik | Generate Starter File + Initial commit of all files
d2c239a | 26 Nov 2026 19:00 | karthik | Implemented adjusted score formula
e1cef49 | 27 Nov 2026 06:52 | karthik | Built Prepare Task Data: Made task lookup, prerequisite and mandatory list
43f212a | 27 Nov 2026 06:57 | karthik | Built Greedy Strategy: Using a Score/hour ranking with mandatory tasks first, complying with hour and task limits
9cbf1f8 | 27 Nov 2026 08:16 | karthik | Built Backtracking Search (part 1): Using pruning and tested through a small test function
2e29fcf | 27 Nov 2026 09:03 | karthik | Built Backtracking Strategy (part 2: Made a mandatory starting order,checked feasibility, ranked candidates and defined pruning bounds
b531966 | 27 Nov 2026 09:29 | karthik | Built Backtracking Strategy (Part 3): Setup tracking variables, ran recursion and returned selected/rejected tasks
8b72e78 | 27 Nov 2026 09:40 | karthik | Built Validate Dependencies: Checks missing tasks, any unselected prerequisites and returns any errors
388994a | 27 Nov 2026 09:54 | karthik | Final Output in Main: Ran both algorithms, cleaned the output to be readable, printed selected and rejected tasks, validated schedules and output overall scors
827becf | 27 Nov 2026 10:04 | karthik | Completed Test 4: Detects an invalid dependency scenario
3fd736b | 27 Nov 2026 11:35 | karthik | Completed Test 5: Compares Greedy strategy and Backtracking strategy on greedy failure data
d39c7e7 | 28 Nov 2026 09:23 | karthik | Pep 8 + Cleanup of Code
```

---

## Part 3: Change log

### e53b2b0 – Initial commit (26 Nov 18:41)
- Added the generated dataset, the data generator and the unmodified starter file.

### d2c239a – Adjusted score formula (26 Nov 19:00)
- Adjusted Formula is computed - printed for verification.
- Bug found while testing: passing the dependency list instead of the dependency graph caused `AttributeError: 'list' object has no attribute 'get'`. Fixed by passing the graph built in `main`.

### e1cef49 – `prepare_task_data` (27 Nov 06:52)
- Made a reusable function: Contains Task lookup dictionary, prerequisite dictionary (successor + predecessors) and the must-include list (mandatory tasks plus all their prerequisites).
- Checked: must-include tasks are T005, T015, T026, T030, T038 and T038's prerequisites T010 and T039.

### 43f212a – Greedy strategy (27 Nov 06:57)
- Ranks tasks by adjusted score per hour with must-include tasks first; repeated passes select a task once its prerequisites are selected and the hour and task limits allow it.
- Checked: 81 hours, 23 tasks, all 7 must-include tasks selected, prerequisites before dependents.

### 9cbf1f8 – Backtracking search, part 1 (27 Nov 08:16)
- Recursive include/exclude search with branch-and-bound pruning (stops when the current score plus the remaining maximum cannot beat the best found).

### 2e29fcf – Backtracking strategy, part 2 (27 Nov 09:03)
- Places the must-include tasks in a dependency compliant starting order, returns an empty result if they alone exceed the limits, ranks optional candidates by score-per-hour after their prerequisites, and builds the pruning bounds.
- Checked: 7 starting tasks, 33 starting hours, 34 candidates, bound list of length 35 ending in 0.

### b531966 – Backtracking strategy, part 3 (27 Nov 09:29)
- Sets up the best-result tracker and search, runs the recursion, and returns selected tasks, rejected tasks, hours used and task count.
- Checked: 81 hours, 23 tasks.

### 8b72e78 – `validate_dependencies` (27 Nov 09:40)
- States selected tasks missing from the schedule order, prerequisites that were not selected and prerequisites placed after their dependent tasks.
- Tested with A → B → C: valid order passes - wrong order, unselected prerequisite and missing task are each reported. A missing task no longer causes an Error.

### 388994a – Output in `main` (27 Nov 09:54)
- Prints selected and rejected tasks, hours and task count for both strategies, validates both schedules and prints total adjusted score.
- Result: both schedules valid -  greedy 3377.34, backtracking 3653.8 with the same 81 hours and 23 tasks.

### 827becf – Test 4: invalid dependency scenario (27 Nov 10:04)
- Dummy cycle T001 → T002 → T003 → T001 built in code.
- `validate_dependencies` states `T003 must appear before T001` - algorithm visits 0 of 3 tasks and reports the cycle.

### 3fd736b – Test 5: greedy-failure comparison (27 Nov 11:35)
- Loads the Greedy-failure task and dependency files with a test policy of 10 available hours and base values only.
- Greedy selects GF1 + GF2 (9 hours, score 19) - Backtracking selects GF2 + GF3 (10 hours, score 20). Greedy takes GF1 for its higher value per hour, allowing comparison of strategies.

### d39c7e7 – Clean-up, PEP 8, and docstrings
- Fixed greedy task-limit check + output unchanged on this dataset.
- Formatted to PEP 8.
- Replaced starter docstrings with descriptions of each function.
- Removed leftover debug code.

### Final commit – Matched brief requirements (28 Nov)
- Tie-break rule: added `base_value` as the secondary sort key in both greedy and backtracking rankings (policy `tie_break_rule` = `highest_base_value_first`). 
- Mandatory feasibility check in `main`: Adds the hours and count of the must-include tasks and stops with an `INFEASIBLE` message if they exceed `available_hours` or `max_tasks`.
- Tests 1–3 labelled in the output: Test 1 confirms both schedules are valid, Test 2 shows all tasks need 165 hours against 81 available  (with 18 of 41 rejected) and Test 3 prints the positions of every selected dependency pair (13 edges, all prerequisites before dependents).
- Result: greedy 3377.34, backtracking 3653.8, both valid; Tests 4 and 5 unchanged.
- Added this development log.