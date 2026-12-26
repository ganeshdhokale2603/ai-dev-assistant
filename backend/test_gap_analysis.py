from graph.nodes.gap_analysis import gap_analysis


state = {
    "jira_summary":
        "Implement ReadOnly role for Preference Details",

    "jira_description":
        """
        ReadOnly users can view data only.
        No Add/Edit/Delete permissions.
        """,

    "implementation_status":
        """
        Status: Implemented
        """,

    "jira_comment_analysis":
        """
        Backend Feedback

        Rajen confirmed
        fields are mapped.

        QA Feedback

        Zubayr retested and
        issue still reproduces.

        Outstanding Action

        Retest required.
        """,

    "discovered_roles": [
        "Admin",
        "ReadOnly",
        "FullUpdate"
    ],

    "discovered_permissions": [
        "fullAccess",
        "contactAdd",
        "contactUpdate",
        "contactDelete"
    ],

    "hallucination_report":
        """
        SAFE
        """,

    "evidence_list": [

        {
            "file":
                "permissions.ts",

            "evidence":
                "ReadOnly: {"
        },

        {
            "file":
                "permissions.ts",

            "evidence":
                "fullAccess: false"
        },

        {
            "file":
                "preferences-details.component.ts",

            "evidence":
                "if (!this.permissionService.can('fullAccess'))"
        },

        {
            "file":
                "edit-preference-details.component.ts",

            "evidence":
                "this.isReadOnly = this.data?.readOnly ?? false;"
        }
    ],

    "code_context": [
        {
            "file":
                "permissions.ts",

            "content":
                """
                ReadOnly: {
                    fullAccess: false
                }
                """
        }
    ]
}

result = gap_analysis(
    state
)

print(
    result[
        "gap_analysis"
    ]
)