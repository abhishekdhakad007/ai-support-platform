"""LLM provider abstractions.

Future modules:

* ``providers/anthropic.py`` — Anthropic Messages API client.
* ``providers/openai.py``    — OpenAI-compatible client.
* ``router.py``              — model selection and fallback logic.

Provider clients are injected, never instantiated at module level, so they
can be mocked in tests and swapped at runtime.
"""
