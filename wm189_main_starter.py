import csv
from operator import itemgetter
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
    # Step 1 - Building a graph and calculating adjusted scores
    graph = build_dependency_graph(tasks, dependencies)
    scores = compute_adjusted_scores(tasks, graph, policy)

    # Steps 2 - Task lookup, pre-requisites dictionary and must-include tasks
    task_search, prerequisite_dict, must_include_tasks = prepare_task_data(tasks, dependencies)

    # Step 3 - Find Rank of each value based on adjusted_score/duration (sorted list)
    sorted_scores = dict(sorted(scores.items(), key = itemgetter(1)))
    scores_per_hour = {key: value/int(task_search[key]['duration']) for key, value in sorted_scores.items()}

    # Step 4 - Create Tracking Variables
    selected_tasks = []
    selected_set = set()
    task_hours = 0
    max_hours = int(policy['available_hours'])
    max_tasks = int(policy['max_tasks'])

    # Step 5 - Include optional tasks if its a prerequisite of a mandatory task
    must_include_set = set(must_include_tasks)
    ranked_tasks = sorted(scores_per_hour.keys(),key=lambda taskid: (taskid in must_include_set, scores_per_hour[taskid]),reverse=True)
    # Step 6 - Scan through list of tasks in order, check prerequisites and make sure duration is less than 81
    added_task = True
    while added_task:
        added_task = False
        for task_id in ranked_tasks:
            if task_id in selected_set:
                continue

            if all( req in selected_set for req in prerequisite_dict[task_id]):
                duration = int(task_search[task_id]['duration'])
                if task_hours + duration <= max_hours:
                    if len(selected_tasks) <= max_tasks:
                        selected_tasks.append(task_id)
                        selected_set .add(task_id)
                        task_hours += duration
                        added_task = True

    # Step 7 - Return
    rejected_tasks = [t['task_id'] for t in tasks if t['task_id'] not in selected_set]
    return selected_tasks, rejected_tasks, task_hours, len(selected_tasks)

def backtrack_search(index, current_tasks, current_set, current_hours, current_score, best,
                     context):
   " Backtracking search with pruning to find the best task selection "

   if current_score > best['score']:
      best['score'], best['hours'], best['tasks'] = current_score, current_hours, current_tasks.copy()

   if index == len(context['candidates']) or context['max_tasks'] == len(current_tasks):
      return
   if current_score + context['remaining_max_score'][index] <= best['score']:
      return
   task_id = context['candidates'][index]
   duration = int(context['task_search'][task_id]['duration'])
   score = context['scores'][task_id]
   if current_hours + duration <= context['max_hours'] and all( req in current_set for req in context['prerequisite_dict'][task_id]):
      current_tasks.append(task_id)
      current_set.add(task_id)
      backtrack_search(index + 1, current_tasks, current_set, current_hours + duration, current_score + score, best,
                     context)
      current_tasks.pop()
      current_set.remove(task_id)
   backtrack_search(index + 1, current_tasks, current_set, current_hours, current_score, best,
                         context)
"""def test_backtrack_search():
    context = {
        'candidates': ['A', 'B', 'C'],
        'remaining_max_score': [145, 85, 45, 0],
        'task_search': {'A': {'duration': '6'}, 'B': {'duration': '5'}, 'C': {'duration': '5'}},
        'prerequisite_dict': {'A': [], 'B': [], 'C': ['B']},
        'scores': {'A': 60, 'B': 40, 'C': 45},
        'max_hours': 10,
        'max_tasks': 3,
    }
    best_result = {'score': 0, 'hours': 0, 'tasks': []}
    backtrack_search(0, [], set(), 0, 0, best_result, context)
    print(best_result)"""


def backtracking_strategy(tasks, dependencies, policy):
    """
    Optional advanced strategy.

    Students may implement backtracking with pruning here.
    """
    graph = build_dependency_graph(tasks, dependencies)
    scores = compute_adjusted_scores(tasks, graph, policy)

    # Step 1 - retrieve previous lists/sets
    task_search, prerequisite_dict, must_include_tasks = prepare_task_data(tasks, dependencies)

    # Step 2 - Extract conditions
    max_hours = int(policy['available_hours'])
    max_tasks = int(policy['max_tasks'])

    # Step 3 - Check conditions to determine a starting order
    initial_tasks = []
    initial_set = set(initial_tasks)
    while len(initial_tasks)< len(must_include_tasks):
       progress = False
       for task in must_include_tasks:
          if task not in initial_set and all( req in initial_set for req in prerequisite_dict[task]):
             initial_tasks.append(task)
             initial_set.add(task)
             progress = True
       if not progress:
          return [], [t['task_id'] for t in tasks], 0, 0

    initial_score, initial_hours = 0,0
    for task in initial_tasks:
        initial_score += scores[task]
        initial_hours += int(task_search[task]['duration'])
    if len(initial_tasks) > max_tasks or initial_hours > max_hours:
       Selected_tasks = []
       return Selected_tasks, [t['task_id'] for t in tasks], 0, 0


    # Step 4 - Account for Optional tasks + sort that by efficiency + Optional Candidates
    optional, candidates = [], []
    placed_set = initial_set.copy()
    for task in tasks:
        if task['task_id'] not in initial_set:
            optional.append(task['task_id'])
    ranked_tasks = sorted(optional,key=lambda task_id: (scores[task_id]/int(task_search[task_id]['duration'])),reverse=True)
    while len(candidates) < len(ranked_tasks):
        progress = False
        for task in ranked_tasks:
            if task not in placed_set and all(req in placed_set for req in prerequisite_dict[task]):
                candidates.append(task)
                placed_set.add(task)
                progress = True
        if not progress:
           break
    remaining_max_score = []
    for i in range(len(candidates)+1):
        remaining_max_score.append(0)
    for j in reversed(range(len(candidates))):
       remaining_max_score[j] = scores[candidates[j]] + remaining_max_score[j+1]
    # print(initial_tasks, initial_hours, len(candidates), len(remaining_max_score), remaining_max_score[0], remaining_max_score[-1])

    # Step 5 - Setup variables to hold best current schedule
    best_tasks = initial_tasks.copy()
    best_hours = initial_hours
    best_score = initial_score

    # Step 6 - Build + Run Recursion
    context = {'candidates': candidates,'remaining_max_score': remaining_max_score,
               'task_search': task_search, 'prerequisite_dict': prerequisite_dict, 'scores': scores,
                 'max_hours': max_hours, 'max_tasks': max_tasks}
    best = {'tasks': initial_tasks.copy(), 'hours': initial_hours, 'score': initial_score}
    backtrack_search(0, initial_tasks.copy(), initial_set.copy(), initial_hours, initial_score, best,
                     context)
    selected_tasks = best['tasks']
    best_set = set(selected_tasks)
    rejected_tasks = []
    for task in task_search:
       if task not in best_set:
          rejected_tasks.append(task)
    return selected_tasks, rejected_tasks, best['hours'], len(selected_tasks)


def validate_dependencies(selected_task_ids, schedule_order, dependencies):
    """
    Check whether the proposed schedule respects task dependencies.
    """
    errors = []
    selected_tasks = set(selected_task_ids)
    position = {}
    for i, task_id in enumerate(schedule_order):
       position[task_id] =  i
    for task in selected_tasks:
       if task not in position:
          errors.append(f"{task} is missing from the schedule order")
    for item in dependencies:
       prerequisite_id = item['predecessor_task']
       dependent_id = item['successor_task']
       if dependent_id in selected_tasks:
          if prerequisite_id not in selected_tasks:
             errors.append(f"{dependent_id} requires {prerequisite_id} which wasn't selected")
          elif prerequisite_id in position and dependent_id in position:
             if position[prerequisite_id] >= position[dependent_id]:
                errors.append(f"{prerequisite_id} must appear before {dependent_id}")
    return len(errors) == 0, errors
def test_case_4():
   """Test Case 4 - invalid list"""
   dummy_dependencies = [{'predecessor_task':'T001', 'successor_task': 'T002'},
                   {'predecessor_task':'T002', 'successor_task': 'T003'},
                   {'predecessor_task':'T003', 'successor_task': 'T001'},]
   dummy_schedule = ['T001','T002','T003']
   dummy_tasks = [{'task_id':'T001'},{'task_id':'T002'},{'task_id':'T003'}]
   print(validate_dependencies(dummy_schedule,dummy_schedule,dummy_dependencies))
   graph = build_dependency_graph(dummy_tasks, dummy_dependencies)
   degree_per_task = {node: 0 for node in graph}
   queue = []
   visited_count = 0
   for node in graph:
      for neighbour in graph[node]:
         degree_per_task[neighbour] += 1
   for node in degree_per_task:
      if degree_per_task[node] ==0:
        queue.append(node)
   while queue != []:
      current = queue.pop(0)
      visited_count += 1
      for neighbour in graph[current]:
         degree_per_task[neighbour] -= 1
         if degree_per_task[neighbour] == 0:
            queue.append(neighbour)
   print("Tasks visited:", visited_count, "of", len(graph))
   if visited_count < len(graph):
      print("Dependencies has a cycle")
   else:
      print("No Cycle detected")

def test_case_5():
   """Test Case 5 - Compare both algorithms on greedy failure data"""
   test_tasks = read_csv("wm189_greedy_failure_tasks_u5683544.csv")
   test_dependencies = read_csv("wm189_greedy_failure_dependencies_u5683544.csv")
   test_policy = {'available_hours':'10','max_tasks':'4',
                  'weight_value':'1','weight_risk':'0', 'weight_difficulty':'0',
                  'mandatory_bonus':'0','weight_deadline':'0','dependency_unlock_bonus':'0'}
   print("-----------------------------------")
   print("BACKTRACKING STRATEGY ON GREEDY FAILURE DATA:")
   print()
   b_selected,b_rejected,b_hours,b_tasks =backtracking_strategy(test_tasks, test_dependencies, test_policy)
   print('Selected Tasks:',b_selected)
   print('Rejected Tasks:',b_rejected)
   print('Hours Used:',b_hours,)
   print('Number of Tasks:',b_tasks)
   print()
   test_scores = compute_adjusted_scores(test_tasks, build_dependency_graph(test_tasks, test_dependencies), test_policy)
   print('Total score:', sum(test_scores[t] for t in b_selected))
   print()
   print()
   print("-----------------------------------")
   print("GREEDY STRATEGY ON GREEDY FAILURE DATA:")
   print()
   g_selected,g_rejected,g_hours,g_tasks = greedy_strategy(test_tasks,test_dependencies, test_policy)
   print('Selected Tasks:',g_selected)
   print('Rejected Tasks:',g_rejected)
   print('Hours Used:',g_hours,)
   print('Number of Tasks:',g_tasks)
   print()
   test_scores = compute_adjusted_scores(test_tasks, build_dependency_graph(test_tasks, test_dependencies), test_policy)
   print('Total score:', sum(test_scores[t] for t in g_selected))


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
    scores = compute_adjusted_scores(tasks, graph, policy)


    summarise_dataset(tasks, dependencies, policy)
    greedy_selected_tasks, greedy_rejected_tasks, greedy_best_hours, greedy_best_no_tasks = greedy_strategy(tasks, dependencies, policy)
    print("GREEDY STRATEGY:")
    print('Selected Tasks:',greedy_selected_tasks,)
    print()
    print('Rejected Tasks:',greedy_rejected_tasks,)
    print()
    print('Best Hours Used:', greedy_best_hours,)
    print()
    print('Best Number of Tasks:',greedy_best_no_tasks)
    print()
    print("Greedy total score:", round(sum(scores[t] for t in greedy_selected_tasks), 2))
    print()
    print()
    print("-----------------------------------")
    print("VALIDATING GREEDY DEPENDENCIES:")
    print(validate_dependencies(greedy_selected_tasks,greedy_selected_tasks, dependencies))
    print()


    backtracking_selected_tasks, backtracking_rejected_tasks, backtracking_best_hours,backtracking_best_no_tasks= backtracking_strategy(tasks, dependencies, policy)
    print("-----------------------------------")
    print("BACKTRACKING STRATEGY:")
    print('Selected Tasks:',backtracking_selected_tasks,)
    print()
    print('Rejected Tasks:',backtracking_rejected_tasks,)
    print()
    print('Best Hours Used:',backtracking_best_hours,)
    print()
    print('Best Number of Tasks:',backtracking_best_no_tasks)
    print()
    print("Backtracking total score:", round(sum(scores[t] for t in backtracking_selected_tasks), 2))
    print()
    print()

    print("-----------------------------------")
    print("VALIDATING BACKTRACKING DEPENDENCIES:")
    print(validate_dependencies(backtracking_selected_tasks,backtracking_selected_tasks, dependencies))

    print()
    print("-----------------------------------")
    print("TEST CASE 4 - INVALID CYCLE DETECTION")
    test_case_4()

    print("-----------------------------------")
    print("TEST CASE 5 - COMPARISON OF BOTH STRATEGIES")
    test_case_5()
    print("Dependency graph loaded.")
   # print(compute_adjusted_scores(tasks, graph, policy))
    #task_search, prerequisite_dict, must_include_tasks = prepare_task_data(tasks, dependencies)
   # print("Must-include tasks:", must_include_tasks)
   # print(greedy_strategy(tasks, dependencies, policy))
    #test_backtrack_search()
   # print(backtracking_strategy(tasks, dependencies, policy))
    #test_dependencies = [{'predecessor_task': 'A', 'successor_task': 'B'},
        #    {'predecessor_task': 'B', 'successor_task': 'C'}]

    #print(validate_dependencies(['A', 'B', 'C'], ['A', 'B', 'C'], test_dependencies))
    #print(validate_dependencies(['A', 'B', 'C'], ['B', 'A', 'C'], test_dependencies))
    #print(validate_dependencies(['B', 'C'], ['B', 'C'], test_dependencies))
    #print(validate_dependencies(['A', 'B', 'C'], ['A', 'B'], test_dependencies))
    #print("Dependency graph loaded.")

if __name__ == "__main__":
    main()