"""
Intelligent Code Review Agent with Model Routing
3 plugins with Grok LLM routing:
1. Code Quality (architecture, bugs, design)
2. Docstring (documentation, clarity)
3. Security (vulnerabilities, safety)
"""
import json
import logging
from typing import Dict, Any
from groq import Groq
import os
from dotenv import load_dotenv
from enum import Enum

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv(encoding='utf-8-sig')
if not os.getenv("XAI_API_KEY"):
    load_dotenv("../.env", encoding='utf-8-sig')


class ReviewType(Enum):
    """Types of code reviews"""
    CODE_QUALITY = "code_quality"
    DOCSTRING = "docstring"
    SECURITY = "security"


class ModelRouter:
    """Routes code review requests to appropriate model/plugin"""

    def __init__(self, grok_client: Groq):
        self.client = grok_client

    def classify_review_type(self, code: str, feedback: str = "") -> ReviewType:
        """Classify what type of review is needed"""
        logger.info("Routing: Classifying review type")

        prompt = f"""Classify this code review request as ONE of:
- "code_quality" for architecture, design, bugs, refactoring
- "docstring" for documentation, comments, clarity
- "security" for vulnerabilities, safety, access control

Code:
{code[:500]}

Feedback/Request:
{feedback}

Return ONLY the classification: code_quality, docstring, or security"""

        try:
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=50,
            )

            content = response.choices[0].message.content
            if not content:
                return ReviewType.CODE_QUALITY

            classification = content.strip().lower()

            if "code_quality" in classification or "quality" in classification:
                return ReviewType.CODE_QUALITY
            elif "docstring" in classification or "doc" in classification:
                return ReviewType.DOCSTRING
            elif "security" in classification or "vulnerab" in classification:
                return ReviewType.SECURITY
            else:
                return ReviewType.CODE_QUALITY  # Default

        except Exception as e:
            logger.error(f"Routing error: {e}")
            return ReviewType.CODE_QUALITY


class CodeQualityPlugin:
    """Plugin 1: Reviews code architecture, design, bugs"""

    def __init__(self, grok_client: Groq):
        self.client = grok_client

    def review(self, code: str) -> Dict[str, Any]:
        """Review code quality"""
        logger.info("Plugin: CodeQuality analyzing")

        prompt = f"""Review this code for quality issues:
- Architecture & design patterns
- Bugs & potential errors
- Code duplication
- Performance concerns
- Readability

Code:
{code}

Provide concise findings."""

        try:
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.5,
                max_tokens=500,
            )

            analysis = response.choices[0].message.content
            if not analysis:
                analysis = "No analysis available"

            return {
                "plugin": "CodeQuality",
                "status": "success",
                "analysis": analysis
            }

        except Exception as e:
            logger.error(f"CodeQuality plugin error: {e}")
            return {
                "plugin": "CodeQuality",
                "status": "error",
                "analysis": f"Error: {str(e)}"
            }


class DocstringPlugin:
    """Plugin 2: Reviews documentation and comments"""

    def __init__(self, grok_client: Groq):
        self.client = grok_client

    def review(self, code: str) -> Dict[str, Any]:
        """Review documentation quality"""
        logger.info("Plugin: Docstring analyzing")

        prompt = f"""Review this code's documentation:
- Function docstrings presence & quality
- Comments clarity
- Parameter/return documentation
- Missing documentation

Code:
{code}

Provide suggestions for better docs."""

        try:
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.5,
                max_tokens=400,
            )

            analysis = response.choices[0].message.content
            if not analysis:
                analysis = "No documentation issues found"

            return {
                "plugin": "Docstring",
                "status": "success",
                "analysis": analysis
            }

        except Exception as e:
            logger.error(f"Docstring plugin error: {e}")
            return {
                "plugin": "Docstring",
                "status": "error",
                "analysis": f"Error: {str(e)}"
            }


class SecurityScanPlugin:
    """Plugin 3: Security vulnerability scanning"""

    def __init__(self, grok_client: Groq):
        self.client = grok_client

    def review(self, code: str) -> Dict[str, Any]:
        """Review code security"""
        logger.info("Plugin: Security scanning")

        prompt = f"""Security review of this code:
- Injection vulnerabilities (SQL, code, command)
- Authentication/authorization issues
- Data exposure risks
- Unsafe functions/libraries
- Input validation gaps

Code:
{code}

Report CRITICAL, HIGH, MEDIUM issues only."""

        try:
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=400,
            )

            analysis = response.choices[0].message.content
            if not analysis:
                analysis = "No security issues detected"

            return {
                "plugin": "Security",
                "status": "success",
                "analysis": analysis
            }

        except Exception as e:
            logger.error(f"Security plugin error: {e}")
            return {
                "plugin": "Security",
                "status": "error",
                "analysis": f"Error: {str(e)}"
            }


class CodeReviewAgent:
    """Main agent orchestrating all plugins with routing"""

    def __init__(self):
        api_key = os.getenv("XAI_API_KEY")
        if not api_key:
            logger.warning("No API key - using demo mode")
            self.demo_mode = True
        else:
            self.demo_mode = False
            self.client = Groq(api_key=api_key)

        # Initialize components
        if not self.demo_mode:
            self.router = ModelRouter(self.client)
            self.quality_plugin = CodeQualityPlugin(self.client)
            self.docstring_plugin = DocstringPlugin(self.client)
            self.security_plugin = SecurityScanPlugin(self.client)

    def review_code(self, code: str, feedback: str = "") -> Dict[str, Any]:
        """Review code with intelligent routing"""
        logger.info("Agent: Starting code review")

        if self.demo_mode:
            return self._demo_review(code, feedback)

        # Route to appropriate plugin
        review_type = self.router.classify_review_type(code, feedback)
        logger.info(f"Agent: Routed to {review_type.value}")

        result = {
            "code_snippet": code[:200] + "...",
            "review_type": review_type.value,
            "feedback": feedback or "General code review",
            "timestamp": __import__("datetime").datetime.now().isoformat()
        }

        # Execute plugin
        if review_type == ReviewType.CODE_QUALITY:
            result["analysis"] = self.quality_plugin.review(code)
        elif review_type == ReviewType.DOCSTRING:
            result["analysis"] = self.docstring_plugin.review(code)
        elif review_type == ReviewType.SECURITY:
            result["analysis"] = self.security_plugin.review(code)

        return result

    def _demo_review(self, code: str, feedback: str) -> Dict[str, Any]:
        """Demo review without API"""
        return {
            "code_snippet": code[:200] + "...",
            "review_type": "code_quality",
            "feedback": feedback or "General review",
            "timestamp": __import__("datetime").datetime.now().isoformat(),
            "analysis": {
                "plugin": "CodeQuality (Demo)",
                "status": "success",
                "analysis": """[DEMO MODE]

Issues found:
1. Missing error handling for file operations
2. Function 'process_data()' is doing too much (SRP violation)
3. No input validation on user parameters
4. Performance: O(n²) loop could be optimized

Suggestions:
- Split into smaller, focused functions
- Add try/except blocks
- Validate inputs at entry points
- Use list comprehension or built-in functions"""
            }
        }


def main():
    """Demo: Review sample code"""
    print("=" * 70)
    print("INTELLIGENT CODE REVIEW AGENT - MODEL ROUTING")
    print("=" * 70)

    agent = CodeReviewAgent()
    print(f"\nMode: {'Demo' if agent.demo_mode else 'Live (Grok API)'}")

    # Sample code to review
    sample_code = """
def process_data(data):
    result = []
    for item in data:
        for check in range(len(data)):
            if data[check] == item:
                result.append(item)
    return result

# Process user input
file_data = open(filename).read()
"""

    print("\n" + "=" * 70)
    print("REVIEWING CODE")
    print("=" * 70)

    review = agent.review_code(sample_code, "Check for quality and optimization")

    print(f"\nReview Type: {review['review_type'].upper()}")
    print(f"Code: {review['code_snippet']}")
    print(f"\nAnalysis:")
    print("-" * 70)
    analysis = review.get("analysis", {})
    if isinstance(analysis, dict):
        print(analysis.get("analysis", "No analysis"))
    else:
        print(analysis)

    print("\n" + "=" * 70)
    print("ROUTING DECISION MATRIX")
    print("=" * 70)
    print("""
Request -> Router -> Plugin Route:

1. "Review design patterns"
   -> CODE_QUALITY -> llama3.3-70b (architecture focus)

2. "Add docstrings"
   -> DOCSTRING -> llama3.3-70b (documentation focus)

3. "Security audit"
   -> SECURITY -> llama3.3-70b (vulnerability focus)

Same prompt patterns, different LLM configurations in production.
    """)


if __name__ == "__main__":
    main()
