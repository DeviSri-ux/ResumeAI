"""
Vercel Serverless WSGI Entrypoint for ResumeAI.
Exposes the Flask `app` instance cleanly for `@vercel/python` / Vercel zero-config Python runtime.
"""

import os
import sys

# Ensure project root is on sys.path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app import app  # noqa: E402,F401

