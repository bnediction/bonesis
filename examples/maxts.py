import bonesis
from bonesis.snippets import all_different
bonesis.settings["quiet"] = True

dom = bonesis.BooleanNetwork({"a": "!b", "b": "!a", "c": "!a&b"})
bo = bonesis.BoNesis(dom)
ts = bo.trapspace()

for i, t in enumerate(ts.assignments()):
    print(i,t)
print()
print("## subset-maximal")
for i, t in enumerate(ts.assignments(solutions="subset-maximal")):
    print(i,t)
print()
print("## subset-minimal")
for i, t in enumerate(ts.assignments(solutions="subset-minimal")):
    print(i,t)

print("\n\n******* within a=1 *****")
bo = bonesis.BoNesis(dom)
ts = bo.trapspace(within={"a": 1})

for i, t in enumerate(ts.assignments()):
    print(i,t)
print()
print("## subset-maximal")
for i, t in enumerate(ts.assignments(solutions="subset-maximal")):
    print(i,t)
print()
print("## subset-minimal")
for i, t in enumerate(ts.assignments(solutions="subset-minimal")):
    print(i,t)


print("\n\n******* exclude a=0,c=0 *****")
bo = bonesis.BoNesis(dom)
ts = bo.trapspace(exclude={"a": 0, "c": 0})

for i, t in enumerate(ts.assignments()):
    print(i,t)
print()
print("## subset-maximal")
for i, t in enumerate(ts.assignments(solutions="subset-maximal")):
    print(i,t)
print()
print("## subset-minimal")
for i, t in enumerate(ts.assignments(solutions="subset-minimal")):
    print(i,t)


print("\n\n******* reachable trap spaces from 010 *****")
dom = bonesis.BooleanNetwork({"a": "!b", "b": "!a", "c": "!a&b"})
bo = bonesis.BoNesis(dom)
ts = bo.trapspace()
~bo.obs({"a":0,"b":1,"c":0}) >= ts

for i, t in enumerate(ts.assignments()):
    print(i,t)
print()
