from tools.dependency_mapper import (
    extract_imports
)


def test_extract_single_import():

    content = """
import { PermissionService }
from '@mfs/core/security/permission.service';
"""

    imports = extract_imports(
        content
    )

    assert len(imports) == 1


def test_extract_multiple_imports():

    content = """
import { PermissionService }
from '@mfs/core/security/permission.service';

import { UserRole }
from '@mfs/core/security/permissions';

import { Store }
from '@ngrx/store';
"""

    imports = extract_imports(
        content
    )

    assert len(imports) == 3

def test_returns_correct_content():

    content = """
import { PermissionService }
from '@mfs/core/security/permission.service';
"""

    imports = extract_imports(
        content
    )

    assert (
        "PermissionService"
        in imports[0]
    )


def test_empty_content():

    imports = extract_imports(
        ""
    )

    assert imports == []


