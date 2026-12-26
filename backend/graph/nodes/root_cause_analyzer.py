from agents.llm import llm


def root_cause_analyzer(state):

    print(
        "✅ Root Cause Analyzer"
    )

    prompt = f"""
You are a Senior Solution Architect,
Principal Engineer,
and Production Support Lead.

==================================================
JIRA SUMMARY
==================================================

{state.get("jira_summary", "")}

==================================================
JIRA DESCRIPTION
==================================================

{state.get("jira_description", "")}

==================================================
JIRA COMMENT ANALYSIS
==================================================

{state.get("jira_comment_analysis", "")}

==================================================
IMPLEMENTATION STATUS
==================================================

{state.get("implementation_status", "")}

==================================================
TICKET RESOLUTION
==================================================

{state.get("ticket_resolution", "")}

==================================================
EVIDENCE
==================================================

{state.get("evidence_list", [])}

==================================================
DEPENDENCY ANALYSIS
==================================================

{state.get("dependency_analysis", "")}

==================================================
IMPACT ANALYSIS
==================================================

{state.get("impact_analysis", "")}

==================================================
ROOT CAUSE INVESTIGATION ORDER
==================================================

Always investigate in this order:

1. Source data issue
2. Mapping issue
3. API issue
4. UI issue
5. Permission issue
6. Configuration issue

==================================================
CRITICAL RULES
==================================================

Never conclude:

"UI functionality missing"

unless source code evidence proves the
UI functionality does not exist.

Never conclude:

"History functionality missing"

unless source code proves:

- no history component exists
- no history rendering exists
- no history configuration exists

If source code already contains:

- history component
- history configuration
- history rendering

then treat history functionality as existing.

--------------------------------------------------

Examples

Source payload:

employmentStatusStartDate = null

Root Cause:

Source data missing

NOT:

History functionality not implemented

--------------------------------------------------

Backend comment:

Fields mapped in backend

Root Cause:

Do not classify backend implementation as missing.

--------------------------------------------------

QA comment:

Issue still reproduced

Root Cause:

Issue reproduced is not itself a root cause.

Determine WHY it is reproduced.

==================================================
REASONING PROCESS
==================================================

Determine:

1. Most likely root cause
2. Evidence supporting root cause
3. Alternative explanations
4. Missing information
5. Recommended investigation

Use evidence only.

If evidence cannot prove root cause:

State:

Additional investigation required.

==================================================
OUTPUT FORMAT
==================================================

# Root Cause

# Supporting Evidence

# Alternative Possibilities

# Missing Information

# Recommended Investigation

# Confidence Score
"""

    response = llm.invoke(prompt)

    return {
        "root_cause_analysis":
            response.content
    }