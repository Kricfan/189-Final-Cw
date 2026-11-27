import csv
import sys
from pathlib import Path
from collections import defaultdict


def read_csv(filename):
    """Read a CSV file and return a list of dictionaries."""
    path = Path(filename)

    if not path.exists():
        raise FileNotFoundError(f"Could not find required file: {filename}")

    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def load_dataset(student_id):
    """Load the generated coursework files for one student ID."""
    tasks_file = f"wm189_tasks_{student_id}.csv"
    dependencies_file = f"wm189_dependencies_{student_id}.csv"
    policy_file = f"wm189_policy_{student_id}.csv"

    tasks = read_csv(tasks_file)
    dependencies = read_csv(dependencies_file)
    policy_rows = read_csv(policy_file)

    if len(policy_rows) != 1:
        raise ValueError("The policy file should contain exactly one policy row.")

    policy = policy_rows[0]

    return tasks, dependencies, policy


def build_dependency_graph(tasks, dependencies):
    """
    Build an adjacency-list representation of the task dependency graph.

    Students should complete or adapt this function.
    """
    graph = defaultdict(list)

    for task in tasks:
        graph[task["task_id"]] = []

    for edge in dependencies:
        predecessor = edge["predecessor_task"]
        successor = edge["successor_task"]
        graph[predecessor].append(successor)

    return graph


def compute_adjusted_scores(tasks, dependencies, policy):
    """
    Compute adjusted task scores.
    """
    # Define Dictionary To return
    scores = {}
    max_deadline = max(float(t['deadline']) for t in tasks)
    # Loop through each task and calculate adjusted score based on the policy
    for task in tasks:
        deadline_bonus = (max_deadline - float(task['deadline'])) * float(policy['weight_deadline'])
        tasks_unlocked = len(dependencies.get(task['task_id'],[]))
        total_unlock_bonus = tasks_unlocked * float(policy['dependency_unlock_bonus'])
        # Calculate adjusted score based on the policy weights and task attributes
        adjusted_score = (float(task['base_value']) * float(policy['weight_value']))+ deadline_bonus + total_unlock_bonus - (float(task['difficulty']) * float(policy['weight_difficulty'])) - (float(task['risk_level']) * float(policy['weight_risk']))
        # Add mandatory bonus if the task is mandatory
        if str(task['mandatory']).lower() == "yes":
            adjusted_score += float(policy['mandatory_bonus'])
        scores[task['task_id']] = round(adjusted_score,2)
        task['adjusted_score'] = adjusted_score
    # Return the dictionary of adjusted scores
    return scores

def prepare_task_data(tasks, dependencies):
  "Builds dictionary to lookup tasks"

  task_search = {}
  for task in tasks:
    task_search[task["task_id"]] = task

  # Dictionary of Pre-requisites
  prerequisite_dict = {}
  for task in tasks:
    prerequisite_dict[task["task_id"]] = []
  for edge in dependencies:
    predecessor = edge["predecessor_task"]
    successor = edge["successor_task"]
    prerequisite_dict[successor].append(predecessor)

  # Include optional tasks if it's a prerequisite of a mandatory task
  must_include_tasks = []
  for task in tasks:
    if task["mandatory"].lower() == "yes":
      must_include_tasks.append(task["task_id"])

  added_prerequisite = True
  while added_prerequisite:
    added_prerequisite = False
    for each_task in must_include_tasks:
      for req in prerequisite_dict[each_task]:
        if req not in must_include_tasks:
          must_include_tasks.append(req)
          added_prerequisite = True

  return task_search, prerequisite_dict, must_include_tasks


def greedy_strategy(tasks, dependencies, policy):
    """
    Implement a greedy task-selection strategy.

    Students must decide the greedy rule, justify it, and implement it.
    """
    raise NotImplementedError("Students must implement a greedy strategy.")


def dynamic_programming_strategy(tasks, dependencies, policy):
    """
    Optional advanced strategy.

    Students may implement a knapsack-style DP approach here.
    """
    raise NotImplementedError("Students may implement a DP strategy here.")


def backtracking_strategy(tasks, dependencies, policy):
    """
    Optional advanced strategy.

    Students may implement backtracking with pruning here.
    """
    raise NotImplementedError("Students may implement a backtracking strategy here.")


def validate_dependencies(selected_task_ids, schedule_order, dependencies):
    """
    Check whether the proposed schedule respects task dependencies.

    Students should complete or adapt this function.
    """
    raise NotImplementedError("Students must implement dependency validation.")


def summarise_dataset(tasks, dependencies, policy):
    """Print basic dataset information."""
    total_duration = sum(int(task["duration"]) for task in tasks)
    mandatory_count = sum(1 for task in tasks if task["mandatory"].lower() == "yes")

    print("Dataset summary")
    print("----------------")
    print(f"Number of tasks: {len(tasks)}")
    print(f"Number of dependencies: {len(dependencies)}")
    print(f"Total task duration: {total_duration}")
    print(f"Mandatory tasks: {mandatory_count}")
    print(f"Available hours: {policy['available_hours']}")
    print(f"Maximum selected tasks: {policy['max_tasks']}")
    print()



def main():
    if len(sys.argv) != 2:
        print("Usage: python coursework_starter.py <student_id>")
        sys.exit(1)

    student_id = sys.argv[1]

    tasks, dependencies, policy = load_dataset(student_id)
    graph = build_dependency_graph(tasks, dependencies)

    summarise_dataset(tasks, dependencies, policy)
   # print(compute_adjusted_scores(tasks, graph, policy))
    task_search, prerequisite_dict, must_include_tasks = prepare_task_data(tasks, dependencies)
    print("Must-include tasks:", must_include_tasks)

    print("Dependency graph loaded.")
    print("Students should now implement at least two strategies and compare them.")


if __name__ == "__main__":
    main()