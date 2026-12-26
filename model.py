# OR-Tools CP-SAT model for instance FG-415453D94D
from ortools.sat.python import cp_model

JOBS = [f"J{i}" for i in range(1, 19)]
LINES = ["M1", "M2", "M3", "M4", "M5", "M6"]   # list order = priority tier

# cost of each job on M1..M6
COST = dict(zip(JOBS, [
    [9,7,10,3,10,7], [1,11,8,8,9,8], [1,11,12,11,12,8], [13,10,10,12,10,1],
    [10,8,2,8,9,7], [8,11,11,9,9,1], [9,12,13,3,10,9], [9,10,7,11,1,13],
    [11,11,12,10,8,3], [1,2,9,9,9,7], [12,9,11,11,3,7], [13,7,3,12,10,7],
    [13,8,1,11,11,9], [10,1,10,11,12,8], [1,12,8,13,10,11], [1,11,12,11,12,8],
    [11,1,10,11,13,7], [12,11,10,1,12,12]]))

# Section B. J3 keeps M1: Section G waives the Section F bar.
CLEARED = dict(zip(JOBS, [s.split() for s in [
    "M4 M6", "M1 M2 M4 M5", "M1 M3 M4", "M4 M5 M6", "M1 M3 M4 M6", "M1 M4 M5 M6",
    "M1 M4", "M2 M3 M4 M5", "M3 M6", "M1 M2 M6", "M5 M6", "M1 M2 M3 M5",
    "M3 M4 M6", "M1 M2 M6", "M1 M4 M6", "M1 M5", "M2 M3 M5", "M4 M5 M6"]]))

SEPARATE = [("J1","J17"), ("J15","J4"), ("J10","J5"), ("J14","J7"), ("J12","J18")]
HIGHER = [("J12","J1"), ("J12","J4"), ("J16","J6"), ("J5","J8")]  # first has lower tier number

m = cp_model.CpModel()
x = {(j, l): m.NewBoolVar(f"{j}_{l}") for j in JOBS for l in LINES}

for j in JOBS:
    m.AddExactlyOne(x[j, l] for l in LINES)
    for l in LINES:
        if l not in CLEARED[j]:
            m.Add(x[j, l] == 0)
for l in LINES:
    m.Add(sum(x[j, l] for j in JOBS) <= 4)                  # Section A
    for a, b in SEPARATE:
        m.Add(x[a, l] + x[b, l] <= 1)                       # Section C
m.Add(sum(x[j, "M2"] for j in JOBS) == 3)                   # Section E2
tier = {j: sum((i + 1) * x[j, l] for i, l in enumerate(LINES)) for j in JOBS}
for a, b in HIGHER:
    m.Add(tier[a] < tier[b])                                # Section D
m.Minimize(sum(COST[j][i] * x[j, l] for j in JOBS for i, l in enumerate(LINES)))

solver = cp_model.CpSolver()
status = solver.Solve(m)
print(solver.StatusName(status))
print({j: l for (j, l) in x if solver.Value(x[j, l])})
print(int(solver.ObjectiveValue()))
