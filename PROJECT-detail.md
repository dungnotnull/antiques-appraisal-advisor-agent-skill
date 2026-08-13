# PROJECT-detail.md — Antiques & Valuables Appraisal Research Advisor

## 1. Problem Statement

A skill supporting collectors, estate researchers, and appraisal students in researching and estimating the likely value and authenticity indicators of antiques and collectible valuables, grounded in established appraisal-methodology standards (USPAP-aligned) and art/antiques-market research. Explicitly disclaims that it does not replace a certified appraiser (ASA/ISA/AAA-accredited) or a formal written appraisal for insurance, sale, donation, or legal purposes.

## 2. Target Users

Describe the primary user personas for this skill (fill in based on real usage once built): e.g., students, professionals, hobbyists, or practitioners in the relevant domain.

## 3. Functional Specification

### 3.1 Core Capabilities

- Structure a provenance-research checklist (ownership history, chain of custody documentation)
- Structure a condition-assessment checklist appropriate to the object category
- Apply comparative sales-analysis methodology (comparable recent auction/market results)
- Explain the three standard valuation approaches (market/sales-comparison, cost, income) and which typically applies to which object type
- Explain maker's marks, hallmarks, and stylistic/period-dating research methodology
- Draft a structured research-summary report distinguishing 'estimated range' from a certified appraisal
- Flag when a certified appraiser, conservator, or authentication lab is required (e.g., for insurance, estate, or high-value sale purposes)

### 3.2 Key Methodologies & Frameworks Applied

- **Uniform Standards of Professional Appraisal Practice (USPAP) core principles**
- **Three valuation approaches: sales-comparison, cost, and income approach**
- **Provenance research and chain-of-custody documentation standards**
- **Connoisseurship-based stylistic/period attribution methodology**
- **Comparative auction-market-data analysis**

Each framework above should be operationalized as a concrete step, checklist, or template inside the skill's SKILL.md and reference files once this scaffold is turned into a runnable skill (see `DEVELOPMENT-TASK-BY-PHASES.md`).

### 3.3 Expected Input

Typical user requests this skill should handle (fill in with real example prompts during development and testing).

### 3.4 Expected Output Format

Define the structured output format(s) this skill should produce (e.g., structured report, checklist, scored recommendation, memo). Align with the methodologies above so outputs are consistent and auditable.

## 4. Out of Scope / Guardrails

- Always include the standing disclaimer for this domain (see CLAUDE.md).
- Never present output as a certified/professional determination (e.g., not a diagnosis, not a legal opinion, not a guaranteed forecast).
- Where the skill involves a named third party (e.g., a partner, a suspect, a specific person), do not produce a definitive judgment about that individual — stay at the level of general, population-based information and structured reasoning support.
- Flag explicitly when a licensed professional (doctor, lawyer, engineer, certified analyst, etc.) should be consulted.

## 5. Knowledge Base Dependency

This skill's reasoning quality depends on the research foundations catalogued in `SECOND-BRAIN-KNOWLEDGE-PAPER.md`. When building the actual skill (SKILL.md + references/), extract the operational principles from each paper into concrete reference files rather than leaving them as a flat reading list.

## 6. Success Criteria

- Output correctly applies the named methodologies rather than generic reasoning.
- Output is well-structured and consistent across repeated runs on similar inputs.
- Domain-appropriate guardrails/disclaimers are respected in every response.
- Test prompts (see `DEVELOPMENT-TASK-BY-PHASES.md`, Phase 5) produce outputs a subject-matter-competent reviewer would rate as sound.
