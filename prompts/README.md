# AI Prompt Architecture (Phase 2 Preparation)

This directory houses the prompt contracts and system blueprints designed for **Phase 2: LLM Analysis Engine Integration**.

## Strategy & Principles
1. **Zero Mock Hallucination**: Phase 1 does not execute or fabricate fake LLM responses.
2. **Deterministic Schema**: In Phase 2, LLM outputs must conform to structured JSON adhering to the 6 analytical domains:
   - Resume Overview & Executive Summary
   - Recruiter First-Pass Review
   - ATS Keyword Analysis & Gap Identification
   - Technical & Soft Skills Breakdown
   - Formatting & Structural Integrity
   - Prioritized Improvement Suggestions & Action Verbs
3. **Targeted Job Alignment**: The prompt architecture accepts both the extracted resume text and the optional job description to calculate relevance and ATS keyword density.

## File Manifest
- `analysis_system.txt`: Base system prompt blueprint with JSON output schema specifications for the analysis engine.
