# llm_client.py — Unified LLM provider helper
#
# Auto-detects whichever API key / local model you have configured and wraps
# it in a common interface so all Stage 4 scripts work regardless of provider.
#
# Supported providers (in priority order), and the variable that switches each one on:
#   Claude  → ANTHROPIC_API_KEY   (https://platform.claude.com)
#   OpenAI  → OPENAI_API_KEY      (https://platform.openai.com)
#   Gemini  → GOOGLE_API_KEY      (https://aistudio.google.com)
#   Ollama  → OLLAMA_MODEL        (local, no key needed — https://ollama.com)
#
# Set it in your own terminal and start the script there:
#   PowerShell:      $env:ANTHROPIC_API_KEY="your-key-here"
#   Command Prompt:  set ANTHROPIC_API_KEY=your-key-here
#   Mac/Linux:       export ANTHROPIC_API_KEY="your-key-here"
#
# Usage:
#   from llm_client import get_client
#   provider, client = get_client()
#   response = client.chat(system="You are...", messages=[{"role": "user", "content": "..."}])
#
# chat() always returns a string. If the model sends no text (it declined, or the
# token limit was used up first), the string says so in square brackets.

import os


def get_client():
    """
    Auto-detect available API key and return (provider_name, client).
    Priority: Claude → OpenAI → Gemini → Ollama
    Returns ("none", None) if nothing is configured.
    """
    if os.environ.get("ANTHROPIC_API_KEY"):
        print("Provider: Claude (Anthropic)")
        return "claude", _ClaudeClient()
    elif os.environ.get("OPENAI_API_KEY"):
        print("Provider: OpenAI")
        return "openai", _OpenAIClient()
    elif os.environ.get("GOOGLE_API_KEY"):
        print("Provider: Gemini (Google)")
        return "gemini", _GeminiClient()
    elif os.environ.get("OLLAMA_MODEL"):
        model = os.environ["OLLAMA_MODEL"]
        print(f"Provider: Ollama (local) — model: {model}")
        return "ollama", _OllamaClient(model)
    else:
        print(
            "\nNo provider configured. Set ONE of these in your own terminal and start the script there:\n"
            "  ANTHROPIC_API_KEY   (Claude — cloud)\n"
            "  OPENAI_API_KEY      (OpenAI — cloud)\n"
            "  GOOGLE_API_KEY      (Gemini — cloud, free tier)\n"
            "  OLLAMA_MODEL        (Ollama — local, no key needed, e.g. huihui_ai/qwen3.5-abliterated:2B)\n"
            "\n"
            "How to set it, here for Claude:\n"
            "  PowerShell:      $env:ANTHROPIC_API_KEY=\"your-key-here\"\n"
            "  Command Prompt:  set ANTHROPIC_API_KEY=your-key-here\n"
            "  Mac/Linux:       export ANTHROPIC_API_KEY=\"your-key-here\"\n"
            "\n"
            "The Run button of the training site never passes a key on, so there you always see this message.\n"
        )
        return "none", None


# ── Provider implementations ───────────────────────────────────────────────────

def _text_or_reason(text, reason) -> str:
    """Return the reply, or a note in brackets that says why there is no text."""
    return text or f"[no text in the reply, stop reason: {reason}]"


class _ClaudeClient:
    """Anthropic Claude — claude-sonnet-4-6"""

    def __init__(self):
        try:
            import anthropic
        except ImportError:
            raise ImportError("Run: pip install anthropic")
        self._client = anthropic.Anthropic()
        self.model = "claude-sonnet-4-6"

    def chat(self, system: str, messages: list, max_tokens: int = 600) -> str:
        response = self._client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=system,
            messages=messages,
        )
        # The reply is a list of blocks, and it can be empty
        text = "".join(block.text for block in response.content if block.type == "text")
        return _text_or_reason(text, response.stop_reason)

    def stream(self, system: str, messages: list, max_tokens: int = 600):
        """Yield text chunks as they arrive."""
        with self._client.messages.stream(
            model=self.model,
            max_tokens=max_tokens,
            system=system,
            messages=messages,
        ) as s:
            for chunk in s.text_stream:
                yield chunk


class _OpenAIClient:
    """OpenAI — gpt-6-luna (fast and cheap; others: https://developers.openai.com/api/docs/models)

    max_completion_tokens counts the thinking that this model does before it answers. With the small
    limits of these lessons that could leave no answer, so reasoning_effort="none" switches it off.
    """

    def __init__(self):
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError("Run: pip install openai")
        self._client = OpenAI()
        self.model = "gpt-6-luna"

    def chat(self, system: str, messages: list, max_tokens: int = 600) -> str:
        full = [{"role": "developer", "content": system}] + messages
        response = self._client.chat.completions.create(
            model=self.model,
            messages=full,
            max_completion_tokens=max_tokens,
            reasoning_effort="none",
        )
        choice = response.choices[0]
        return _text_or_reason(choice.message.content or choice.message.refusal, choice.finish_reason)

    def stream(self, system: str, messages: list, max_tokens: int = 600):
        """Yield text chunks as they arrive."""
        full = [{"role": "developer", "content": system}] + messages
        stream = self._client.chat.completions.create(
            model=self.model,
            messages=full,
            max_completion_tokens=max_tokens,
            reasoning_effort="none",
            stream=True,
        )
        for chunk in stream:
            # The last chunk can arrive with no choices in it
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content


class _GeminiClient:
    """Google Gemini — gemini-3.5-flash-lite (has a free tier; others: https://aistudio.google.com/docs/models)

    max_output_tokens counts the thinking too. This model hardly thinks before it answers; a bigger
    one does, and then the small limits of these lessons could leave no answer.
    """

    def __init__(self):
        try:
            from google import genai
        except ImportError:
            raise ImportError("Run: pip install google-genai")
        self._client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])
        self.model = "gemini-3.5-flash-lite"

    def _build_prompt(self, system: str, messages: list) -> str:
        """Put the system prompt and the messages into one prompt string for Gemini."""
        parts = [system, ""]
        for msg in messages:
            role = "User" if msg["role"] == "user" else "Assistant"
            parts.append(f"{role}: {msg['content']}")
        parts.append("Assistant:")
        return "\n".join(parts)

    def chat(self, system: str, messages: list, max_tokens: int = 600) -> str:
        response = self._client.models.generate_content(
            model=self.model,
            contents=self._build_prompt(system, messages),
            config={"max_output_tokens": max_tokens},
        )
        # text is None when the limit left no room for an answer, or the prompt was blocked
        if response.candidates:
            reason = response.candidates[0].finish_reason
        else:
            reason = getattr(response.prompt_feedback, "block_reason", None)
        return _text_or_reason(response.text, reason)

    def stream(self, system: str, messages: list, max_tokens: int = 600):
        """Yield text chunks as they arrive."""
        response = self._client.models.generate_content_stream(
            model=self.model,
            contents=self._build_prompt(system, messages),
            config={"max_output_tokens": max_tokens},
        )
        for chunk in response:
            if chunk.text:
                yield chunk.text


class _OllamaClient:
    """Ollama — runs any model locally, no API key required.

    Install Ollama: https://ollama.com
    Pull a model:   ollama pull huihui_ai/qwen3.5-abliterated:2B
    Set env var:    OLLAMA_MODEL to huihui_ai/qwen3.5-abliterated:2B
    """

    def __init__(self, model: str):
        try:
            import ollama as _ollama
        except ImportError:
            raise ImportError("Run: pip install ollama")
        self._ollama = _ollama
        self.model = model

    def _build_messages(self, system: str, messages: list) -> list:
        return [{"role": "system", "content": system}] + messages

    def chat(self, system: str, messages: list, max_tokens: int = 600) -> str:
        response = self._ollama.chat(
            model=self.model,
            messages=self._build_messages(system, messages),
            options={"num_predict": max_tokens},
        )
        return _text_or_reason(response["message"]["content"], response.get("done_reason"))

    def stream(self, system: str, messages: list, max_tokens: int = 600):
        """Yield text chunks as they arrive."""
        for chunk in self._ollama.chat(
            model=self.model,
            messages=self._build_messages(system, messages),
            options={"num_predict": max_tokens},
            stream=True,
        ):
            content = chunk.get("message", {}).get("content", "")
            if content:
                yield content
