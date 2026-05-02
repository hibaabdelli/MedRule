"""
Medical Diagnosis - Production Rules Engine
Implements: Forward Chaining (DFS/BFS), Backward Chaining (DFS/BFS)
"""

from collections import deque

# ─────────────────────────────────────────────
#  KNOWLEDGE BASE
# ─────────────────────────────────────────────

RULES = [
    {"id": "R1",  "conditions": ["fever", "cough", "body_ache"],           "conclusion": "flu"},
    {"id": "R2",  "conditions": ["flu", "fatigue"],                         "conclusion": "severe_flu"},
    {"id": "R3",  "conditions": ["cough", "sore_throat", "runny_nose"],     "conclusion": "cold"},
    {"id": "R4",  "conditions": ["cold", "headache"],                       "conclusion": "sinusitis"},
    {"id": "R5",  "conditions": ["fever", "fatigue", "loss_of_taste"],      "conclusion": "covid"},
    {"id": "R6",  "conditions": ["covid", "shortness_of_breath"],           "conclusion": "severe_covid"},
    {"id": "R7",  "conditions": ["fever", "chills", "headache"],            "conclusion": "malaria"},
    {"id": "R8",  "conditions": ["malaria", "fatigue"],                     "conclusion": "severe_malaria"},
    {"id": "R9",  "conditions": ["sore_throat", "fever", "fatigue"],        "conclusion": "strep_throat"},
    {"id": "R10", "conditions": ["cough", "shortness_of_breath", "fever"],  "conclusion": "pneumonia"},
]

SYMPTOMS = [
    "fever", "cough", "fatigue", "headache", "sore_throat",
    "body_ache", "runny_nose", "loss_of_taste", "shortness_of_breath", "chills"
]

DISEASES = list({r["conclusion"] for r in RULES})

DISEASE_LABELS = {
    "flu": "Flu",
    "severe_flu": "Severe Flu",
    "cold": "Common Cold",
    "sinusitis": "Sinusitis",
    "covid": "COVID-19",
    "severe_covid": "Severe COVID-19",
    "malaria": "Malaria",
    "severe_malaria": "Severe Malaria",
    "strep_throat": "Strep Throat",
    "pneumonia": "Pneumonia",
}


# ─────────────────────────────────────────────
#  FORWARD CHAINING — DFS
#  Fire ONE rule → restart scan immediately (stack-like)
# ─────────────────────────────────────────────

def forward_dfs(initial_facts: list[str]) -> dict:
    kb = set(initial_facts)
    steps = []
    tree = []
    tree.append(f"[Forward Chaining + DFS]")
    tree.append(f"Initial facts: {{{', '.join(sorted(kb))}}}")

    visited = set()
    changed = True
    cycle = 0

    while changed:
        changed = False
        cycle += 1
        tree.append(f"─── Cycle {cycle} ───")

        for rule in RULES:
            key = rule["id"] + "|" + ",".join(sorted(kb))
            if key in visited:
                continue
            visited.add(key)

            tree.append(f"  Try {rule['id']}: [{' ∧ '.join(rule['conditions'])}] → {rule['conclusion']}")

            if all(c in kb for c in rule["conditions"]) and rule["conclusion"] not in kb:
                kb.add(rule["conclusion"])
                steps.append({
                    "step":    len(steps) + 1,
                    "cycle":   cycle,
                    "rule_id": rule["id"],
                    "conditions": rule["conditions"],
                    "derived": rule["conclusion"],
                    "kb":      sorted(kb),
                })
                tree.append(f"  ✓ FIRED {rule['id']} → derived: {rule['conclusion']}")
                changed = True
                break  # DFS: restart immediately after one firing
            else:
                missing = [c for c in rule["conditions"] if c not in kb]
                if missing:
                    tree.append(f"  ✗ Missing: [{', '.join(missing)}]")

    derived = [f for f in sorted(kb) if f not in initial_facts]
    diseases = [d for d in derived if d in DISEASES]
    tree.append(f"Done — {len(steps)} rules fired.")

    return {
        "method":  "Forward Chaining + DFS",
        "steps":   steps,
        "kb":      sorted(kb),
        "derived": derived,
        "diseases": diseases,
        "proved":  bool(diseases),
        "tree":    tree,
        "fired_rules": [s["rule_id"] for s in steps],
    }


# ─────────────────────────────────────────────
#  FORWARD CHAINING — BFS
#  Fire ALL matching rules per cycle (level-by-level)
# ─────────────────────────────────────────────

def forward_bfs(initial_facts: list[str]) -> dict:
    kb = set(initial_facts)
    steps = []
    tree = []
    tree.append(f"[Forward Chaining + BFS]")
    tree.append(f"Initial facts: {{{', '.join(sorted(kb))}}}")

    changed = True
    level = 0

    while changed:
        changed = False
        level += 1
        tree.append(f"─── Level {level} ───")

        for rule in RULES:
            tree.append(f"  Try {rule['id']}: [{' ∧ '.join(rule['conditions'])}] → {rule['conclusion']}")

            if all(c in kb for c in rule["conditions"]) and rule["conclusion"] not in kb:
                kb.add(rule["conclusion"])
                steps.append({
                    "step":    len(steps) + 1,
                    "cycle":   level,
                    "rule_id": rule["id"],
                    "conditions": rule["conditions"],
                    "derived": rule["conclusion"],
                    "kb":      sorted(kb),
                })
                tree.append(f"  ✓ FIRED {rule['id']} → derived: {rule['conclusion']}")
                changed = True  # BFS: keep scanning ALL rules this level
            else:
                missing = [c for c in rule["conditions"] if c not in kb]
                if missing:
                    tree.append(f"  ✗ Missing: [{', '.join(missing)}]")

    derived = [f for f in sorted(kb) if f not in initial_facts]
    diseases = [d for d in derived if d in DISEASES]
    tree.append(f"Done — {len(steps)} rules fired.")

    return {
        "method":  "Forward Chaining + BFS",
        "steps":   steps,
        "kb":      sorted(kb),
        "derived": derived,
        "diseases": diseases,
        "proved":  bool(diseases),
        "tree":    tree,
        "fired_rules": [s["rule_id"] for s in steps],
    }


# ─────────────────────────────────────────────
#  BACKWARD CHAINING — DFS
#  Recursive depth-first proof
# ─────────────────────────────────────────────

def backward_dfs(goal: str, initial_facts: list[str]) -> dict:
    kb = set(initial_facts)
    steps = []
    tree = []
    tree.append(f"[Backward Chaining + DFS]")
    tree.append(f"Goal: {goal}")

    def prove(g: str, stack: list, depth: int) -> bool:
        indent = "  " * depth
        tree.append(f"{indent}? Prove: {g}")

        if g in kb:
            tree.append(f"{indent}✔ Already known: {g}")
            steps.append({"depth": depth, "goal": g, "status": "known"})
            return True

        relevant = [r for r in RULES if r["conclusion"] == g]

        if not relevant:
            tree.append(f"{indent}✗ No rules conclude: {g}")
            steps.append({"depth": depth, "goal": g, "status": "fail"})
            return False

        for rule in relevant:
            tree.append(f"{indent}Try {rule['id']}: {' ∧ '.join(rule['conditions'])} → {rule['conclusion']}")

            if g in stack:
                tree.append(f"{indent}↺ Cycle detected! Skip {g}")
                continue

            all_met = True
            for cond in rule["conditions"]:
                if not prove(cond, stack + [g], depth + 1):
                    all_met = False
                    break  # DFS: bail on first failure

            if all_met:
                kb.add(g)
                tree.append(f"{indent}✓ Proved: {g} via {rule['id']}")
                steps.append({
                    "depth":   depth,
                    "goal":    g,
                    "rule_id": rule["id"],
                    "conditions": rule["conditions"],
                    "status":  "proved",
                })
                return True

        tree.append(f"{indent}✗ Cannot prove: {g}")
        steps.append({"depth": depth, "goal": g, "status": "fail"})
        return False

    proved = prove(goal, [], 0)
    tree.append(f"Result: {'✓ PROVED' if proved else '✗ CANNOT PROVE'} \"{goal}\"")

    derived = [f for f in sorted(kb) if f not in initial_facts]
    return {
        "method":  "Backward Chaining + DFS",
        "goal":    goal,
        "proved":  proved,
        "steps":   steps,
        "kb":      sorted(kb),
        "derived": derived,
        "diseases": [goal] if proved and goal in DISEASES else [],
        "tree":    tree,
        "fired_rules": [s["rule_id"] for s in steps if "rule_id" in s],
    }


# ─────────────────────────────────────────────
#  BACKWARD CHAINING — BFS
#  Level-by-level subgoal exploration using a queue
# ─────────────────────────────────────────────

def backward_bfs(goal: str, initial_facts: list[str]) -> dict:
    kb = set(initial_facts)
    steps = []
    tree = []
    tree.append(f"[Backward Chaining + BFS]")
    tree.append(f"Goal: {goal}")

    proven = set(initial_facts)
    queue = deque([(goal, 0)])   # (goal, depth)
    enqueued = {goal}
    retry_count = {}

    while queue:
        g, depth = queue.popleft()
        indent = "  " * depth
        tree.append(f"{indent}? Prove: {g}")

        if g in proven:
            tree.append(f"{indent}✔ Already proven: {g}")
            steps.append({"depth": depth, "goal": g, "status": "known"})
            continue

        relevant = [r for r in RULES if r["conclusion"] == g]

        if not relevant:
            tree.append(f"{indent}✗ No rules for: {g}")
            steps.append({"depth": depth, "goal": g, "status": "fail"})
            continue

        fired = False
        for rule in relevant:
            tree.append(f"{indent}Try {rule['id']}: {' ∧ '.join(rule['conditions'])} → {rule['conclusion']}")
            if all(c in proven for c in rule["conditions"]):
                proven.add(g)
                kb.add(g)
                tree.append(f"{indent}✓ Proved: {g} via {rule['id']}")
                steps.append({
                    "depth":   depth,
                    "goal":    g,
                    "rule_id": rule["id"],
                    "conditions": rule["conditions"],
                    "status":  "proved",
                })
                fired = True
                break  # proved — stop trying rules for this goal

            else:
                # BFS: enqueue ALL unproven subgoals across all rules
                for cond in rule["conditions"]:
                    if cond not in proven and cond not in enqueued:
                        enqueued.add(cond)
                        queue.append((cond, depth + 1))
                        tree.append(f"{indent}  → Enqueue subgoal: {cond}")

        if not fired:
            # Re-enqueue to retry after subgoals are processed (limit retries)
            retry_key = g
            retry_count[retry_key] = retry_count.get(retry_key, 0) + 1
            if retry_count[retry_key] <= len(RULES):
                queue.append((g, depth))

    proved = goal in proven
    tree.append(f"Result: {'✓ PROVED' if proved else '✗ CANNOT PROVE'} \"{goal}\"")

    derived = [f for f in sorted(proven) if f not in initial_facts]
    return {
        "method":  "Backward Chaining + BFS",
        "goal":    goal,
        "proved":  proved,
        "steps":   steps,
        "kb":      sorted(proven),
        "derived": derived,
        "diseases": [goal] if proved and goal in DISEASES else [],
        "tree":    tree,
        "fired_rules": [s["rule_id"] for s in steps if "rule_id" in s],
    }


# ─────────────────────────────────────────────
#  DISPATCHER
# ─────────────────────────────────────────────

def run_inference(method: str, symptoms: list[str], goal: str = "") -> dict:
    dispatch = {
        "fwd_dfs": lambda: forward_dfs(symptoms),
        "fwd_bfs": lambda: forward_bfs(symptoms),
        "bwd_dfs": lambda: backward_dfs(goal, symptoms),
        "bwd_bfs": lambda: backward_bfs(goal, symptoms),
    }
    if method not in dispatch:
        raise ValueError(f"Unknown method: {method}")
    return dispatch[method]()