"""
Self-audit findings for OpenAgent's own architecture.

Extends AssessmentResult with meta-architectural insights.
"""

from typing import Optional, List
from pydantic import BaseModel, Field


class ArchitecturalInsight(BaseModel):
    """An insight about OpenAgent's own architecture."""
    
    category: str = Field(
        ...,
        description="'scalability', 'reliability', 'maintainability', 'extensibility'"
    )
    insight: str = Field(
        ...,
        description="Description of the architectural insight"
    )
    current_state: str = Field(
        ...,
        description="Current implementation approach"
    )
    improvement_opportunity: str = Field(
        ...,
        description="How this could be improved"
    )
    v03_feature: Optional[str] = Field(
        None,
        description="Suggested v0.3 feature to address this"
    )


class FrameworkMetric(BaseModel):
    """A metric about OpenAgent's framework health."""
    
    metric_name: str = Field(
        ...,
        description="Name of the metric (e.g., 'Agent Coverage', 'Test Floor')"
    )
    current_value: str = Field(
        ...,
        description="Current value or status"
    )
    target_value: str = Field(
        ...,
        description="Target value for v0.3"
    )
    status: str = Field(
        default="tracking",
        description="'green', 'yellow', 'red', or 'tracking'"
    )


class SelfAuditResult(BaseModel):
    """Self-audit result for OpenAgent's own architecture."""
    
    # Metadata
    self_audit_id: str = Field(
        ...,
        description="Unique ID for this self-audit"
    )
    framework_version: str = Field(
        default="0.2-alpha",
        description="Version of OpenAgent being self-audited"
    )
    
    # Framework Health
    framework_health: str = Field(
        ...,
        description="Overall framework health: 'excellent', 'good', 'fair', 'poor'"
    )
    readiness_for_v03: str = Field(
        ...,
        description="'ready', 'in-progress', 'not-ready'"
    )
    
    # Findings
    architectural_insights: List[ArchitecturalInsight] = Field(
        default_factory=list,
        description="Insights about framework architecture"
    )
    framework_metrics: List[FrameworkMetric] = Field(
        default_factory=list,
        description="Key framework metrics and targets"
    )
    
    # v0.3 Planning
    v03_recommended_features: List[str] = Field(
        default_factory=list,
        description="Features recommended for v0.3 (in priority order)"
    )
    v03_estimated_timeline: str = Field(
        default="4-6 weeks",
        description="Estimated timeline for v0.3 completion"
    )
    
    # Executive Summary
    summary: str = Field(
        ...,
        description="Executive summary of self-audit findings"
    )
    strategic_recommendations: List[str] = Field(
        default_factory=list,
        description="High-level strategic recommendations"
    )
    
    # Blockers and Risks
    blockers: List[str] = Field(
        default_factory=list,
        description="Items blocking v0.3 planning"
    )
    risks: List[str] = Field(
        default_factory=list,
        description="Potential risks identified"
    )


def create_self_audit_result(
    self_audit_id: str,
    framework_health: str,
    readiness_for_v03: str,
    summary: str,
    architectural_insights: Optional[List[ArchitecturalInsight]] = None,
    framework_metrics: Optional[List[FrameworkMetric]] = None,
    v03_recommended_features: Optional[List[str]] = None,
    strategic_recommendations: Optional[List[str]] = None,
) -> SelfAuditResult:
    """
    Factory function to create a SelfAuditResult.
    """
    return SelfAuditResult(
        self_audit_id=self_audit_id,
        framework_health=framework_health,
        readiness_for_v03=readiness_for_v03,
        summary=summary,
        architectural_insights=architectural_insights or [],
        framework_metrics=framework_metrics or [],
        v03_recommended_features=v03_recommended_features or [],
        strategic_recommendations=strategic_recommendations or [],
    )
