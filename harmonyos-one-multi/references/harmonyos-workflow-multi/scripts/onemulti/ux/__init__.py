"""UX 规范检测域模块：UX 逻辑集中在独立模块 ux_sync，本包仅做转发。

pipeline_sync 与 reporting 通过 ``from .ux import ...`` 引用；实现全部在
``onemulti/ux_sync.py``，与共享模块解耦，避免上游合并覆盖 UX 代码。
"""
from ..ux_sync import (apply_ux_issue_patch, matrix_health_rows,
                       record_ux_evidence, sync_ux_issues, ux_evidence_screenshots,
                       ux_issue_models, ux_issue_unclosed, ux_repair_prompt,
                       validate_ux_issues)

__all__ = [
    "apply_ux_issue_patch",
    "matrix_health_rows",
    "record_ux_evidence",
    "sync_ux_issues",
    "ux_evidence_screenshots",
    "ux_issue_models",
    "ux_issue_unclosed",
    "ux_repair_prompt",
    "validate_ux_issues",
]
