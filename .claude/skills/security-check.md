---
name: security-check
description: Run a security review of a Streamlit + LLM API application and output a structured security report. Use this skill whenever the user asks to check security, audit the app for vulnerabilities, review API key handling, check for prompt injection risks, or wants a security report. Trigger on phrases like "セキュリティチェック", "security check", "脆弱性チェック", "APIキー漏洩", "セキュリティレポート", or any question about whether the app is secure.
---

# Security Check — Streamlit + LLM API Apps

Perform a thorough security review of the project and output a structured report.

## What to check

Work through the following categories. For each finding, note the file path and line number, the severity, and a concrete fix.

### 1. API Key & Secret Management
- Hardcoded API keys, tokens, or passwords anywhere in source files (including comments)
- Keys stored in `st.session_state` in a way that exposes them to the browser or logs
- `.env` file present but not listed in `.gitignore`
- `.env.example` committed with real secrets instead of placeholder values
- Keys logged to console or written to files

### 2. Prompt Injection
- User-supplied text inserted directly into prompt strings without any framing or separation
- No system-prompt boundary between instructions and user content (e.g., missing role separation)
- Prompts that echo back raw user input as trusted instructions
- Missing output validation — LLM response rendered as trusted HTML or executed as code

### 3. Streamlit-specific Risks
- `st.markdown(..., unsafe_allow_html=True)` with user-controlled content (XSS)
- `st.components.v1.html()` or `components.iframe()` with unvalidated input
- `st.session_state` values written by users being used as control flow without validation
- Query params (`st.query_params`) used without sanitization

### 4. Input Validation & Sanitization
- No length limits on text inputs before passing to LLM API (cost / DoS risk)
- File uploads accepted without type/size checks
- User input used in file paths, shell commands, or `eval()`

### 5. LLM API Usage
- No rate limiting or per-session request cap (unbounded cost exposure)
- API errors surfaced verbatim to users (may leak internal details)
- Streaming responses rendered without escaping
- Model name or system prompt controllable by the user

### 6. Dependency & Supply Chain
- Pinned vs. unpinned package versions in `requirements.txt`
- Known-vulnerable package versions (check against common CVEs you know)
- Use of unmaintained or suspicious packages

### 7. Data & Privacy
- PII (names, emails, etc.) from user input included in prompts sent to third-party APIs without notice
- Conversation history accumulated in `st.session_state` without a clear-data option
- Sensitive data written to disk (logs, temp files) without cleanup

## How to run the review

1. Read `app.py`, `prompts.py`, and any other `.py` files in the project.
2. Read `.gitignore`, `requirements.txt`, and `.env.example` if they exist.
3. Work through every category above systematically.
4. After gathering all findings, write the report (format below).

Do not stop after finding the first issue — check every category before writing the report.

## Report format

ALWAYS output the report using this exact structure:

---

# Security Report

**Project:** `<project name or working directory>`
**Date:** `<today's date>`
**Scope:** Streamlit + LLM API application

## Summary

| Severity | Count |
|----------|-------|
| Critical | N |
| High     | N |
| Medium   | N |
| Low      | N |
| Info     | N |

Overall risk level: **Critical / High / Medium / Low** (pick the highest severity found)

---

## Findings

### [SEVERITY] Finding title
**File:** `path/to/file.py:line`
**Category:** (e.g., API Key Management, Prompt Injection, …)

**Description:** What the problem is and why it matters.

**Evidence:**
```python
# the relevant code snippet
```

**Recommendation:** Concrete fix with example code if helpful.

---
(repeat for each finding, ordered Critical → High → Medium → Low → Info)

---

## What looks good

Short bullet list of security practices that are already in place.

## Next steps

Prioritized action list (fix Criticals first, then Highs, etc.).

---

## Severity definitions

Use these when classifying findings:

| Severity | Meaning |
|----------|---------|
| Critical | Direct secret exposure or RCE — fix before any deployment |
| High | Likely exploitable in production (XSS, prompt injection, unbound cost) |
| Medium | Exploitable under specific conditions or degrades security posture |
| Low | Defense-in-depth issue; low immediate risk |
| Info | Best-practice suggestion with no current exploit path |
