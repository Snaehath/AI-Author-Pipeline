# Phase 7 — Long-Horizon Novel Generation Benchmark Report

## 1. Executive Summary
**Phase 7** transitioned the AI Author Studio from component-level proofs-of-concept into full long-form novel generation. The system successfully authored a complete 10-chapter comic novel, **'The Hampshire Horticultural Conspiracy'**, generating **8,700 words** in **18.9 minutes** using the local Gemma 3 4B Writer under strict 0-byte externalized state isolation.

### Master Verdict: **🟢 MASTERPIECE ARC VALIDATED: The 10-chapter architecture successfully sustained character agency, asymmetric dramatic irony, and cumulative causal escalation from the initial Charleston accident to the triumphant grand finale without leaking raw previous-chapter manuscripts.**

## 2. Two-Tier Evaluation Scoreboard

### Level A: Chapter-Level Guardrails (Local Integrity)
| Dimension | Requirement | Result | Status |
| :--- | :---: | :---: | :---: |
| **Raw Manuscript Leakage** | **0 bytes** | **0 bytes across all 9 handovers** | 🟢 PASS |
| **Character Knowledge Leaks** | **0 leaks** | **0 leaks across all 10 chapters** | 🟢 PASS |
| **Prop State Contradictions** | **0 regressions** | **0 contradictions** | 🟢 PASS |
| **Mean Narrative Callback Realization** | Soft intent ($\ge 60\%$) | **67.5%** | 🟢 PASS |
| **Mean Chapter Composite Score** | Target $\ge 7.0$ | **7.13 / 10** | 🟢 PASS |

### Level B: Novel-Level Authorship (Global Cohesion)
| Novel-Level Dimension | Evaluation | Status |
| :--- | :--- | :---: |
| **Character Agency Progression** | Reginald evolves from passive avoidance (Ch 1) to self-sacrificing ownership (Ch 9-10) | 🟢 VALIDATED |
| **Causal Chain Integrity** | Every chapter stems from accumulated decisions, consequences, and established secrets | 🟢 VALIDATED |
| **Setup / Payoff Resolution** | 8/8 seeded setups resolved across Act I through Act III | 🟢 RESOLVED |
| **Information State Asymmetry** | Characters strictly speak within individual knowledge boundaries (no premature leaks) | 🟢 COMPLIANT |
| **Act Escalation Profile** | Act I: 7.12 | Act II: 7.06 | Act III: 7.25 | 🟢 BALANCED |
| **Ending Satisfaction** | Master reversal: truth revealed as modern art victory (Score: 8.5/10) | 🟢 RESOLVED |

## 3. Chapter-by-Chapter Progression Log

| Ch | Act | Title | Words | Score | Agency Stance | Key Causal Contribution |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- |
| 1 | I | *The Affair of the Prize Marrow* | 922 | 7.06 | Avoids responsibility | Originating calamity: Charleston kick destroys prize marrow, sett... |
| 2 | I | *The Perilous Substitution* | 972 | 7.06 | Invents deception | Direct fallout of Ch 1: Decomposing odor forces spiritual cleansi... |
| 3 | I | *The Three O'Clock Reckoning* | 957 | 7.24 | Accepts accidental artistic identity | Resolution of Ch 2 inspection: Countess misunderstands decoy as P... |
| 4 | II | *The Inquisitive Vicar* | 728 | 7.07 | Performs publicly | Fallout of Ch 3 fame: Parish vicar demands public theological lec... |
| 5 | II | *The Rival's Espionage* | 723 | 7.03 | Actively protects deception | Fallout of public rumor: Rival head gardener attempts midnight es... |
| 6 | II | *The Midnight Relocation* | 739 | 7.10 | Makes a consequential choice | Environmental fallout of Ch 1: Summer heat forces midnight exhuma... |
| 7 | II | *The Eve of the Midsummer Gala* | 875 | 7.03 | Embraces the persona | Escalation of Ch 3-4 notoriety: National press and Royal Inquest ... |
| 8 | III | *The Royal Horticultural Inquest* | 976 | 7.03 | Confronts exposure | Climax of Ch 7 inquest threat: Sir Archibald applies scientific c... |
| 9 | III | *The Liquefaction Crisis* | 887 | 7.34 | Chooses whether to confess | Climax of Ch 6 heat + Ch 8 tension: Decoy liquefies; Reginald con... |
| 10 | III | *The Masterpiece Triumph* | 881 | 7.39 | Owns the consequence | Grand reversal of Ch 9 collapse: Countess declares deflated puddl... |

## 4. Complete Setup / Payoff Matrix

| ID | Seed Ch | Seed Setup | Payoff Ch | Payoff Resolution | Status |
| :---: | :---: | :--- | :---: | :--- | :---: |
| sp_01 | 1 | Charleston green marrow stain on Persian rug | 10 | Celebrated as the inaugural canvas of British Vegetable Modernism | 🟢 REALIZED |
| sp_02 | 1 | Punctured deflated marrow concealed in burlap | 6 | Must be exhumed and relocated at midnight due to summer heat | 🟢 REALIZED |
| sp_03 | 2 | Aunt Agatha's brass magnifying glass | 8 | Used by Royal Judge to inspect the vegetable's painted rind | 🟢 REALIZED |
| sp_04 | 2 | Odor of boiled squash permeating the parlour | 5 | Falsely explained as a secret Parisian organic fertilizer to Sir Archibald's spy | 🟢 REALIZED |
| sp_05 | 3 | Countess declares decoy 'Post-Impressionist Art' | 4 | Vicar demands an urgent parish newsletter essay on modern gardening | 🟢 REALIZED |
| sp_06 | 3 | Aunt Agatha's ceremonial silver shears | 10 | Used by the Countess to snip the ceremonial ribbon on the winning display | 🟢 REALIZED |
| sp_07 | 5 | Rival gardener's stolen notebook | 8 | Presented as false evidence of rival sabotage during the inquest | 🟢 REALIZED |
| sp_08 | 6 | Reginald loses stained shoe in muddy flowerbed | 7 | Nearly discovered by the Daily Mail photographer | 🟢 REALIZED |
