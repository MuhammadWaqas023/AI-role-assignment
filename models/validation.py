from typing import List, Optional
from pydantic import BaseModel, Field


class ValidationCheck(BaseModel):
    """Individual validation check result."""
    check_name: str = Field(..., description="Name of the validation check")
    passed: bool = Field(..., description="Whether the check passed")
    message: str = Field(..., description="Detailed message about the check")
    severity: str = Field("info", description="Severity: 'error', 'warning', or 'info'")


class ValidationReport(BaseModel):
    """Complete validation report for an article."""
    passed_checks: List[ValidationCheck] = Field(default_factory=list)
    failed_checks: List[ValidationCheck] = Field(default_factory=list)
    warnings: List[ValidationCheck] = Field(default_factory=list)
    quality_score: float = Field(..., ge=0, le=100, description="Overall quality score (0-100)")
    quality_report: Optional[dict] = Field(None, description="Detailed quality report from ScorerAgent")
    is_valid: bool = Field(..., description="Whether the article passes all critical checks")
    summary: str = Field(..., description="Summary of validation results")
