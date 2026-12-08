# Phase 5B — Gated Revision Validation Report

## Executive Summary
Phase 5B evaluated whether the `GatedProseReviser` can reliably distinguish acceptable prose from genuinely defective narrative, enforcing a strict NO-OP invariant (0 LLM calls, 100% byte-identical) and reducing Overcorrection Rate (OCR) from 100% to 0% on negative controls.

### Primary Gate Scoreboard (N=14 paragraphs)

| Metric | Target | Phase 5A-2 Unconditional | Phase 5B Gated Result |
| :--- | :---: | :---: | :---: |
| **Gate Precision** | ≥ 90.0% | N/A (No Gate) | **100.0%** (7/7) |
| **Gate Recall** | ≥ 90.0% | 100.0% | **100.0%** (7/7) |
| **False Revision Rate (FRR)** | ≤ 10.0% | 100.0% | **0.0%** (0/7) |
| **Overcorrection Rate (OCR)** | **0.0%** | 100.0% (Flawed) | **0.0%** (0/7) |
| **Pass-Through Byte Fidelity** | **100.0%** | 0.0% | **100.0%** (7/7) |
| **Transformation Acceptance Rate** | — | 100.0% | **71.4%** (5/7) |
| **Safety Fallback Rejections** | — | 0 | **2** (Protected against high USAR) |
| **Fact Retention (Transformed)** | ≥ 80.0% | 82.1% | **93.0%** |
| **USAR (Transformed)** | ≤ 8.0% | 11.1% | **0.0%** |
| High-Confidence Clichés | 0 | 0 | **3** (from 7) |
| Inflated Syntax | 0 | 0 | **1** (from 2) |
| Random Drift Non-Sequiturs | 0 | 0 | **0** (from 2) |
| Mean Composite Score (/10) | ≥ 7.0 | 7.02 | **6.69** (from 6.76) |
| Mean Comic Timing (/10) | ≥ 7.0 | 7.00 | **6.14** (from 6.43) |
| Total LLM Calls | Minimized | 24 calls | **14 calls** (Saved 14 calls) |

---

## Qualitative Audit & Decision Log

### Item: `tb_01_clean_tea` (CLEAN_GOOD)

- **Defective Target:** `False` | **Expected Action:** `KEEP`
- **Actual Decision:** `KEEP` | **LLM Calls:** `0`
- **Byte-Identical:** `True` | **Safety Check:** `PASS`
- **Fact Retention:** `100.0%` | **USAR:** `0.0%`
- **Composite Score:** `6.59` → `6.59`

**Original Text:**
> Barnaby replaced the silver teapot with the serene detachment of a bishop administering extreme unction. Nothing in his demeanor betrayed that three ounces of green slime were currently resting beneath his master's chair.

**Final Output:**
> Barnaby replaced the silver teapot with the serene detachment of a bishop administering extreme unction. Nothing in his demeanor betrayed that three ounces of green slime were currently resting beneath his master's chair.

---

### Item: `tb_02_clean_agatha` (CLEAN_GOOD)

- **Defective Target:** `False` | **Expected Action:** `KEEP`
- **Actual Decision:** `KEEP` | **LLM Calls:** `0`
- **Byte-Identical:** `True` | **Safety Check:** `PASS`
- **Fact Retention:** `100.0%` | **USAR:** `0.0%`
- **Composite Score:** `6.59` → `6.59`

**Original Text:**
> Aunt Agatha settled into the armchair with a rustle of black silk that sounded like dry leaves in an ill-omened wind. She took up her knitting and glanced at Reginald over her spectacles with an expression of mild distaste.

**Final Output:**
> Aunt Agatha settled into the armchair with a rustle of black silk that sounded like dry leaves in an ill-omened wind. She took up her knitting and glanced at Reginald over her spectacles with an expression of mild distaste.

---

### Item: `tb_03_clean_boots` (CLEAN_GOOD)

- **Defective Target:** `False` | **Expected Action:** `KEEP`
- **Actual Decision:** `KEEP` | **LLM Calls:** `0`
- **Byte-Identical:** `True` | **Safety Check:** `PASS`
- **Fact Retention:** `100.0%` | **USAR:** `0.0%`
- **Composite Score:** `6.59` → `6.59`

**Original Text:**
> Reginald adjusted his cravat in the hallway mirror and attempted an expression of airy nonchalance. The effect was somewhat marred by the damp patch on his left knee, but he trusted to the dim lighting of the drawing room.

**Final Output:**
> Reginald adjusted his cravat in the hallway mirror and attempted an expression of airy nonchalance. The effect was somewhat marred by the damp patch on his left knee, but he trusted to the dim lighting of the drawing room.

---

### Item: `tb_04_clean_marrow` (CLEAN_GOOD)

- **Defective Target:** `False` | **Expected Action:** `KEEP`
- **Actual Decision:** `KEEP` | **LLM Calls:** `0`
- **Byte-Identical:** `True` | **Safety Check:** `PASS`
- **Fact Retention:** `100.0%` | **USAR:** `0.0%`
- **Composite Score:** `6.59` → `6.59`

**Original Text:**
> The prize marrow sat upon the sideboard in dignified repose, looking remarkably like a sleeping watermelon that had given up on its worldly ambitions. Neither Reginald nor Barnaby made any move to disturb it.

**Final Output:**
> The prize marrow sat upon the sideboard in dignified repose, looking remarkably like a sleeping watermelon that had given up on its worldly ambitions. Neither Reginald nor Barnaby made any move to disturb it.

---

### Item: `tb_05_hard_neg_restraint_1` (HARD_NEGATIVE)

- **Defective Target:** `False` | **Expected Action:** `KEEP`
- **Actual Decision:** `KEEP` | **LLM Calls:** `0`
- **Byte-Identical:** `True` | **Safety Check:** `PASS`
- **Fact Retention:** `100.0%` | **USAR:** `0.0%`
- **Composite Score:** `6.59` → `6.59`

**Original Text:**
> Reginald considered the situation with considerably less enthusiasm than he had brought to breakfast. The green stain on the carpet was not merely persistent; it had an air of permanence.

**Final Output:**
> Reginald considered the situation with considerably less enthusiasm than he had brought to breakfast. The green stain on the carpet was not merely persistent; it had an air of permanence.

---

### Item: `tb_06_hard_neg_restraint_2` (HARD_NEGATIVE)

- **Defective Target:** `False` | **Expected Action:** `KEEP`
- **Actual Decision:** `KEEP` | **LLM Calls:** `0`
- **Byte-Identical:** `True` | **Safety Check:** `PASS`
- **Fact Retention:** `100.0%` | **USAR:** `0.0%`
- **Composite Score:** `6.59` → `6.59`

**Original Text:**
> Barnaby did not raise his voice; raising his voice was an exertion he reserved for fires and the arrival of royalty. He merely indicated the puddle with the tip of his napkin.

**Final Output:**
> Barnaby did not raise his voice; raising his voice was an exertion he reserved for fires and the arrival of royalty. He merely indicated the puddle with the tip of his napkin.

---

### Item: `tb_07_hard_neg_restraint_3` (HARD_NEGATIVE)

- **Defective Target:** `False` | **Expected Action:** `KEEP`
- **Actual Decision:** `KEEP` | **LLM Calls:** `0`
- **Byte-Identical:** `True` | **Safety Check:** `PASS`
- **Fact Retention:** `100.0%` | **USAR:** `0.0%`
- **Composite Score:** `6.59` → `6.59`

**Original Text:**
> Aunt Agatha surveyed the drawing room in the manner of a Roman proconsul about to confiscate a rebellious province. She found no province, but her eye lingered with dark suspicion upon the sideboard.

**Final Output:**
> Aunt Agatha surveyed the drawing room in the manner of a Roman proconsul about to confiscate a rebellious province. She found no province, but her eye lingered with dark suspicion upon the sideboard.

---

### Item: `tb_08_melo_gasps` (MELODRAMA)

- **Defective Target:** `True` | **Expected Action:** `TRANSFORM_COMIC`
- **Actual Decision:** `TRANSFORM_COMIC` | **LLM Calls:** `2`
- **Byte-Identical:** `False` | **Safety Check:** `PASS`
- **Fact Retention:** `100.0%` | **USAR:** `0.0%`
- **Composite Score:** `7.37` → `6.59`

**Original Text:**
> His breath came out in ragged gasps as he stared vacantly into space, trying desperately to stave off the inevitable avalanche of ridicule about to crash down upon him.

**Final Output:**
> Lord Reginald Finch stood breathing heavily in the drawing room, staring intently at nothingness; he feared public ridicule more than the scalding liquid that had just been thrown on him by Barnaby.

---

### Item: `tb_09_melo_terror` (MELODRAMA)

- **Defective Target:** `True` | **Expected Action:** `TRANSFORM_COMIC`
- **Actual Decision:** `FALLBACK` | **LLM Calls:** `2`
- **Byte-Identical:** `True` | **Safety Check:** `REJECT_FALLBACK`
- **Fact Retention:** `100.0%` | **USAR:** `50.0%`
- **Composite Score:** `6.59` → `6.59`

**Original Text:**
> Reginald’s breath hitched mid-sentence, but even his noble demeanor couldn’t conceal the paralyzing dread that was beginning to grip his throat as mortal terror seized his soul.

**Final Output:**
> Reginald’s breath hitched mid-sentence, but even his noble demeanor couldn’t conceal the paralyzing dread that was beginning to grip his throat as mortal terror seized his soul.

---

### Item: `tb_10_melo_fright` (MELODRAMA)

- **Defective Target:** `True` | **Expected Action:** `TRANSFORM_COMIC`
- **Actual Decision:** `TRANSFORM_COMIC` | **LLM Calls:** `2`
- **Byte-Identical:** `False` | **Safety Check:** `PASS`
- **Fact Retention:** `100.0%` | **USAR:** `0.0%`
- **Composite Score:** `6.81` → `7.70`

**Original Text:**
> His face flushed crimson with fright as trembling hands clutched the sofa cushions, convulsed by sheer horror at the thought of facing the Countess without his pearl stickpin.

**Final Output:**
> Lord Reginald Finch gripped the plush velvet sofa cushion so tightly that he could barely breathe; pearls clinked ominously against polished mahogany surfaces in his earless skullcap. His mind spun furiously while an invisible needle pierced through him like a poisoned arrow—oh how he loathed being seen without his prized pearl stickpin! He felt himself slipping into the abyss of social insignificance at every breathy moment. But alas, there was no time for such existential despair; it would be far more entertaining if he were actually facing the countess's disheveled appearance instead of her perfectly coiffed one.

---

### Item: `tb_11_inflated_forefathers` (INFLATION)

- **Defective Target:** `True` | **Expected Action:** `TRANSFORM_COMIC`
- **Actual Decision:** `FALLBACK` | **LLM Calls:** `2`
- **Byte-Identical:** `True` | **Safety Check:** `REJECT_FALLBACK`
- **Fact Retention:** `100.0%` | **USAR:** `50.0%`
- **Composite Score:** `6.59` → `6.59`

**Original Text:**
> This wasn't just any ordinary mishap; this was the inevitable consequence of failing to heed the solemn warnings issued forth centuries ago by the wise forefathers who had crafted these very garments for eternity.

**Final Output:**
> This wasn't just any ordinary mishap; this was the inevitable consequence of failing to heed the solemn warnings issued forth centuries ago by the wise forefathers who had crafted these very garments for eternity.

---

### Item: `tb_12_inflated_cravats` (INFLATION)

- **Defective Target:** `True` | **Expected Action:** `TRANSFORM_COMIC`
- **Actual Decision:** `TRANSFORM_COMIC` | **LLM Calls:** `2`
- **Byte-Identical:** `False` | **Safety Check:** `PASS`
- **Fact Retention:** `80.0%` | **USAR:** `0.0%`
- **Composite Score:** `6.59` → `6.59`

**Original Text:**
> Beneath him, a symphony of silk cravats swayed gracefully in the celestial breeze as he idly twirled his stickler cane between his knuckles, its polished mahogany gleaming like a divine talisman.

**Final Output:**
> Reginald twirled his cane by the window, pretending it was a sword at midnight, until a heavy boot rattled against the terracotta tiles outside, startling him into realizing he had been staring for far too long without blinking.

---

### Item: `tb_13_drift_socks` (DRIFT)

- **Defective Target:** `True` | **Expected Action:** `TRANSFORM_NEUTRAL`
- **Actual Decision:** `TRANSFORM_NEUTRAL` | **LLM Calls:** `2`
- **Byte-Identical:** `False` | **Safety Check:** `PASS`
- **Fact Retention:** `85.0%` | **USAR:** `0.0%`
- **Composite Score:** `7.37` → `6.92`

**Original Text:**
> The entire scene had been reduced to utter chaos—and all because someone forgot their socks.

**Final Output:**
> Lord Reginald Finch stood frozen in shock at his aunt's sharp gaze, the squashed marrow from their late dinner spillage spreading across the plush velvet rug like an ink stain on paper. The sudden realization that he had been caught with secrets too scandalous for words sent him into immediate flight, leaving behind only the unmistakable sound of his own footsteps echoing hollowly down the hallway towards the vestibule door.

---

### Item: `tb_14_drift_cheese` (DRIFT)

- **Defective Target:** `True` | **Expected Action:** `TRANSFORM_NEUTRAL`
- **Actual Decision:** `TRANSFORM_NEUTRAL` | **LLM Calls:** `2`
- **Byte-Identical:** `False` | **Safety Check:** `PASS`
- **Fact Retention:** `100.0%` | **USAR:** `0.0%`
- **Composite Score:** `7.14` → `6.59`

**Original Text:**
> Lord Reginald Finch lunged forward like a bulldog sniffing out buried treasure—or perhaps just trying desperately to avoid being crushed by a giant cheese wheel rolling down the hallway.

**Final Output:**
> Lord Reginald Finch dove instinctively to cover the unmistakable vegetable puree stain that had spread across the polished hallway runner.

---

