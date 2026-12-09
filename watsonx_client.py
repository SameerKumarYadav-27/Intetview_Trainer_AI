"""
watsonx_client.py – IBM watsonx Orchestrate integration layer.

Authentication flow:
  1. Exchange IBM Cloud API key for an IAM bearer token via
     https://iam.cloud.ibm.com/identity/token
  2. Send chat messages to the watsonx Orchestrate agent REST endpoint
     using that bearer token.

All endpoints and credentials are sourced from config.py which reads
exclusively from environment variables.

If credentials are not configured the client raises ConfigurationError
so callers can display a proper setup message rather than a failed API call.
"""

import json
import logging
import time
from typing import Any, Dict, List, Optional

import requests

from config import config
from utils import build_system_prompt, build_aptitude_prompt

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Custom exceptions
# ---------------------------------------------------------------------------


class ConfigurationError(Exception):
    """Raised when required credentials / configuration are missing."""


class AuthenticationError(Exception):
    """Raised when IAM token exchange fails."""


class OrchestrateAPIError(Exception):
    """Raised when the Orchestrate agent returns an unexpected response."""


# ---------------------------------------------------------------------------
# IAM token manager
# ---------------------------------------------------------------------------


class _IAMTokenManager:
    """Fetches and caches IBM Cloud IAM bearer tokens."""

    _EXPIRY_BUFFER_SECONDS = 300  # refresh 5 min before expiry

    def __init__(self, api_key: str, iam_url: str) -> None:
        self._api_key = api_key
        self._iam_url = iam_url
        self._token: Optional[str] = None
        self._expires_at: float = 0.0

    def get_token(self) -> str:
        if self._token and time.time() < self._expires_at:
            return self._token
        self._refresh()
        return self._token  # type: ignore[return-value]

    def _refresh(self) -> None:
        try:
            resp = requests.post(
                self._iam_url,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                data={
                    "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
                    "apikey": self._api_key,
                },
                timeout=20,
            )
            resp.raise_for_status()
        except requests.RequestException as exc:
            raise AuthenticationError(
                f"Failed to obtain IAM token: {exc}"
            ) from exc

        payload = resp.json()
        self._token = payload["access_token"]
        # expires_in is in seconds; default to 3600 if absent
        expires_in = payload.get("expires_in", 3600)
        self._expires_at = time.time() + expires_in - self._EXPIRY_BUFFER_SECONDS
        logger.debug("IAM token refreshed, valid for ~%d s", expires_in)


# ---------------------------------------------------------------------------
# Orchestrate agent client
# ---------------------------------------------------------------------------


class OrchestrateClient:
    """
    Thin wrapper around the watsonx Orchestrate agent chat REST API.

    Usage::

        client = OrchestrateClient()
        response = client.chat(
            tool_name="QUESTION GENERATOR",
            user_message="Generate 5 Python interview questions for senior level",
            conversation_history=[],
        )
    """

    def __init__(self) -> None:
        cfg = config.orchestrate
        if not cfg.is_configured:
            raise ConfigurationError(
                "watsonx Orchestrate is not fully configured. "
                "Please set WATSONX_ORCHESTRATE_API_KEY in your environment. "
                "See .env.example for all required variables."
            )
        self._cfg = cfg
        self._token_manager = _IAMTokenManager(
            api_key=cfg.api_key,  # type: ignore[arg-type]
            iam_url=cfg.iam_token_url,
        )

    # ------------------------------------------------------------------
    # Public methods
    # ------------------------------------------------------------------

    def chat(
        self,
        user_message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        tool_hint: Optional[str] = None,
        session_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Send a message to the Orchestrate agent and return parsed response.

        Parameters
        ----------
        user_message:
            The user's prompt / query string.
        conversation_history:
            Prior messages in [{"role": "user"|"assistant", "content": "..."}] format.
        tool_hint:
            Optional hint prepended to the system context (e.g. "Use QUESTION GENERATOR").
        session_id:
            Optional session identifier for multi-turn conversations.

        Returns
        -------
        dict with keys:
            - ``text``:    The assistant's reply text.
            - ``raw``:     The full parsed JSON response body.
            - ``session_id``: Echoed or new session ID.
        """
        token = self._token_manager.get_token()
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        messages: List[Dict[str, str]] = list(conversation_history or [])

        # Prepend system prompt — aptitude tools get extra math/guardrail instructions
        if tool_hint:
            _APTITUDE_TOOLS = {"APTITUDE TRAINER"}
            prompt_fn = build_aptitude_prompt if tool_hint in _APTITUDE_TOOLS else build_system_prompt
            messages.insert(0, {"role": "system", "content": prompt_fn(tool_hint)})

        messages.append({"role": "user", "content": user_message})

        payload: Dict[str, Any] = {
            "messages": messages,
            "stream": False,
        }

        endpoint = self._cfg.chat_endpoint
        logger.debug("POST %s  payload_len=%d", endpoint, len(json.dumps(payload)))

        try:
            resp = requests.post(
                endpoint,
                headers=headers,
                json=payload,
                timeout=120,  # generous timeout for AI generation
            )
            resp.raise_for_status()
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else "?"
            body = ""
            try:
                body = exc.response.text[:500] if exc.response is not None else ""
            except Exception:
                pass
            raise OrchestrateAPIError(
                f"Orchestrate API returned HTTP {status}: {body}"
            ) from exc
        except requests.RequestException as exc:
            raise OrchestrateAPIError(
                f"Network error communicating with Orchestrate: {exc}"
            ) from exc

        raw = resp.json()
        reply_text = self._extract_text(raw)
        new_session_id = raw.get("session_id", session_id)

        return {
            "text": reply_text,
            "raw": raw,
            "session_id": new_session_id,
        }

    # ------------------------------------------------------------------
    # Convenience wrappers for each AI tool
    # ------------------------------------------------------------------

    def generate_interview_questions(
        self, role: str, difficulty: str, num_questions: int = 10
    ) -> str:
        prompt = (
            f"Generate {num_questions} technical interview questions for the role of "
            f"{role} at {difficulty} difficulty. For each question provide: "
            "1) The question, 2) A model answer, 3) Key concepts tested. "
            "Format as numbered list."
        )
        result = self.chat(user_message=prompt, tool_hint="QUESTION GENERATOR")
        return result["text"]

    def generate_career_roadmap(
        self, career_goal: str, current_skills: str, timeline_weeks: int = 12
    ) -> str:
        prompt = (
            f"Create a personalised {timeline_weeks}-week learning roadmap for someone "
            f"aiming to become a {career_goal}. Their current skills are: {current_skills}. "
            "Include weekly topics, resources, and milestones."
        )
        result = self.chat(user_message=prompt, tool_hint="TRAINING ROADMAP GENERATOR")
        return result["text"]

    def generate_aptitude_questions(
        self, module: str, num_questions: int = 10, difficulty: str = "Medium"
    ) -> str:
        prompt = (
            f"Generate {num_questions} {difficulty} difficulty {module} aptitude questions. "
            "For each question include: the question, 4 options (A/B/C/D), the correct answer, "
            "and a step-by-step explanation."
        )
        result = self.chat(user_message=prompt, tool_hint="APTITUDE TRAINER")
        return result["text"]

    def evaluate_interview(
        self, questions_and_answers: str
    ) -> str:
        prompt = (
            "Evaluate the following interview questions and candidate answers. "
            "For each answer provide: 1) Score (0-10), 2) Strengths, 3) Weaknesses, "
            "4) An improved model answer. At the end give an overall score and summary.\n\n"
            + questions_and_answers
        )
        result = self.chat(user_message=prompt, tool_hint="INTERVIEW EVALUATOR")
        return result["text"]

    def build_resume_content(self, resume_data: str) -> str:
        prompt = (
            "Using the following personal, educational, and professional information, "
            "generate ATS-friendly professional resume content. "
            "Optimise bullet points, use action verbs, and highlight measurable impact.\n\n"
            + resume_data
        )
        result = self.chat(user_message=prompt, tool_hint="RESUME BUILDER")
        return result["text"]

    def analyze_resume(self, resume_text: str) -> str:
        prompt = (
            "Analyse the following resume for ATS compatibility. "
            "Provide: 1) ATS score (0-100), 2) Missing keywords/sections, "
            "3) Formatting issues, 4) Specific improvement recommendations, "
            "5) Strengths. Be detailed and actionable.\n\n"
            + resume_text[:6000]  # safety trim
        )
        result = self.chat(user_message=prompt, tool_hint="RESUME ANALYZER")
        return result["text"]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _extract_text(raw: Dict[str, Any]) -> str:
        """
        Extract assistant reply text from the response.

        Primary path: OpenAI-compatible choices array returned by
        POST /v1/orchestrate/{agent_id}/chat/completions
            response["choices"][0]["message"]["content"]

        Fallback paths handle any legacy or alternate response shapes.
        """
        # Primary: choices[0]["message"]["content"]
        choices = raw.get("choices")
        if choices and isinstance(choices, list) and choices:
            first = choices[0]
            message = first.get("message") or first.get("delta", {})
            if message:
                content = message.get("content", "")
                if isinstance(content, list):
                    # multi-part content blocks (e.g. tool-call responses)
                    parts = [
                        c.get("text", "") for c in content if isinstance(c, dict)
                    ]
                    return " ".join(parts).strip()
                return str(content).strip()

        # Fallback: nested output.choices
        output_choices = raw.get("output", {}).get("choices")
        if output_choices and isinstance(output_choices, list) and output_choices:
            message = output_choices[0].get("message", {})
            return str(message.get("content", "")).strip()

        # Fallback: direct top-level string fields
        for key in ("text", "output", "response", "reply"):
            if raw.get(key):
                return str(raw[key]).strip()

        # Fallback: watsonx.ai generation results array
        results = raw.get("results")
        if results and isinstance(results, list):
            return str(results[0].get("generated_text", "")).strip()

        # Last resort: dump the raw payload so callers see what came back
        return json.dumps(raw)


# ---------------------------------------------------------------------------
# Module-level convenience singleton (lazy initialisation)
# ---------------------------------------------------------------------------

_client_instance: Optional[OrchestrateClient] = None


def get_client() -> OrchestrateClient:
    """Return the singleton OrchestrateClient, raising ConfigurationError if not set up."""
    global _client_instance
    if _client_instance is None:
        _client_instance = OrchestrateClient()
    return _client_instance


def is_configured() -> bool:
    """Return True if Orchestrate credentials are present in the environment."""
    return config.orchestrate.is_configured
