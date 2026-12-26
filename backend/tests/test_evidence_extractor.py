"""Tests for graph.nodes.evidence_extractor.

Run from the backend directory:
    python -m pytest tests/test_evidence_extractor.py -v
"""

from graph.nodes.evidence_extractor import evidence_extractor


def make_state(summary, keywords, files):
    return {
        "jira_summary": summary,
        "keywords": keywords,
        "code_context": files,
    }


def test_history_ticket_finds_business_field():
    state = make_state(
        "Household Income Update Date missing in History",
        '["householdIncomeGroupUpdatedDate", "history"]',
        [{"file": "history-table-config.constants.ts", "content": (
            "export const columns = [\n"
            "  textColumn('householdIncomeGroupUpdatedDate', 'Household Income Update Date'),\n"
            "];\n"
        )}],
    )
    result = evidence_extractor(state)
    assert any("householdIncomeGroupUpdatedDate" in item["evidence"]
               for item in result["evidence_list"])
    assert all(item["file"] == "history-table-config.constants.ts"
               for item in result["evidence_list"])


def test_readonly_ticket_finds_permission_check():
    state = make_state(
        "ReadOnly Preference access",
        '["ReadOnly", "fullAccess", "preference"]',
        [{"file": "preferences-details.component.ts", "content": (
            "if (!this.permissionService.can('fullAccess')) {\n"
            "  return buildMenuActions({ onView: () => this.openView() });\n"
            "}\n"
        )}],
    )
    result = evidence_extractor(state)
    assert any("permissionService.can('fullAccess')" in item["evidence"]
               for item in result["evidence_list"])
    assert any("permissionService.can('fullAccess')" in item["evidence"]
               for item in result["readonly_evidence"])


def test_line_numbers_and_context_are_preserved():
    state = make_state(
        "History date", '["history"]',
        [{"file": "history.component.ts", "content": (
            "const first = 1;\n"
            "const second = 2;\n"
            "const historyDate = record.date;\n"
            "const fourth = 4;\n"
        )}],
    )
    result = evidence_extractor(state)
    match = next(item for item in result["evidence_list"]
                 if "historyDate" in item["evidence"])
    assert match["line"] == 3
    assert "2: const second" in match["context"]
    assert "3: const historyDate" in match["context"]
    assert "4: const fourth" in match["context"]


def test_same_text_on_different_lines_is_not_lost():
    state = make_state(
        "History", '["history"]',
        [{"file": "history.ts", "content": "history();\nhistory();\n"}],
    )
    result = evidence_extractor(state)
    assert {item["line"] for item in result["evidence_list"]} == {1, 2}
    assert len({(item["file"], item["line"])
                for item in result["evidence_list"]}) == len(result["evidence_list"])


def test_empty_source_returns_empty_lists():
    result = evidence_extractor(make_state("History", '["history"]', []))
    assert result == {"evidence_list": [], "readonly_evidence": []}


def test_unrelated_rbac_lines_do_not_dominate_history_ticket():
    state = make_state(
        "Household income history", '["householdIncome", "history"]',
        [
            {"file": "permissions.ts", "content": (
                "ReadOnly: { fullAccess: false }\n"
                "permissionService.can('fullAccess');\n"
            )},
            {"file": "history.component.ts", "content": (
                "const householdIncomeHistory = data.history;\n"
            )},
        ],
    )
    result = evidence_extractor(state)
    assert result["evidence_list"]
    assert result["evidence_list"][0]["file"] == "history.component.ts"
    assert not any(item["file"] == "permissions.ts" for item in result["evidence_list"])


def test_json_keywords_and_invalid_entries():
    state = make_state(
        "", '```json\n["employmentStatusStartDate", "history"]\n```',
        [{"file": "history.ts", "content": "const employmentStatusStartDate = value;\n"}],
    )
    result = evidence_extractor(state)
    assert len(result["evidence_list"]) == 1
    assert "employmentStatusStartDate" in result["evidence_list"][0]["matched_terms"]


def test_evidence_is_ranked_by_business_term_coverage():
    state = make_state(
        "History income", '["history", "income"]',
        [{"file": "history.ts", "content": (
            "const history = true;\n"
            "const incomeHistory = record.incomeHistory;\n"
        )}],
    )
    result = evidence_extractor(state)
    assert result["evidence_list"][0]["line"] == 2
    assert result["evidence_list"][0]["score"] >= result["evidence_list"][1]["score"]
