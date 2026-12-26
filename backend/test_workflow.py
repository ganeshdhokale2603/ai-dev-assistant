from graph.workflow import graph

state = {
    "ticket": "MFS-10102"
}

result = graph.invoke(state)

print("\n")
print("=" * 80)
print("IMPLEMENTATION PLAN")
print("=" * 80)

print(result["implementation_plan"])

print("\n")
print("=" * 80)
print("REVIEW REPORT")
print("=" * 80)

print(result["review_report"])