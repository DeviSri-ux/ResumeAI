import os
import re
import time
import logging
import json
from typing import Dict, Any, Optional
import requests
from config import Config

# Force IPv4 in urllib3 to avoid Windows IPv6 NAT64 handshake drops
try:
    import socket
    import urllib3.util.connection as urllib_conn
    urllib_conn.allowed_gai_family = lambda: socket.AF_INET
except Exception:
    pass

from utils.logger import scrub_secrets

logger = logging.getLogger(__name__)


def _extract_retry_after(response: Any) -> Optional[float]:
    """
    Deterministically extract retry delay in seconds from response headers or body.
    Supports:
      1. HTTP header 'Retry-After' (integer or float seconds)
      2. JSON payload with 'estimated_time' (or error.estimated_time)
      3. Textual pattern like 'try again in X.Xs'
    Returns bounded delay in seconds (capped at 20.0s), or None.
    Never raises exceptions.
    """
    if response is None:
        return None

    raw_val = None

    # 1. HTTP Header inspection (case-insensitive in requests Response)
    try:
        headers = getattr(response, 'headers', None)
        if headers is not None:
            hdr_val = headers.get('Retry-After')
            if hdr_val is None:
                hdr_val = headers.get('retry-after')
            if hdr_val is not None:
                hdr_str = str(hdr_val).strip()
                try:
                    val = float(hdr_str)
                    if val > 0:
                        raw_val = val
                except (ValueError, TypeError):
                    pass
    except Exception:
        pass

    # 2. JSON Response Body inspection
    if raw_val is None:
        try:
            if hasattr(response, 'json'):
                data = response.json()
                if isinstance(data, dict):
                    cand = data.get('estimated_time')
                    if cand is None and isinstance(data.get('error'), dict):
                        cand = data['error'].get('estimated_time')
                    if cand is not None:
                        val = float(cand)
                        if val > 0:
                            raw_val = val
        except Exception:
            pass

    # 3. Textual fallback inspection
    if raw_val is None:
        try:
            text = getattr(response, 'text', '') or str(response)
            m = re.search(r'try again in\s+([0-9.]+)\s*s?', str(text), re.IGNORECASE)
            if m:
                val = float(m.group(1))
                if val > 0:
                    raw_val = val
        except Exception:
            pass

    if raw_val is not None:
        return min(raw_val, 20.0)

    return None


class LLMClient:
    """
    Provider-agnostic LLM client abstraction supporting OpenAI-compatible,
    Gemini REST, and deterministic Mock providers with retry handling.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: Optional[int] = None,
        max_retries: Optional[int] = None
    ):
        self._explicit_provider = provider is not None
        self._explicit_api_key = api_key is not None
        self._explicit_model = model is not None
        self._explicit_base_url = base_url is not None
        self._explicit_timeout = timeout is not None
        self._explicit_max_retries = max_retries is not None

        raw_provider = (provider or getattr(Config, 'LLM_PROVIDER', 'huggingface')).lower()
        if raw_provider in ("huggingface", "hugging_face", "hf"):
            self.provider = "huggingface"
        elif raw_provider in ("openai", "gpt"):
            self.provider = "openai"
        elif raw_provider in ("gemini", "google"):
            self.provider = "gemini"
        elif raw_provider == "mock":
            self.provider = "mock"
        else:
            self.provider = raw_provider

        # Resolve credentials based on active provider
        if api_key is not None:
            self.api_key = api_key
        elif self.provider == "huggingface":
            hf_k = getattr(Config, 'HF_API_KEY', '') or os.environ.get('HF_API_KEY', '')
            if not hf_k:
                generic_k = getattr(Config, 'LLM_API_KEY', '') or os.environ.get('LLM_API_KEY', '')
                if generic_k and not generic_k.startswith('AQ.'):
                    hf_k = generic_k
            self.api_key = hf_k
        elif self.provider == "gemini":
            self.api_key = getattr(Config, 'GEMINI_API_KEY', '') or os.environ.get('GEMINI_API_KEY', '') or getattr(Config, 'LLM_API_KEY', '')
        elif self.provider == "openai":
            self.api_key = getattr(Config, 'OPENAI_API_KEY', '') or os.environ.get('OPENAI_API_KEY', '')
        elif self.provider == "mock":
            self.api_key = "mock"
        else:
            self.api_key = getattr(Config, 'LLM_API_KEY', '')

        # Resolve model based on active provider
        if model is not None:
            self.model = model
        elif self.provider == "huggingface":
            self.model = getattr(Config, 'HF_MODEL', 'Qwen/Qwen2.5-Coder-32B-Instruct') or getattr(Config, 'LLM_MODEL', 'Qwen/Qwen2.5-Coder-32B-Instruct')
        elif self.provider == "gemini":
            self.model = getattr(Config, 'GEMINI_MODEL', 'gemini-3-flash-preview') or getattr(Config, 'LLM_MODEL', 'gemini-3-flash-preview')
        elif self.provider == "openai":
            self.model = getattr(Config, 'OPENAI_MODEL', 'gpt-4o-mini') or os.environ.get('OPENAI_MODEL', 'gpt-4o-mini')
        elif self.provider == "mock":
            self.model = "mock-model"
        else:
            self.model = getattr(Config, 'LLM_MODEL', 'gpt-4o-mini')

        # Resolve base_url based on active provider
        if base_url is not None:
            self.base_url = base_url
        elif self.provider == "huggingface":
            self.base_url = getattr(Config, 'HF_BASE_URL', 'https://router.huggingface.co/v1')
        elif self.provider == "gemini":
            self.base_url = getattr(Config, 'GEMINI_BASE_URL', 'https://generativelanguage.googleapis.com/v1beta')
        elif self.provider == "openai":
            self.base_url = getattr(Config, 'OPENAI_BASE_URL', '') or os.environ.get('OPENAI_BASE_URL', '')
        elif self.provider == "mock":
            self.base_url = ""
        else:
            self.base_url = os.environ.get('LLM_BASE_URL', '')

        self.timeout = timeout or getattr(Config, 'LLM_TIMEOUT', 60)
        self.max_retries = max_retries if max_retries is not None else getattr(Config, 'LLM_MAX_RETRIES', 2)

    def _refresh_dynamic_config(self):
        """Re-read Config if parameters were not explicitly specified at construction time."""
        if not getattr(self, '_explicit_provider', False):
            raw_prov = getattr(Config, 'LLM_PROVIDER', 'huggingface').lower()
            if raw_prov in ("huggingface", "hf", "hugging_face"):
                self.provider = "huggingface"
            elif raw_prov in ("openai", "gpt"):
                self.provider = "openai"
            elif raw_prov in ("gemini", "google"):
                self.provider = "gemini"
            elif raw_prov == "mock":
                self.provider = "mock"
            else:
                self.provider = raw_prov
        if not getattr(self, '_explicit_api_key', False):
            if self.provider == "huggingface":
                hf_k = getattr(Config, 'HF_API_KEY', '') or os.environ.get('HF_API_KEY', '')
                if not hf_k:
                    generic_k = getattr(Config, 'LLM_API_KEY', '') or os.environ.get('LLM_API_KEY', '')
                    if generic_k and not generic_k.startswith('AQ.'):
                        hf_k = generic_k
                self.api_key = hf_k
            elif self.provider == "gemini":
                self.api_key = getattr(Config, 'GEMINI_API_KEY', '') or os.environ.get('GEMINI_API_KEY', '') or getattr(Config, 'LLM_API_KEY', '')
            elif self.provider == "openai":
                self.api_key = getattr(Config, 'OPENAI_API_KEY', '') or os.environ.get('OPENAI_API_KEY', '')
            elif self.provider == "mock":
                self.api_key = "mock"
            else:
                self.api_key = getattr(Config, 'LLM_API_KEY', '')
        if not getattr(self, '_explicit_model', False):
            if self.provider == "huggingface":
                self.model = getattr(Config, 'HF_MODEL', 'Qwen/Qwen2.5-Coder-32B-Instruct') or getattr(Config, 'LLM_MODEL', 'Qwen/Qwen2.5-Coder-32B-Instruct')
            elif self.provider == "gemini":
                self.model = getattr(Config, 'GEMINI_MODEL', 'gemini-3-flash-preview') or getattr(Config, 'LLM_MODEL', 'gemini-3-flash-preview')
            elif self.provider == "openai":
                self.model = getattr(Config, 'OPENAI_MODEL', 'gpt-4o-mini') or os.environ.get('OPENAI_MODEL', 'gpt-4o-mini')
            elif self.provider == "mock":
                self.model = "mock-model"
            else:
                self.model = getattr(Config, 'LLM_MODEL', 'gpt-4o-mini')
        if not getattr(self, '_explicit_base_url', False):
            if self.provider == "huggingface":
                self.base_url = getattr(Config, 'HF_BASE_URL', 'https://router.huggingface.co/v1')
            elif self.provider == "gemini":
                self.base_url = getattr(Config, 'GEMINI_BASE_URL', 'https://generativelanguage.googleapis.com/v1beta')
            elif self.provider == "openai":
                self.base_url = getattr(Config, 'OPENAI_BASE_URL', '') or os.environ.get('OPENAI_BASE_URL', '')
            elif self.provider == "mock":
                self.base_url = ""
            else:
                self.base_url = os.environ.get('LLM_BASE_URL', '')
        if not getattr(self, '_explicit_timeout', False):
            self.timeout = getattr(Config, 'LLM_TIMEOUT', 60)
        if not getattr(self, '_explicit_max_retries', False):
            self.max_retries = getattr(Config, 'LLM_MAX_RETRIES', 2)

    _extract_retry_after = staticmethod(_extract_retry_after)

    def _calculate_backoff(
        self,
        attempt: int,
        is_rate_limit: bool = False,
        retry_after: Optional[float] = None
    ) -> float:
        """
        Calculate bounded exponential backoff with jitter for retries.
        In test mode (Config.TESTING), returns 0.001 to keep tests fast and deterministic.
        For HTTP 429:
          - If retry_after is provided: min(20.0, retry_after) + jitter
          - If retry_after is None: min(20.0, 4.0 * (1.5 ** attempt) + jitter)
        For other errors (network/502/503/504):
          - min(10.0, 1.5 * (2 ** attempt)) + jitter
        """
        if getattr(Config, 'TESTING', False):
            return 0.001

        import random
        jitter = random.uniform(0.1, 0.5)

        if is_rate_limit:
            if retry_after is not None and retry_after > 0:
                return min(20.0, float(retry_after)) + jitter
            # Rate-limit fallback backoff
            base_delay = 4.0 * (1.5 ** attempt)
            return min(20.0, base_delay + jitter)

        base = 1.5
        ceiling = 10.0
        exp_delay = min(ceiling, base * (2 ** attempt))
        return exp_delay + jitter

    def is_configured(self) -> bool:
        """Check if provider has required credentials or is mock provider."""
        if self.provider == "mock":
            return True
        return bool(self.api_key and self.api_key.strip())

    def generate_structured_analysis(
        self,
        prompt: str,
        system_instruction: str = "",
        mock_response: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send prompt to configured LLM provider and return raw text response.
        
        Returns:
            {
                "success": bool,
                "raw_response": str,
                "error": Optional[str],
                "provider": str,
                "model": str
            }
        """
        # 1. Handle explicit mock_response or mock provider (testing & offline verification)
        self._refresh_dynamic_config()
        if mock_response is not None:
            logger.info("Using provided mock_response payload for analysis generation")
            return {
                "success": True,
                "raw_response": mock_response,
                "error": None,
                "provider": "mock",
                "model": self.model
            }
        if self.provider == "mock":
            logger.info("Using mock LLM provider for analysis generation")
            return {
                "success": False,
                "raw_response": "",
                "error": "Mock provider invoked without mock_response payload.",
                "provider": "mock",
                "model": self.model
            }

        # 2. Check API key presence
        if not self.is_configured():
            logger.info("LLM request bypassed: LLM_API_KEY is not configured.")
            return {
                "success": False,
                "raw_response": "",
                "error": "LLM_API_KEY is not configured in the application environment.",
                "provider": self.provider,
                "model": self.model
            }

        logger.info(f"Initiating LLM request [Provider: {self.provider}, Model: {self.model}, Timeout: {self.timeout}s]")

        # 3. Dispatch to appropriate provider with controlled retries
        last_error = None
        should_abort_retries = False

        for attempt in range(self.max_retries + 1):
            is_rate_limit = False
            extracted_retry_after = None
            try:
                if self.provider in ("openai", "openai_compatible", "huggingface"):
                    raw_text = self._call_openai_compatible(prompt, system_instruction)
                elif self.provider == "gemini":
                    raw_text = self._call_gemini_api(prompt, system_instruction)
                else:
                    return {
                        "success": False,
                        "raw_response": "",
                        "error": f"Unsupported LLM provider: '{self.provider}'.",
                        "provider": self.provider,
                        "model": self.model
                    }

                logger.info(f"LLM request succeeded (received {len(raw_text)} chars)")
                return {
                    "success": True,
                    "raw_response": raw_text,
                    "error": None,
                    "provider": self.provider,
                    "model": self.model
                }

            except requests.Timeout:
                last_error = f"LLM request timed out after {self.timeout}s (attempt {attempt + 1}/{self.max_retries + 1})"
                logger.warning(last_error)
            except requests.RequestException as re:
                resp_obj = getattr(re, 'response', None)
                status_code = getattr(resp_obj, 'status_code', None)
                if status_code in (401, 402, 403):
                    # Authentication / payment / credit exhaustion: retrying will only waste time and fail
                    auth_tag = " (Unauthorized)" if status_code == 401 else ""
                    last_error = f"LLM API HTTP {status_code} error{auth_tag}: Credentials invalid, payment required, or credits exhausted."
                    should_abort_retries = True
                    logger.warning(f"LLM request failed (attempt {attempt + 1}/{self.max_retries + 1}): {last_error}")
                    break
                elif status_code == 400:
                    last_error = "LLM API HTTP 400 error: Bad request payload."
                    should_abort_retries = True
                    logger.warning(f"LLM request failed (attempt {attempt + 1}/{self.max_retries + 1}): {last_error}")
                    break
                elif status_code == 429:
                    is_rate_limit = True
                    extracted_retry_after = self._extract_retry_after(resp_obj)
                    ra_msg = f" (Retry-After: {extracted_retry_after:.1f}s)" if extracted_retry_after is not None else ""
                    last_error = f"LLM API HTTP 429 error: Rate limit or quota exhausted.{ra_msg}"
                    logger.warning(f"LLM request failed (attempt {attempt + 1}/{self.max_retries + 1}): {last_error}")
                elif status_code == 503:
                    last_error = "LLM API HTTP 503 error: Model currently experiencing high demand or service temporarily unavailable."
                    logger.warning(f"LLM request failed (attempt {attempt + 1}/{self.max_retries + 1}): {last_error}")
                elif status_code == 502:
                    last_error = "LLM API HTTP 502 error: Bad gateway or upstream connection error."
                    logger.warning(f"LLM request failed (attempt {attempt + 1}/{self.max_retries + 1}): {last_error}")
                elif status_code == 504:
                    last_error = "LLM API HTTP 504 error: Gateway timeout from upstream provider."
                    logger.warning(f"LLM request failed (attempt {attempt + 1}/{self.max_retries + 1}): {last_error}")
                else:
                    raw_err = resp_obj.text[:200] if resp_obj is not None and hasattr(resp_obj, 'text') else str(re)
                    safe_err = scrub_secrets(raw_err, self.api_key)
                    last_error = f"LLM API HTTP {status_code} error: {safe_err}" if status_code else f"LLM API network error: {safe_err}"
                    logger.warning(f"LLM request failed (attempt {attempt + 1}/{self.max_retries + 1}): {last_error}")
            except Exception as e:
                safe_err = scrub_secrets(str(e), self.api_key)
                last_error = f"Unexpected error during LLM invocation: {safe_err}"
                logger.error(last_error)
                should_abort_retries = True
                break

            if should_abort_retries:
                break

            if attempt < self.max_retries:
                sleep_duration = self._calculate_backoff(
                    attempt=attempt,
                    is_rate_limit=is_rate_limit,
                    retry_after=extracted_retry_after
                )
                if sleep_duration > 0:
                    time.sleep(sleep_duration)

        # STRICT PROVIDER ISOLATION:
        # If provider is Hugging Face or OpenAI, NEVER fall back to Gemini.
        # Failures must directly return a controlled provider error,
        # preserving provider boundary and triggering deterministic Career Track fallback where applicable.
        if self.provider in ("huggingface", "openai"):
            clean_error = scrub_secrets(last_error or f"{self.provider.capitalize()} generation failed after retries.", self.api_key)
            return {
                "success": False,
                "raw_response": "",
                "error": clean_error,
                "provider": self.provider,
                "model": self.model
            }

        # Intelligent resilience fallback for Gemini when primary model experiences 429/503 (bounded to 1 attempt)
        if self.provider == "gemini" and not should_abort_retries:
            fallback_model = "gemini-3.8-flash" if self.model != "gemini-3.8-flash" else "gemini-3-flash-preview"
            logger.info(f"Attempting resilient single fallback to {fallback_model} due to primary model quota limits")
            try:
                raw_text = self._call_gemini_api(prompt, system_instruction, model_override=fallback_model)
                logger.info(f"Fallback to {fallback_model} succeeded (received {len(raw_text)} chars)")
                return {
                    "success": True,
                    "raw_response": raw_text,
                    "error": None,
                    "provider": self.provider,
                    "model": fallback_model
                }
            except Exception as fb_err:
                logger.warning(f"Fallback to {fallback_model} encountered: {scrub_secrets(str(fb_err), self.api_key)}")

        clean_error = scrub_secrets(last_error or "LLM generation failed after retries.", self.api_key)
        return {
            "success": False,
            "raw_response": "",
            "error": clean_error,
            "provider": self.provider,
            "model": self.model
        }

    def _call_openai_compatible(self, prompt: str, system_instruction: str) -> str:
        """Call standard OpenAI-compatible chat completions endpoint."""
        url = (self.base_url.rstrip('/') if self.base_url else "https://api.openai.com/v1") + "/chat/completions"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.2,
            "max_tokens": 2048
        }
        # Enable json_object response format for OpenAI and Hugging Face router endpoints
        if self.provider in ("openai", "openai_compatible", "huggingface"):
            payload["response_format"] = {"type": "json_object"}

        resp = requests.post(url, headers=headers, json=payload, timeout=self.timeout)
        resp.raise_for_status()
        
        data = resp.json()
        return data["choices"][0]["message"]["content"]

    def _call_gemini_api(self, prompt: str, system_instruction: str, model_override: Optional[str] = None) -> str:
        """Call Google Gemini REST API endpoint using secure header authentication."""
        active_model = model_override or self.model
        # Automatically upgrade deprecated 404 models to the current supported model
        if active_model in ("gemini-1.5-flash", "gemini-2.5-flash", "models/gemini-1.5-flash"):
            active_model = "gemini-3.8-flash"

        base = self.base_url.rstrip('/') if self.base_url else "https://generativelanguage.googleapis.com/v1beta"
        url = f"{base}/models/{active_model}:generateContent"
        
        contents = []
        if system_instruction:
            contents.append({
                "role": "user",
                "parts": [{"text": f"SYSTEM INSTRUCTIONS:\n{system_instruction}"}]
            })
            contents.append({
                "role": "model",
                "parts": [{"text": "Understood. I will strictly follow these instructions and output JSON only."}]
            })
            
        contents.append({
            "role": "user",
            "parts": [{"text": prompt}]
        })

        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": 0.2,
                "responseMimeType": "application/json"
            }
        }

        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self.api_key
        }
        resp = requests.post(url, headers=headers, json=payload, timeout=self.timeout)
        resp.raise_for_status()

        data = resp.json()
        candidates = data.get("candidates", [])
        if not candidates:
            raise ValueError("No candidates returned from Gemini API.")
            
        content = candidates[0].get("content", {})
        parts = content.get("parts", [])
        if not parts:
            raise ValueError("Empty candidate content from Gemini API.")
            
        text_parts = [p.get("text", "") for p in parts if p.get("text") and not p.get("thought")]
        if not text_parts:
            text_parts = [p.get("text", "") for p in parts if p.get("text")]
        if not text_parts:
            raise ValueError("No text part found in candidate content.")
            
        return "\n".join(text_parts)


# Default module-level client
default_llm_client = LLMClient()

def generate_structured_analysis(prompt: str, system_instruction: str = "", mock_response: Optional[str] = None) -> Dict[str, Any]:
    """Convenience helper using the default application LLMClient."""
    return default_llm_client.generate_structured_analysis(prompt, system_instruction, mock_response)
