from agents.llm import llm


def story_point_estimator(state):

    print("✅ Story Point Estimator Node")

    prompt = f"""
You are a Senior Engineering Manager,
Solution Architect,
and Agile Estimator.

==================================================
TICKET
==================================================

{state.get("ticket", "")}

==================================================
JIRA SUMMARY
==================================================

{state.get("jira_summary", "")}

==================================================
IMPLEMENTATION STATUS
==================================================

{state.get("implementation_status", "")}

==================================================
TICKET RESOLUTION
==================================================

{state.get("ticket_resolution", "")}

==================================================
IMPACT ANALYSIS
==================================================

{state.get("impact_analysis", "")}

==================================================
DEPENDENCY ANALYSIS
==================================================

{state.get("dependency_analysis", "")}

==================================================
REGRESSION ANALYSIS
==================================================

{state.get("regression_summary", "")}

==================================================
IMPACTED FILES
==================================================

{state.get("impacted_files", [])}

==================================================
EVIDENCE
==================================================

{state.get("evidence_list", [])}

==================================================
RULES
==================================================

Estimate implementation complexity.

Consider:

- Number of files
- Number of dependencies
- RBAC impact
- UI impact
- Service impact
- Testing effort
- Regression effort

Do NOT estimate based on ticket title alone.

If ticket is already implemented:

Return:

Story Points: 0

Effort: None

==================================================
OUTPUT FORMAT
==================================================

# Complexity

Very Small
Small
Medium
Large
Very Large

# Estimated Story Points

Choose:

0
1
2
3
5
8
13
21

# Estimated Effort

Hours or days.

# Factors Considered

Bullet list.

# Development Risk

Low
Medium
High

# Recommendation

# Confidence Score

0-100
"""

    response = llm.invoke(prompt)

    return {
        "story_point_estimate":
            response.content
    }