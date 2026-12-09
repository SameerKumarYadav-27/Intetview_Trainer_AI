"""
utils.py – Shared utilities for Interview Trainer AI.

Key exports:
  clean_ai_response(text)  – Full production-grade sanitizer for AI output.
  format_ai_response(text) – Alias kept for backward compatibility.
  build_system_prompt(tool_hint) – System prompt with Markdown + no-HTML instructions.
  build_aptitude_prompt(tool_hint) – Aptitude-specific prompt with math/accuracy guardrails.
"""

import re


# ──────────────────────────────────────────────────────────────────────────────
# Public: clean_ai_response
# ──────────────────────────────────────────────────────────────────────────────

def clean_ai_response(text: str) -> str:
    """
    Sanitize raw AI output for rendering with st.markdown().

    Rules applied in order:
    1. HTML entity decode (&amp; &lt; &gt; &quot; &#39; &nbsp;).
    2. Table-row-aware <br> handling:
       - Lines starting with '|': replace <br> variants with ' • ' to keep
         table cells on a single line (never \n inside a table cell).
       - All other lines: replace <br> variants with '\n'.
    3. Tab → 4 spaces.
    4. Strip residual structural HTML tags (<div>, <span>, <p>, etc.).
    5. LaTeX delimiter normalisation:
       - Convert [...] and \(...\) blocks containing LaTeX commands
         (\frac, \times, \text, \sqrt, \quad, \Rightarrow, \cdot, \sum, \int)
         into proper $...$ inline delimiters.
    6. Collapse 3+ consecutive blank lines → 2 blank lines.
    """
    if not text:
        return ""

    # 1 — HTML entities
    text = (
        text
        .replace("&amp;",  "&")
        .replace("&lt;",   "<")
        .replace("&gt;",   ">")
        .replace("&quot;", '"')
        .replace("&#39;",  "'")
        .replace("&nbsp;", " ")
    )

    # 2 — Table-aware <br> replacement
    _BR = re.compile(r"<br\s*/?>", re.IGNORECASE)
    processed_lines = []
    for line in text.split("\n"):
        stripped = line.lstrip()
        if stripped.startswith("|"):
            # inside a markdown table row → keep cell on one line
            line = _BR.sub(" • ", line)
        else:
            line = _BR.sub("\n", line)
        processed_lines.append(line)
    text = "\n".join(processed_lines)

    # 3 — Tabs → spaces
    text = text.replace("\t", "    ")

    # 4 — Strip stray HTML structural tags
    text = re.sub(
        r"</?(?:div|span|p|section|article|aside|header|footer|main|nav|ul|ol|li|strong|em|b|i)"
        r"(?:\s[^>]*)?>",
        "",
        text,
        flags=re.IGNORECASE,
    )

    # 5 — LaTeX delimiter normalisation
    _LATEX_CMDS = re.compile(
        r"\\(?:frac|times|text|sqrt|quad|Rightarrow|cdot|sum|int|le|ge|pm|alpha|beta|theta|pi|sigma)"
    )

    def _fix_latex_block(m: re.Match) -> str:
        inner = m.group(1)
        if _LATEX_CMDS.search(inner):
            return f"${inner}$"
        return m.group(0)

    # \[...\] block
    text = re.sub(r"\\\[(.+?)\\\]", _fix_latex_block, text, flags=re.DOTALL)
    # \(...\) block
    text = re.sub(r"\\\((.+?)\\\)", _fix_latex_block, text, flags=re.DOTALL)

    # 6 — Collapse excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


# Backward-compatible alias
format_ai_response = clean_ai_response


# ──────────────────────────────────────────────────────────────────────────────
# Prompt builders
# ──────────────────────────────────────────────────────────────────────────────

_MARKDOWN_RULES = (
    "Respond in clean Markdown only. "
    "Use ### for headings, **bold** for key terms, and bullet lists (- item) or numbered lists (1. item). "
    "Never output HTML tags such as <br>, <div>, <p>, or <span>. "
    "Use blank lines to separate paragraphs. "
    "For mathematical expressions use plain text or $...$ LaTeX inline delimiters."
)

_NO_SELF_CORRECTIONS = (
    "Verify all calculations silently before responding. "
    "NEVER include phrases like 'Wait', 'Oops', 'Actually', or any self-correction mid-answer."
)


def build_system_prompt(tool_hint: str) -> str:
    """
    Return a system-role message for general AI tools.
    Instructs the agent to use clean Markdown and avoid HTML.
    """
    return (
        f"You are an intelligent career preparation assistant. "
        f"Use the {tool_hint} capability to fulfil the user request. "
        f"{_MARKDOWN_RULES}"
    )


def build_aptitude_prompt(tool_hint: str) -> str:
    """
    Return a system-role message for aptitude/math-heavy tools.
    Adds silent-verification and no-self-correction guardrails.
    """
    return (
        f"You are an expert aptitude trainer. "
        f"Use the {tool_hint} capability to fulfil the user request. "
        f"{_MARKDOWN_RULES} "
        f"{_NO_SELF_CORRECTIONS}"
    )
