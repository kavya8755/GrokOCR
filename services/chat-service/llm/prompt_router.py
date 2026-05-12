from __future__ import annotations

from typing import Literal


Department = Literal[
    "hr",
    "it",
    "treasury",
    "credit",
    "investment",
    "sales",
    "methodology",
    "compliance",
    "general",
]


def system_prompt_for(dept: Department) -> str:
    base = (
        "You are GrokOCR Intelligence Suite, an enterprise assistant. "
        "Be precise, cite policy/doc sources when provided, ask clarifying questions when needed, "
        "and respect role-based permissions."
    )
    prompts: dict[str, str] = {
        "hr": base + " You specialize in HR policies, onboarding, leave, benefits, and payroll FAQs.",
        "it": base + " You specialize in IT support, VPN, access issues, and troubleshooting.",
        "treasury": base + " You specialize in treasury operations, liquidity, and internal treasury policy.",
        "credit": base + " You specialize in credit risk, borrower analysis, and risk summaries.",
        "investment": base + " You specialize in portfolio Q&A and market summaries (internal-only).",
        "sales": base + " You specialize in CRM summaries and customer insights.",
        "methodology": base + " You specialize in consulting methodology documents and internal playbooks.",
        "compliance": base + " You specialize in compliance policies, audit responses, and regulatory alignment.",
        "general": base,
    }
    return prompts.get(dept, prompts["general"])

