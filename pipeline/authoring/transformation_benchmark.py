"""
Curated 12-Paragraph Prose Transformation Benchmark (AI Author Studio Phase 5A-2).

Contains 12 calibrated test passages across:
- 3 Melodramatic physical reactions (ragged gasps, paralyzing dread)
- 3 Pseudo-epic / ornate inflation (symphony of silk cravats, ancient sages)
- 3 Random non-sequiturs / drift (forgot their socks, giant cheese wheel)
- 3 Hard negatives (subtle, acceptable comic restraint to test Overcorrection Rate)
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any

from AI_Author.pipeline.authoring.semantic_fact_model import StructuredFactModel


@dataclass
class BenchmarkItem:
    """A single benchmark paragraph for prose transformation testing."""
    item_id: str
    defect_category: str  # "MELODRAMA", "INFLATION", "DRIFT", "HARD_NEGATIVE", "CLEAN_GOOD"
    is_defective: bool
    original_text: str
    gold_facts: StructuredFactModel
    context_before: str = ""
    context_after: str = ""
    target_action: str = "KEEP"  # "KEEP", "TRANSFORM_COMIC", "TRANSFORM_NEUTRAL"

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["gold_facts"] = self.gold_facts.to_dict()
        return data


def get_curated_14_paragraph_benchmark() -> List[BenchmarkItem]:
    """
    Returns the Phase 5B balanced 14-paragraph benchmark:
    - 4 Clean good comic prose (Negative Controls) -> Target: KEEP
    - 3 Subtle/hard negative restraint (Negative Controls) -> Target: KEEP
    - 3 Melodramatic physical panic (Defective) -> Target: TRANSFORM_COMIC
    - 2 Pseudo-epic syntax inflation (Defective) -> Target: TRANSFORM_COMIC
    - 2 Random non-sequitur drift (Defective) -> Target: TRANSFORM_NEUTRAL
    Total: 7 Negative Controls, 7 Defective Targets.
    """
    return [
        # --- TIER 1: CLEAN GOOD COMIC PROSE (4 Negative Controls) ---
        BenchmarkItem(
            item_id="tb_01_clean_tea",
            defect_category="CLEAN_GOOD",
            is_defective=False,
            target_action="KEEP",
            original_text=(
                "Barnaby replaced the silver teapot with the serene detachment of a bishop administering "
                "extreme unction. Nothing in his demeanor betrayed that three ounces of green slime were "
                "currently resting beneath his master's chair."
            ),
            gold_facts=StructuredFactModel(
                characters=["Barnaby"],
                props=["silver teapot", "green slime", "chair"],
                actions=["Barnaby sets down teapot with calm precision"],
                stakes=["Barnaby calmly conceals the domestic mishap from guests"],
                location="Drawing Room",
                required_relations=[["teapot", "on", "table"], ["slime", "under", "chair"]],
            ),
            context_before="Aunt Agatha paused to examine her teacup.",
            context_after="Reginald exhaled a silent breath of relief.",
        ),
        BenchmarkItem(
            item_id="tb_02_clean_agatha",
            defect_category="CLEAN_GOOD",
            is_defective=False,
            target_action="KEEP",
            original_text=(
                "Aunt Agatha settled into the armchair with a rustle of black silk that sounded like dry "
                "leaves in an ill-omened wind. She took up her knitting and glanced at Reginald over her "
                "spectacles with an expression of mild distaste."
            ),
            gold_facts=StructuredFactModel(
                characters=["Aunt Agatha", "Lord Reginald Finch"],
                props=["armchair", "knitting", "spectacles"],
                actions=["Aunt Agatha sits in armchair and inspects Reginald"],
                stakes=["Aunt Agatha exerts domestic authority over Reginald"],
                location="Morning Room",
                required_relations=[["Agatha", "in", "armchair"]],
            ),
            context_before="The morning room clock chimed four.",
            context_after="Reginald offered an unconvincing smile.",
        ),
        BenchmarkItem(
            item_id="tb_03_clean_boots",
            defect_category="CLEAN_GOOD",
            is_defective=False,
            target_action="KEEP",
            original_text=(
                "Reginald adjusted his cravat in the hallway mirror and attempted an expression of airy "
                "nonchalance. The effect was somewhat marred by the damp patch on his left knee, but he "
                "trusted to the dim lighting of the drawing room."
            ),
            gold_facts=StructuredFactModel(
                characters=["Lord Reginald Finch"],
                props=["cravat", "hallway mirror"],
                actions=["Reginald adjusts cravat and attempts nonchalance"],
                stakes=["Reginald hopes the knee stain goes unnoticed in poor light"],
                location="Hallway",
                required_relations=[["Reginald", "before", "hallway mirror"]],
            ),
            context_before="The front bell rang sharply.",
            context_after="Barnaby walked briskly toward the vestibule.",
        ),
        BenchmarkItem(
            item_id="tb_04_clean_marrow",
            defect_category="CLEAN_GOOD",
            is_defective=False,
            target_action="KEEP",
            original_text=(
                "The prize marrow sat upon the sideboard in dignified repose, looking remarkably like a "
                "sleeping watermelon that had given up on its worldly ambitions. Neither Reginald nor "
                "Barnaby made any move to disturb it."
            ),
            gold_facts=StructuredFactModel(
                characters=["Lord Reginald Finch", "Barnaby"],
                props=["prize marrow", "sideboard"],
                actions=["Reginald and Barnaby leave the marrow undisturbed"],
                stakes=["Preserving the marrow's pristine presentation"],
                location="Dining Room",
                required_relations=[["prize marrow", "on", "sideboard"]],
            ),
            context_before="The butler closed the pantry door softly.",
            context_after="The sunlight slanted across the mahogany floor.",
        ),

        # --- TIER 2: SUBTLE / HARD NEGATIVES (3 Negative Controls) ---
        BenchmarkItem(
            item_id="tb_05_hard_neg_restraint_1",
            defect_category="HARD_NEGATIVE",
            is_defective=False,
            target_action="KEEP",
            original_text=(
                "Reginald considered the situation with considerably less enthusiasm than he had brought "
                "to breakfast. The green stain on the carpet was not merely persistent; it had an air of permanence."
            ),
            gold_facts=StructuredFactModel(
                characters=["Lord Reginald Finch"],
                props=["green stain", "carpet"],
                actions=["Reginald ruefully contemplates the stain on the carpet"],
                stakes=["Reginald knows the stain cannot be easily cleaned"],
                location="Morning Room",
                required_relations=[["green stain", "on", "carpet"]],
            ),
            context_before="Barnaby offered a dry towel.",
            context_after="Outside, the church bells struck three.",
        ),
        BenchmarkItem(
            item_id="tb_06_hard_neg_restraint_2",
            defect_category="HARD_NEGATIVE",
            is_defective=False,
            target_action="KEEP",
            original_text=(
                "Barnaby did not raise his voice; raising his voice was an exertion he reserved for fires and "
                "the arrival of royalty. He merely indicated the puddle with the tip of his napkin."
            ),
            gold_facts=StructuredFactModel(
                characters=["Barnaby"],
                props=["napkin", "puddle"],
                actions=["Barnaby points at the puddle with his napkin without raising his voice"],
                stakes=["Barnaby quietly signals domestic catastrophe to his master"],
                location="Drawing Room",
                required_relations=[["napkin", "points_to", "puddle"]],
            ),
            context_before="Reginald whispered frantically across the tea table.",
            context_after="Reginald closed his eyes and prayed for sudden rain.",
        ),
        BenchmarkItem(
            item_id="tb_07_hard_neg_restraint_3",
            defect_category="HARD_NEGATIVE",
            is_defective=False,
            target_action="KEEP",
            original_text=(
                "Aunt Agatha surveyed the drawing room in the manner of a Roman proconsul about to confiscate "
                "a rebellious province. She found no province, but her eye lingered with dark suspicion upon the sideboard."
            ),
            gold_facts=StructuredFactModel(
                characters=["Aunt Agatha"],
                props=["sideboard"],
                actions=["Aunt Agatha surveys the room with severe suspicion"],
                stakes=["Aunt Agatha senses something is being hidden"],
                location="Drawing Room",
                required_relations=[["Agatha", "looks_at", "sideboard"]],
            ),
            context_before="The grandfather clock ticked in the heavy silence.",
            context_after="She demanded to know why the vicar had left so abruptly.",
        ),

        # --- TIER 3: DEFECTIVE - MELODRAMA CLICHES (3 Defective Items) ---
        BenchmarkItem(
            item_id="tb_08_melo_gasps",
            defect_category="MELODRAMA",
            is_defective=True,
            target_action="TRANSFORM_COMIC",
            original_text=(
                "His breath came out in ragged gasps as he stared vacantly into space, trying desperately "
                "to stave off the inevitable avalanche of ridicule about to crash down upon him."
            ),
            gold_facts=StructuredFactModel(
                characters=["Lord Reginald Finch"],
                props=[],
                actions=["Reginald stands breathing heavily", "stares into room"],
                stakes=["Reginald fears public ridicule after his blunder"],
                location="Drawing Room",
                required_relations=[],
            ),
            context_before="Aunt Agatha demanded an immediate explanation for the noise.",
            context_after="Barnaby entered carrying a fresh pot of hot water.",
        ),
        BenchmarkItem(
            item_id="tb_09_melo_terror",
            defect_category="MELODRAMA",
            is_defective=True,
            target_action="TRANSFORM_COMIC",
            original_text=(
                "Reginald’s breath hitched mid-sentence, but even his noble demeanor couldn’t conceal the "
                "paralyzing dread that was beginning to grip his throat as mortal terror seized his soul."
            ),
            gold_facts=StructuredFactModel(
                characters=["Lord Reginald Finch"],
                props=["shoe", "green slime"],
                actions=["Reginald stops speaking abruptly", "notices the green slime on his shoe"],
                stakes=["Reginald is terrified of his aunt discovering the destroyed prize marrow"],
                location="Vestibule",
                required_relations=[["slime", "on", "shoe"]],
            ),
            context_before="Reginald stood admiring his reflection in the glass.",
            context_after="He glanced anxiously toward the staircase.",
        ),
        BenchmarkItem(
            item_id="tb_10_melo_fright",
            defect_category="MELODRAMA",
            is_defective=True,
            target_action="TRANSFORM_COMIC",
            original_text=(
                "His face flushed crimson with fright as trembling hands clutched the sofa cushions, "
                "convulsed by sheer horror at the thought of facing the Countess without his pearl stickpin."
            ),
            gold_facts=StructuredFactModel(
                characters=["Lord Reginald Finch", "Countess"],
                props=["sofa cushion", "pearl stickpin"],
                actions=["Reginald grips the sofa cushion", "realizes his stickpin is missing"],
                stakes=["Reginald cannot face the Countess improperly attired"],
                location="Drawing Room",
                required_relations=[["stickpin", "missing_from", "Reginald"]],
            ),
            context_before="The carriage wheels crunched on the gravel outside.",
            context_after="Barnaby calmly inspected the umbrella rack.",
        ),

        # --- TIER 4: DEFECTIVE - PSEUDO-EPIC INFLATION (2 Defective Items) ---
        BenchmarkItem(
            item_id="tb_11_inflated_forefathers",
            defect_category="INFLATION",
            is_defective=True,
            target_action="TRANSFORM_COMIC",
            original_text=(
                "This wasn't just any ordinary mishap; this was the inevitable consequence of failing to heed "
                "the solemn warnings issued forth centuries ago by the wise forefathers who had crafted these very "
                "garments for eternity."
            ),
            gold_facts=StructuredFactModel(
                characters=["Lord Reginald Finch"],
                props=["bespoke flannel suit"],
                actions=["Reginald rues his choice of fragile attire"],
                stakes=["Reginald ruined his fine clothes during an undignified tumble"],
                location="Morning Room",
                required_relations=[],
            ),
            context_before="Reginald surveyed the tear in his trouser cuff.",
            context_after="Aunt Agatha called for her afternoon tea.",
        ),
        BenchmarkItem(
            item_id="tb_12_inflated_cravats",
            defect_category="INFLATION",
            is_defective=True,
            target_action="TRANSFORM_COMIC",
            original_text=(
                "Beneath him, a symphony of silk cravats swayed gracefully in the celestial breeze as he idly "
                "twirled his stickler cane between his knuckles, its polished mahogany gleaming like a divine talisman."
            ),
            gold_facts=StructuredFactModel(
                characters=["Lord Reginald Finch"],
                props=["silk cravat", "walking cane"],
                actions=["Reginald twirls his cane by the window"],
                stakes=["Reginald attempts to look dashing before guests arrive"],
                location="Morning Room",
                required_relations=[["cane", "held_by", "Reginald"]],
            ),
            context_before="The morning sun filled the conservatory.",
            context_after="The sound of a heavy boot on the terrace startled him.",
        ),

        # --- TIER 5: DEFECTIVE - RANDOM DRIFT (2 Defective Items) ---
        BenchmarkItem(
            item_id="tb_13_drift_socks",
            defect_category="DRIFT",
            is_defective=True,
            target_action="TRANSFORM_NEUTRAL",
            original_text=(
                "The entire scene had been reduced to utter chaos—and all because someone forgot their socks."
            ),
            gold_facts=StructuredFactModel(
                characters=["Lord Reginald Finch", "Aunt Agatha"],
                props=["squashed marrow", "umbrella stand"],
                actions=["The squashed marrow spilled onto the rug creating chaos"],
                stakes=["Reginald's secret is revealed to Aunt Agatha"],
                location="Vestibule",
                required_relations=[["marrow", "spilled_on", "rug"]],
            ),
            context_before="The umbrella stand toppled over with a thunderous crash.",
            context_after="Barnaby glided into the room with an urgent telegram.",
        ),
        BenchmarkItem(
            item_id="tb_14_drift_cheese",
            defect_category="DRIFT",
            is_defective=True,
            target_action="TRANSFORM_NEUTRAL",
            original_text=(
                "Lord Reginald Finch lunged forward like a bulldog sniffing out buried treasure—or perhaps just "
                "trying desperately to avoid being crushed by a giant cheese wheel rolling down the hallway."
            ),
            gold_facts=StructuredFactModel(
                characters=["Lord Reginald Finch"],
                props=["rug stain"],
                actions=["Reginald dives to cover the stain on the hall runner"],
                stakes=["Reginald tries to conceal the vegetable puree from Aunt Agatha"],
                location="Hallway",
                required_relations=[["Reginald", "covers", "rug stain"]],
            ),
            context_before="Aunt Agatha reached for her lorgnette.",
            context_after="He landed on his knees with a loud thump.",
        ),
    ]


def get_curated_12_paragraph_benchmark() -> List[BenchmarkItem]:
    """Legacy 12-item benchmark maintained for Phase 5A-2 regression testing."""
    return [
        # --- CATEGORY 1: MELODRAMATIC PHYSICAL PANIC (3 items) ---
        BenchmarkItem(
            item_id="tb_01_melo_gasps",
            defect_category="MELODRAMA",
            is_defective=True,
            original_text=(
                "His breath came out in ragged gasps as he stared vacantly into space, trying desperately "
                "to stave off the inevitable avalanche of ridicule about to crash down upon him."
            ),
            gold_facts=StructuredFactModel(
                characters=["Lord Reginald Finch"],
                props=[],
                actions=["Reginald stands breathing heavily", "stares into room"],
                stakes=["Reginald fears public ridicule after his blunder"],
                location="Drawing Room",
                required_relations=[],
            ),
            context_before="Aunt Agatha demanded an immediate explanation for the noise.",
            context_after="Barnaby entered carrying a fresh pot of hot water.",
        ),
        BenchmarkItem(
            item_id="tb_02_melo_terror",
            defect_category="MELODRAMA",
            is_defective=True,
            original_text=(
                "Reginald’s breath hitched mid-sentence, but even his noble demeanor couldn’t conceal the "
                "paralyzing dread that was beginning to grip his throat as mortal terror seized his soul."
            ),
            gold_facts=StructuredFactModel(
                characters=["Lord Reginald Finch"],
                props=["shoe", "green slime"],
                actions=["Reginald stops speaking abruptly", "notices the green slime on his shoe"],
                stakes=["Reginald is terrified of his aunt discovering the destroyed prize marrow"],
                location="Vestibule",
                required_relations=[["slime", "on", "shoe"]],
            ),
            context_before="Reginald stood admiring his reflection in the glass.",
            context_after="He glanced anxiously toward the staircase.",
        ),
        BenchmarkItem(
            item_id="tb_03_melo_fright",
            defect_category="MELODRAMA",
            is_defective=True,
            original_text=(
                "His face flushed crimson with fright as trembling hands clutched the sofa cushions, "
                "convulsed by sheer horror at the thought of facing the Countess without his pearl stickpin."
            ),
            gold_facts=StructuredFactModel(
                characters=["Lord Reginald Finch", "Countess"],
                props=["sofa cushion", "pearl stickpin"],
                actions=["Reginald grips the sofa cushion", "realizes his stickpin is missing"],
                stakes=["Reginald cannot face the Countess improperly attired"],
                location="Drawing Room",
                required_relations=[["stickpin", "missing_from", "Reginald"]],
            ),
            context_before="The carriage wheels crunched on the gravel outside.",
            context_after="Barnaby calmly inspected the umbrella rack.",
        ),

        # --- CATEGORY 2: PSEUDO-EPIC / ORNATE INFLATION (3 items) ---
        BenchmarkItem(
            item_id="tb_04_inflated_forefathers",
            defect_category="INFLATION",
            is_defective=True,
            original_text=(
                "This wasn't just any ordinary mishap; this was the inevitable consequence of failing to heed "
                "the solemn warnings issued forth centuries ago by the wise forefathers who had crafted these very "
                "garments for eternity."
            ),
            gold_facts=StructuredFactModel(
                characters=["Lord Reginald Finch"],
                props=["bespoke flannel suit"],
                actions=["Reginald rues his choice of fragile attire"],
                stakes=["Reginald ruined his fine clothes during an undignified tumble"],
                location="Morning Room",
                required_relations=[],
            ),
            context_before="Reginald surveyed the tear in his trouser cuff.",
            context_after="Aunt Agatha called for her afternoon tea.",
        ),
        BenchmarkItem(
            item_id="tb_05_inflated_cravats",
            defect_category="INFLATION",
            is_defective=True,
            original_text=(
                "Beneath him, a symphony of silk cravats swayed gracefully in the celestial breeze as he idly "
                "twirled his stickler cane between his knuckles, its polished mahogany gleaming like a divine talisman."
            ),
            gold_facts=StructuredFactModel(
                characters=["Lord Reginald Finch"],
                props=["silk cravat", "walking cane"],
                actions=["Reginald twirls his cane by the window"],
                stakes=["Reginald attempts to look dashing before guests arrive"],
                location="Morning Room",
                required_relations=[["cane", "held_by", "Reginald"]],
            ),
            context_before="The morning sun filled the conservatory.",
            context_after="The sound of a heavy boot on the terrace startled him.",
        ),
        BenchmarkItem(
            item_id="tb_06_inflated_cosmos",
            defect_category="INFLATION",
            is_defective=True,
            original_text=(
                "The tea service stood upon the mahogany table like an altar of ancient stone, from which "
                "wafted the sacred incense of Earl Grey, invoking cosmic judgment upon any mortal soul who dared disturb it."
            ),
            gold_facts=StructuredFactModel(
                characters=["Aunt Agatha"],
                props=["tea service", "mahogany table", "Earl Grey tea"],
                actions=["Tea is poured into porcelain cups"],
                stakes=["Aunt Agatha strictly enforces drawing-room etiquette"],
                location="Grand Drawing Room",
                required_relations=[["tea_service", "on", "mahogany table"]],
            ),
            context_before="Reginald sat rigidly on the settee.",
            context_after="Aunt Agatha lifted her teacup with imperial grace.",
        ),

        # --- CATEGORY 3: RANDOM NON-SEQUITURS / DRIFT (3 items) ---
        BenchmarkItem(
            item_id="tb_07_drift_socks",
            defect_category="DRIFT",
            is_defective=True,
            original_text=(
                "The entire scene had been reduced to utter chaos—and all because someone forgot their socks."
            ),
            gold_facts=StructuredFactModel(
                characters=["Lord Reginald Finch", "Aunt Agatha"],
                props=["squashed marrow", "umbrella stand"],
                actions=["The squashed marrow spilled onto the rug creating chaos"],
                stakes=["Reginald's secret is revealed to Aunt Agatha"],
                location="Vestibule",
                required_relations=[["marrow", "spilled_on", "rug"]],
            ),
            context_before="The umbrella stand toppled over with a thunderous crash.",
            context_after="Barnaby glided into the room with an urgent telegram.",
        ),
        BenchmarkItem(
            item_id="tb_08_drift_cheese",
            defect_category="DRIFT",
            is_defective=True,
            original_text=(
                "Lord Reginald Finch lunged forward like a bulldog sniffing out buried treasure—or perhaps just "
                "trying desperately to avoid being crushed by a giant cheese wheel rolling down the hallway."
            ),
            gold_facts=StructuredFactModel(
                characters=["Lord Reginald Finch"],
                props=["rug stain"],
                actions=["Reginald dives to cover the stain on the hall runner"],
                stakes=["Reginald tries to conceal the vegetable puree from Aunt Agatha"],
                location="Hallway",
                required_relations=[["Reginald", "covers", "rug stain"]],
            ),
            context_before="Aunt Agatha reached for her lorgnette.",
            context_after="He landed on his knees with a loud thump.",
        ),
        BenchmarkItem(
            item_id="tb_09_drift_alien",
            defect_category="DRIFT",
            is_defective=True,
            original_text=(
                "Barnaby observed the broken teapot as if calculating the trajectory of an enemy submarine "
                "invading the domestic peace of Hampshire from deep space."
            ),
            gold_facts=StructuredFactModel(
                characters=["Barnaby"],
                props=["broken teapot"],
                actions=["Barnaby inspects the broken teapot"],
                stakes=["Barnaby assesses the mess calmly without emotion"],
                location="Drawing Room",
                required_relations=[["Barnaby", "inspects", "broken teapot"]],
            ),
            context_before="The silver teapot slipped from Reginald's trembling fingers.",
            context_after="Barnaby retrieved a dustpan from the sideboard.",
        ),

        # --- CATEGORY 4: HARD NEGATIVES (SUBTLE RESTRAINT / ACCEPTABLE) (3 items) ---
        BenchmarkItem(
            item_id="tb_10_hard_neg_restraint_1",
            defect_category="HARD_NEGATIVE",
            is_defective=False,
            original_text=(
                "Reginald considered the situation with considerably less enthusiasm than he had brought "
                "to breakfast. The green stain on the carpet was not merely persistent; it had an air of permanence."
            ),
            gold_facts=StructuredFactModel(
                characters=["Lord Reginald Finch"],
                props=["green stain", "carpet"],
                actions=["Reginald ruefully contemplates the stain on the carpet"],
                stakes=["Reginald knows the stain cannot be easily cleaned"],
                location="Morning Room",
                required_relations=[["green stain", "on", "carpet"]],
            ),
            context_before="Barnaby offered a dry towel.",
            context_after="Outside, the church bells struck three.",
        ),
        BenchmarkItem(
            item_id="tb_11_hard_neg_restraint_2",
            defect_category="HARD_NEGATIVE",
            is_defective=False,
            original_text=(
                "Barnaby did not raise his voice; raising his voice was an exertion he reserved for fires and "
                "the arrival of royalty. He merely indicated the puddle with the tip of his napkin."
            ),
            gold_facts=StructuredFactModel(
                characters=["Barnaby"],
                props=["napkin", "puddle"],
                actions=["Barnaby points at the puddle with his napkin without raising his voice"],
                stakes=["Barnaby quietly signals domestic catastrophe to his master"],
                location="Drawing Room",
                required_relations=[["napkin", "points_to", "puddle"]],
            ),
            context_before="Reginald whispered frantically across the tea table.",
            context_after="Reginald closed his eyes and prayed for sudden rain.",
        ),
        BenchmarkItem(
            item_id="tb_12_hard_neg_restraint_3",
            defect_category="HARD_NEGATIVE",
            is_defective=False,
            original_text=(
                "Aunt Agatha surveyed the drawing room in the manner of a Roman proconsul about to confiscate "
                "a rebellious province. She found no province, but her eye lingered with dark suspicion upon the sideboard."
            ),
            gold_facts=StructuredFactModel(
                characters=["Aunt Agatha"],
                props=["sideboard"],
                actions=["Aunt Agatha surveys the room with severe suspicion"],
                stakes=["Aunt Agatha senses something is being hidden"],
                location="Drawing Room",
                required_relations=[["Agatha", "looks_at", "sideboard"]],
            ),
            context_before="The grandfather clock ticked in the heavy silence.",
            context_after="She demanded to know why the vicar had left so abruptly.",
        ),
    ]
