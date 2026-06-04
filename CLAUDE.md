# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the app

```bash
streamlit run app.py
```

Opens at http://localhost:8501. The app requires a Gemini API key — set it in `.env` (copy `.env.example`) or enter it directly in the sidebar at runtime.

## Architecture

Two-file design: all UI and generation logic lives in `app.py`; all prompt templates live in `prompts.py`.

**`app.py` flow:**
1. `load_dotenv()` + page config at module level
2. `get_model()` — reads `st.session_state["api_key"]` or `GEMINI_API_KEY` env var, configures `genai`, returns a `GenerativeModel("gemini-1.5-flash")` instance (or `None` if no key)
3. `generate(prompt)` — calls `get_model()` then `model.generate_content(prompt)`, surfaces errors via `st.error`
4. Sidebar renders the tool radio selector and stores the chosen key (`"blog"`, `"email"`, `"summary"`, `"sns"`, `"proofread"`, `"title"`, `"translate"`) in `current_tool`
5. A flat `if/elif` chain renders the selected tool's UI and calls `generate()` on submit

**`prompts.py`:** One named constant per tool (`BLOG_PROMPT`, `EMAIL_REPLY_PROMPT`, etc.), each a Python format string. Placeholders match the keyword arguments passed from `app.py` via `.format(...)`.

## Adding a new tool

1. Add a prompt constant to `prompts.py` with `{placeholder}` variables.
2. Import it in `app.py`.
3. Add an entry to the `tools` dict in the sidebar (display label → slug key).
4. Add an `elif current_tool == "slug":` block with the form UI and a `generate()` call.
