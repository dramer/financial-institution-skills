"""Check with the Z3 solver that a transfer preserves the total, for every whole number.

  arithmetic.py [--broken]

Exit codes: 0 proven in this model, 10 counterexample found, 20 inconclusive.
"""
import sys

from z3 import Int, Solver, sat, unsat

source, destination, amount, fee = (Int(n) for n in ("source", "destination", "amount", "fee"))
assumptions = [amount > 0, source >= amount]
credited = amount
if "--broken" in sys.argv:  # a fee is taken and never recorded
    assumptions += [fee > 0, fee < amount]
    credited = amount - fee

solver = Solver()
solver.set("timeout", 30_000)
solver.add(*assumptions)
if solver.check() != sat:  # a rule about impossible inputs would always look proven
    print("INCONCLUSIVE: no input satisfies the assumptions")
    sys.exit(20)
solver.add((source - amount) + (destination + credited) != source + destination)
answer = solver.check()
if answer == unsat:
    print("PROVEN in this model: the total does not change")
    sys.exit(0)
if answer == sat:
    print(f"COUNTEREXAMPLE: {solver.model()}")
    sys.exit(10)
print(f"INCONCLUSIVE: {solver.reason_unknown()}")
sys.exit(20)
