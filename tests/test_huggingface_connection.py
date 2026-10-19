import os
import sys
import time
import socket
import unittest
from pathlib import Path
from dotenv import load_dotenv
import requests
import urllib3.util.connection as urllib_conn

# Force IPv4 in urllib3 to avoid Windows IPv6 NAT64 handshake drops
try:
    urllib_conn.allowed_gai_family = lambda: socket.AF_INET
except Exception:
    pass

# Set up project root path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

# Load .env file
load_dotenv(dotenv_path=BASE_DIR / ".env", override=True)

from utils.logger import scrub_secrets


def run_huggingface_connectivity_check(model_name: str = "Qwen/Qwen2.5-Coder-32B-Instruct"):
    """
    Execute a single, isolated connectivity check to Hugging Face Inference Providers.
    Guarantees that the secret token is never logged, printed, or exposed.
    """
    raw_api_key = os.environ.get("HF_API_KEY", "").strip()

    if not raw_api_key:
        return {
            "success": False,
            "auth_succeeded": False,
            "model_responded": False,
            "status_code": None,
            "error_category": "MISSING_API_KEY",
            "message": "HF_API_KEY is not set or empty in .env environment.",
            "response_text": ""
        }

    # Safe masked representation for reporting
    masked_key = f"{raw_api_key[:3]}...{raw_api_key[-4:]}" if len(raw_api_key) > 7 else "[REDACTED]"
    print(f"[*] Testing Hugging Face Inference connectivity using key: {masked_key} (len={len(raw_api_key)})")
    print(f"[*] Target Model: {model_name}")

    headers = {
        "Authorization": f"Bearer {raw_api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": model_name,
        "messages": [
            {"role": "user", "content": "Respond with 'HUGGINGFACE_CONNECTION_SUCCESS' and nothing else."}
        ],
        "max_tokens": 20,
        "temperature": 0.1
    }

    # Unified Hugging Face Inference Providers Router
    endpoint = "https://router.huggingface.co/v1/chat/completions"

    start_time = time.time()
    try:
        resp = requests.post(endpoint, headers=headers, json=payload, timeout=25)
        elapsed = round(time.time() - start_time, 2)
        status_code = resp.status_code

        if status_code == 200:
            data = resp.json()
            raw_content = ""
            if isinstance(data, dict) and "choices" in data and len(data["choices"]) > 0:
                raw_content = data["choices"][0].get("message", {}).get("content", "").strip()
            elif isinstance(data, list) and len(data) > 0:
                raw_content = data[0].get("generated_text", "").strip() if isinstance(data[0], dict) else str(data[0])
            else:
                raw_content = str(data)[:200]

            clean_response = scrub_secrets(raw_content, raw_api_key)
            return {
                "success": True,
                "auth_succeeded": True,
                "model_responded": True,
                "model_name": model_name,
                "status_code": 200,
                "elapsed_seconds": elapsed,
                "error_category": None,
                "message": "Model responded successfully.",
                "response_text": clean_response
            }
        elif status_code in (401, 403):
            safe_err = scrub_secrets(resp.text[:300], raw_api_key)
            return {
                "success": False,
                "auth_succeeded": False,
                "model_responded": False,
                "model_name": model_name,
                "status_code": status_code,
                "elapsed_seconds": elapsed,
                "error_category": "AUTHENTICATION_FAILED",
                "message": f"HTTP {status_code} Unauthorized / Forbidden: {safe_err}",
                "response_text": ""
            }
        elif status_code == 429:
            safe_err = scrub_secrets(resp.text[:300], raw_api_key)
            return {
                "success": False,
                "auth_succeeded": True,
                "model_responded": False,
                "model_name": model_name,
                "status_code": 429,
                "elapsed_seconds": elapsed,
                "error_category": "RATE_LIMITED",
                "message": f"HTTP 429 Rate Limit Exceeded: {safe_err}",
                "response_text": ""
            }
        elif status_code == 503:
            safe_err = scrub_secrets(resp.text[:300], raw_api_key)
            return {
                "success": False,
                "auth_succeeded": True,
                "model_responded": False,
                "model_name": model_name,
                "status_code": 503,
                "elapsed_seconds": elapsed,
                "error_category": "MODEL_LOADING_OR_UNAVAILABLE",
                "message": f"HTTP 503 Service Unavailable: {safe_err}",
                "response_text": ""
            }
        else:
            safe_err = scrub_secrets(resp.text[:300], raw_api_key)
            return {
                "success": False,
                "auth_succeeded": status_code not in (401, 403),
                "model_responded": False,
                "model_name": model_name,
                "status_code": status_code,
                "elapsed_seconds": elapsed,
                "error_category": f"HTTP_{status_code}",
                "message": f"HTTP {status_code}: {safe_err}",
                "response_text": ""
            }

    except requests.Timeout:
        return {
            "success": False,
            "auth_succeeded": None,
            "model_responded": False,
            "model_name": model_name,
            "status_code": None,
            "error_category": "TIMEOUT",
            "message": "Request timed out after 25s.",
            "response_text": ""
        }
    except Exception as e:
        safe_err = scrub_secrets(str(e), raw_api_key)
        return {
            "success": False,
            "auth_succeeded": None,
            "model_responded": False,
            "model_name": model_name,
            "status_code": None,
            "error_category": "NETWORK_EXCEPTION",
            "message": f"Network exception: {safe_err}",
            "response_text": ""
        }


class HuggingFaceConnectionTest(unittest.TestCase):
    """
    Test suite for Hugging Face connectivity.
    Default execution skips live network calls unless explicitly enabled
    (RUN_LIVE_HF_TEST=1) to preserve the zero external network call invariant.
    """

    def test_hf_api_key_configured_in_environment(self):
        """Verify HF_API_KEY exists in .env and is structurally valid."""
        raw_key = os.environ.get("HF_API_KEY", "").strip()
        self.assertTrue(bool(raw_key), "HF_API_KEY must be defined in .env")
        self.assertTrue(raw_key.startswith("hf_"), "HF_API_KEY must start with 'hf_'")
        self.assertGreater(len(raw_key), 20, "HF_API_KEY length appears abnormally short")

    @unittest.skipUnless(
        os.environ.get("RUN_LIVE_HF_TEST") == "1",
        "Skipping live Hugging Face API call during default regression test runs."
    )
    def test_live_huggingface_inference_call(self):
        """Optional live test run only when RUN_LIVE_HF_TEST=1."""
        res = run_huggingface_connectivity_check()
        self.assertTrue(res["auth_succeeded"], f"Auth failed: {res['message']}")
        self.assertTrue(res["model_responded"], f"Model did not respond: {res['message']}")


if __name__ == "__main__":
    print("=" * 60)
    print("HUGGING FACE INFERENCE CONNECTIVITY TEST (ISOLATED)")
    print("=" * 60)
    result = run_huggingface_connectivity_check()
    print("-" * 60)
    print(f"AUTHENTICATION SUCCEEDED : {result['auth_succeeded']}")
    print(f"MODEL RESPONDED          : {result['model_responded']}")
    print(f"REQUEST SUCCESS          : {result['success']}")
    print(f"MODEL USED               : {result.get('model_name')}")
    print(f"HTTP STATUS CODE         : {result['status_code']}")
    if result.get("elapsed_seconds"):
        print(f"LATENCY                  : {result['elapsed_seconds']}s")
    if result.get("error_category"):
        print(f"ERROR CATEGORY           : {result['error_category']}")
        print(f"ERROR DETAILS            : {result['message']}")
    if result.get("response_text"):
        print(f"MODEL RESPONSE           : {result['response_text']}")
    print("=" * 60)
