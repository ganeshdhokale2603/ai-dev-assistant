import pytest

from graph.nodes.classify_files import (
    classify_file_type,
    classify_files,
)


@pytest.mark.parametrize(
    "file_path,expected",
    [
        (
            "src/app/features/history/history-details.component.ts",
            "ui",
        ),
        (
            "src/app/shared/constants/history-table-config.constants.ts",
            "config",
        ),
        (
            "src/app/core/security/permission.service.ts",
            "rbac",
        ),
        (
            "src/app/features/search/edit-preference-dialog.component.ts",
            "dialog",
        ),
        (
            "src/app/shared/services/history.service.ts",
            "services",
        ),
        (
            "src/app/shared/helpers/history.helper.ts",
            "helpers",
        ),
        (
            "src/app/features/history/history-details.component.spec.ts",
            "tests",
        ),
    ],
)
def test_classify_file_type(file_path, expected):

    assert classify_file_type(file_path) == expected


def test_classify_files_preserves_metadata():

    state = {
        "impacted_files": [
            {
                "file": "src/app/shared/constants/history-table-config.constants.ts",
                "score": 585,
                "line_number": 141,
                "keyword": "householdIncomeGroupUpdatedDate",
            }
        ]
    }

    result = classify_files(state)

    classified = result["classified_files"]

    assert len(classified["config"]) == 1

    assert classified["config"][0]["score"] == 585

    assert classified["config"][0]["line_number"] == 141