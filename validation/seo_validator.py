from models.article import GeneratedArticle
from models.validation import ValidationReport, ValidationCheck
from config import settings
import logging
import re

logger = logging.getLogger(__name__)


class SEOValidator:
    """Validator for checking articles against SEO best practices."""
    
    def __init__(self):
        """Initialize SEO validator with Scorer agent."""
        from agents.scorer_agent import ScorerAgent
        self.scorer_agent = ScorerAgent()
    
    def validate(self, article: GeneratedArticle) -> ValidationReport:
        """
        Validate article against SEO best practices and score quality.
        
        Args:
            article: GeneratedArticle to validate
            
        Returns:
            ValidationReport with all checks and quality score
        """
        logger.info(f"Validating article and scoring quality: {article.topic}")
        
        checks = []
        
        # Run all validation checks
        checks.append(self._check_word_count(article))
        checks.append(self._check_title_tag(article))
        checks.append(self._check_meta_description(article))
        checks.append(self._check_heading_structure(article))
        checks.append(self._check_primary_keyword_placement(article))
        checks.append(self._check_keyword_density(article))
        checks.append(self._check_internal_links(article))
        checks.append(self._check_external_references(article))
        checks.extend(self._check_content_quality(article))
        
        # Get detailed quality report from LLM
        quality_report = self.scorer_agent.score_article(article)
        llm_score = quality_report.get("overall_score", 0)
        
        # Categorize checks
        passed_checks = [c for c in checks if c.passed and c.severity != "warning"]
        failed_checks = [c for c in checks if not c.passed and c.severity == "error"]
        warnings = [c for c in checks if c.severity == "warning" or (not c.passed and c.severity != "error")]
        
        # Calculate combined quality score (average of rules and LLM)
        rules_score = self._calculate_quality_score(checks)
        quality_score = round((rules_score + llm_score) / 2, 1)
        
        # Determine if valid (no critical errors)
        is_valid = len(failed_checks) == 0
        
        # Create summary
        summary = self._create_summary(passed_checks, failed_checks, warnings, quality_score, quality_report)
        
        report = ValidationReport(
            passed_checks=passed_checks,
            failed_checks=failed_checks,
            warnings=warnings,
            quality_score=quality_score,
            quality_report=quality_report,
            is_valid=is_valid,
            summary=summary
        )
        
        logger.info(f"Validation complete: Score {quality_score}/100, Valid: {is_valid}")
        return report
    
    def _check_word_count(self, article: GeneratedArticle) -> ValidationCheck:
        """Check if word count is within acceptable range."""
        min_words = settings.default_min_word_count
        max_words = settings.default_max_word_count
        count = article.total_word_count
        
        passed = min_words <= count <= max_words
        severity = "error" if not passed else "info"
        
        return ValidationCheck(
            check_name="Word Count",
            passed=passed,
            message=f"Article has {count} words (target: {min_words}-{max_words})",
            severity=severity
        )
    
    def _check_title_tag(self, article: GeneratedArticle) -> ValidationCheck:
        """Check title tag length."""
        title_length = len(article.seo_metadata.title_tag)
        passed = 50 <= title_length <= 60
        severity = "warning" if not passed else "info"
        
        return ValidationCheck(
            check_name="Title Tag Length",
            passed=passed,
            message=f"Title tag is {title_length} characters (recommended: 50-60)",
            severity=severity
        )
    
    def _check_meta_description(self, article: GeneratedArticle) -> ValidationCheck:
        """Check meta description length."""
        desc_length = len(article.seo_metadata.meta_description)
        passed = 150 <= desc_length <= 160
        severity = "warning" if not passed else "info"
        
        return ValidationCheck(
            check_name="Meta Description Length",
            passed=passed,
            message=f"Meta description is {desc_length} characters (recommended: 150-160)",
            severity=severity
        )
    
    def _check_heading_structure(self, article: GeneratedArticle) -> ValidationCheck:
        """Check heading structure (1 H1, multiple H2s with H3s)."""
        h2_count = len([s for s in article.sections if s.level == 2])
        h3_count = len([s for s in article.sections if s.level == 3])
        
        passed = h2_count >= 5 and h3_count >= 10
        severity = "error" if not passed else "info"
        
        return ValidationCheck(
            check_name="Heading Structure",
            passed=passed,
            message=f"Article has {h2_count} H2 sections and {h3_count} H3 subsections (recommended: 5+ H2s, 10+ H3s)",
            severity=severity
        )
    
    def _check_primary_keyword_placement(self, article: GeneratedArticle) -> ValidationCheck:
        """Check if primary keyword appears in title and first 100 words."""
        keyword = article.seo_metadata.primary_keyword.lower()
        title = article.seo_metadata.title_tag.lower()
        intro_words = article.introduction.split()[:100]
        intro_text = " ".join(intro_words).lower()
        
        in_title = keyword in title
        in_intro = keyword in intro_text
        
        passed = in_title and in_intro
        severity = "error" if not passed else "info"
        
        message_parts = []
        if in_title:
            message_parts.append("in title")
        if in_intro:
            message_parts.append("in first 100 words")
        
        message = f"Primary keyword '{article.seo_metadata.primary_keyword}' appears {', '.join(message_parts) if message_parts else 'nowhere'}"
        
        return ValidationCheck(
            check_name="Primary Keyword Placement",
            passed=passed,
            message=message,
            severity=severity
        )
    
    def _check_keyword_density(self, article: GeneratedArticle) -> ValidationCheck:
        """Check keyword density is within acceptable range."""
        density = article.keyword_analysis.primary_keyword_density
        min_density = settings.min_keyword_density
        max_density = settings.max_keyword_density
        
        passed = min_density <= density <= max_density
        severity = "warning" if not passed else "info"
        
        return ValidationCheck(
            check_name="Keyword Density",
            passed=passed,
            message=f"Keyword density is {density}% (recommended: {min_density}-{max_density}%)",
            severity=severity
        )
    
    def _check_internal_links(self, article: GeneratedArticle) -> ValidationCheck:
        """Check number of internal links."""
        count = len(article.internal_links)
        min_links = settings.min_internal_links
        max_links = settings.max_internal_links
        
        passed = min_links <= count <= max_links
        severity = "warning" if not passed else "info"
        
        return ValidationCheck(
            check_name="Internal Links",
            passed=passed,
            message=f"Article has {count} internal link suggestions (recommended: {min_links}-{max_links})",
            severity=severity
        )
    
    def _check_external_references(self, article: GeneratedArticle) -> ValidationCheck:
        """Check number of external references."""
        count = len(article.external_references)
        min_refs = settings.min_external_links
        max_refs = settings.max_external_links
        
        passed = min_refs <= count <= max_refs
        severity = "warning" if not passed else "info"
        
        return ValidationCheck(
            check_name="External References",
            passed=passed,
            message=f"Article has {count} external reference suggestions (recommended: {min_refs}-{max_refs})",
            severity=severity
        )
    
    def _check_content_quality(self, article: GeneratedArticle) -> list[ValidationCheck]:
        """Check content quality metrics."""
        checks = []
        
        # Check for short sections
        short_sections = [s for s in article.sections if s.word_count < 150]
        passed = len(short_sections) == 0
        
        checks.append(ValidationCheck(
            check_name="Section Length",
            passed=passed,
            message=f"{len(short_sections)} sections are shorter than 150 words" if not passed else "All sections meet minimum length",
            severity="warning" if not passed else "info"
        ))
        
        # Check introduction length
        intro_words = len(article.introduction.split())
        intro_passed = 200 <= intro_words <= 250
        
        checks.append(ValidationCheck(
            check_name="Introduction Length",
            passed=intro_passed,
            message=f"Introduction is {intro_words} words (recommended: 200-250)",
            severity="warning" if not intro_passed else "info"
        ))
        
        return checks
    
    def _calculate_quality_score(self, checks: list[ValidationCheck]) -> float:
        """Calculate overall quality score (0-100)."""
        if not checks:
            return 0.0
        
        # Weight different check types
        weights = {
            "error": 10,  # Critical checks worth more
            "warning": 5,
            "info": 3
        }
        
        total_weight = sum(weights.get(c.severity, 3) for c in checks)
        earned_weight = sum(weights.get(c.severity, 3) for c in checks if c.passed)
        
        score = (earned_weight / total_weight * 100) if total_weight > 0 else 0
        return round(score, 1)
    
    def _create_summary(
        self,
        passed: list[ValidationCheck],
        failed: list[ValidationCheck],
        warnings: list[ValidationCheck],
        score: float,
        quality_report: dict = None
    ) -> str:
        """Create validation summary."""
        summary = f"Quality Score: {score}/100\n"
        summary += f"Passed: {len(passed)} checks\n"
        
        if failed:
            summary += f"Failed: {len(failed)} critical checks\n"
            for check in failed:
                summary += f"  - {check.check_name}: {check.message}\n"
        
        if warnings:
            summary += f"Warnings: {len(warnings)} checks\n"
            
        if quality_report:
            summary += f"\n--- AI Quality Assessment ---\n"
            summary += f"Readability: {quality_report.get('readability', {}).get('score')}/100 - {quality_report.get('readability', {}).get('feedback')}\n"
            summary += f"SEO Optimization: {quality_report.get('seo_optimization', {}).get('score')}/100 - {quality_report.get('seo_optimization', {}).get('feedback')}\n"
            summary += f"Factual Grounding: {quality_report.get('factual_grounding', {}).get('score')}/100 - {quality_report.get('factual_grounding', {}).get('feedback')}\n"
            summary += f"Engagement: {quality_report.get('engagement', {}).get('score')}/100 - {quality_report.get('engagement', {}).get('feedback')}\n"
        
        return summary
