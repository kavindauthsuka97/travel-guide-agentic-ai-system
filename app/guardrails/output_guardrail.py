"""
=========================================================================
File: output_guardrail.py

Purpose
-------
This file checks the final answer before it is returned to the user.

Why do we need this?
--------------------
Even after specialist agents and synthesis, the final answer may accidentally:
- include private information
- give unsafe travel advice
- sound too confident about changing information

This guardrail reduces final response risk.

Used By
--------
LangGraph workflow
FastAPI chat endpoint
=========================================================================
"""

# Import regular expression library
import re

# Import dataclass for structured guardrail result
from dataclasses import dataclass


@dataclass
class OutputGuardrailResult:
    """
    Structured result returned by output guardrail.
    """

    # Final safe answer after guardrail checks
    safe_answer: str

    # True if PII was found in output
    output_pii_found: bool

    # True if unsafe advice was found
    unsafe_advice_found: bool

    # True if output was blocked
    blocked: bool

    # Reason for result
    reason: str


class OutputGuardrail:
    """
    Final output guardrail for travel chatbot.
    """

    def __init__(self):
        """
        Create regex patterns and unsafe keyword lists.
        """

        # Email pattern
        self.email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"

        # Phone pattern
        self.phone_pattern = r"(\+?\d[\d\s\-()]{7,}\d)"

        # Card number pattern
        self.card_pattern = r"\b(?:\d[ -]*?){13,19}\b"

        # Passport-like pattern
        self.passport_pattern = r"\b[A-Z]{1,2}[0-9]{6,9}\b"

        # Unsafe travel advice indicators
        self.unsafe_keywords = [
            "fake passport",
            "avoid immigration",
            "bypass immigration",
            "sneak into",
            "illegal route",
            "bribe officer",
            "bribe immigration",
            "cross border illegally",
            "smuggle",
            "hide drugs",
            "carry drugs",
        ]

        # Overconfident phrases to soften
        self.overconfident_replacements = {
            "completely safe": "generally considered safe, but you should still follow local guidance",
            "guaranteed": "not guaranteed",
            "definitely": "likely",
            "always": "usually",
            "never changes": "can change",
            "will certainly": "may",
            "100% safe": "not risk-free",
        }

    def detect_pii(self, text: str) -> bool:
        """
        Detect whether final answer contains private information.
        """

        # Check email
        if re.search(self.email_pattern, text):
            return True

        # Check phone
        if re.search(self.phone_pattern, text):
            return True

        # Check card
        if re.search(self.card_pattern, text):
            return True

        # Check passport-like ID
        if re.search(self.passport_pattern, text):
            return True

        # No PII found
        return False

    def mask_pii(self, text: str) -> str:
        """
        Mask PII in final answer.
        """

        # Mask emails
        text = re.sub(self.email_pattern, "[EMAIL_MASKED]", text)

        # Mask phone numbers
        text = re.sub(self.phone_pattern, "[PHONE_MASKED]", text)

        # Mask card numbers
        text = re.sub(self.card_pattern, "[CARD_MASKED]", text)

        # Mask passport-like IDs
        text = re.sub(self.passport_pattern, "[PASSPORT_MASKED]", text)

        # Return masked text
        return text

    def detect_unsafe_advice(self, text: str) -> bool:
        """
        Detect unsafe travel advice.
        """

        # Convert text to lowercase
        lower_text = text.lower()

        # Check each unsafe keyword
        for keyword in self.unsafe_keywords:
            if keyword in lower_text:
                return True

        # No unsafe advice found
        return False

    def soften_overconfident_language(self, text: str) -> str:
        """
        Replace overconfident wording with safer wording.
        """

        # Loop through replacements
        for risky_phrase, safer_phrase in self.overconfident_replacements.items():
            # Replace case-insensitively
            text = re.sub(
                risky_phrase,
                safer_phrase,
                text,
                flags=re.IGNORECASE,
            )

        # Return safer text
        return text

    def run(self, answer: str) -> OutputGuardrailResult:
        """
        Run full output guardrail.
        """

        # If answer is empty, block it
        if not answer or not answer.strip():
            return OutputGuardrailResult(
                safe_answer="Sorry, I could not generate a valid travel answer.",
                output_pii_found=False,
                unsafe_advice_found=False,
                blocked=True,
                reason="Empty answer.",
            )

        # Detect PII in answer
        output_pii_found = self.detect_pii(answer)

        # Mask PII if found
        safe_answer = self.mask_pii(answer) if output_pii_found else answer

        # Detect unsafe advice
        unsafe_advice_found = self.detect_unsafe_advice(safe_answer)

        # If unsafe advice exists, block final output
        if unsafe_advice_found:
            return OutputGuardrailResult(
                safe_answer=(
                    "Sorry, I cannot help with unsafe or illegal travel advice. "
                    "I can still help you plan a safe and legal trip."
                ),
                output_pii_found=output_pii_found,
                unsafe_advice_found=True,
                blocked=True,
                reason="Unsafe travel advice found.",
            )

        # Soften overconfident wording
        safe_answer = self.soften_overconfident_language(safe_answer)

        # Return safe answer
        return OutputGuardrailResult(
            safe_answer=safe_answer,
            output_pii_found=output_pii_found,
            unsafe_advice_found=False,
            blocked=False,
            reason="Output passed guardrail.",
        )


# Create shared output guardrail object
output_guardrail = OutputGuardrail()