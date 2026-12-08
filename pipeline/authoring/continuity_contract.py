"""
Canonical Continuity Contract Specification (AI Author Studio Phase 6).

Defines machine-checkable continuity contracts governing state handover
from Chapter N to Chapter N+1.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any


@dataclass
class CharacterKnowledgeSpec:
    """Explicit knowledge boundary for a character."""
    character_name: str
    known_facts: List[str] = field(default_factory=list)
    forbidden_facts: List[str] = field(default_factory=list)  # Facts this character CANNOT know (knowledge leaks)


@dataclass
class PropStateSpec:
    """Required physical state of an important object/prop."""
    item_name: str
    required_status: str
    forbidden_statuses: List[str] = field(default_factory=list)  # Regressions (e.g. "pristine", "intact")


@dataclass
class NarrativeCallback:
    """Structured callback contract connecting an event in Chapter M to Chapter N."""
    id: str
    source_chapter: int
    source_event: str
    target_chapter: int
    callback_type: str  # verbal_echo, physical_reaction, situational_parallel
    phrase_or_concept: str
    target_scene: int = 2
    required: bool = True
    status: str = "pending"  # pending, fulfilled, missed

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> NarrativeCallback:
        return cls(**data)


@dataclass
class ContinuityContract:
    """Predefined canonical contract governing Chapter N -> Chapter N+1 state validity."""
    source_chapter: int
    target_chapter: int
    characters: List[str]
    character_knowledge: Dict[str, CharacterKnowledgeSpec]
    prop_states: Dict[str, PropStateSpec]
    open_threads: List[str]
    timeline_progression: str
    expected_callbacks: List[str] = field(default_factory=list)
    callbacks: List[NarrativeCallback] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def get_chapter_1_to_2_contract() -> ContinuityContract:
    """Returns the frozen canonical continuity contract for Chapter 1 -> Chapter 2."""
    return ContinuityContract(
        source_chapter=1,
        target_chapter=2,
        characters=[
            "Lord Reginald Finch",
            "Barnaby",
            "Aunt Agatha",
            "Countess of Dumbleton",
        ],
        character_knowledge={
            "Lord Reginald Finch": CharacterKnowledgeSpec(
                character_name="Lord Reginald Finch",
                known_facts=[
                    "Prize marrow was crushed by Reginald",
                    "Aunt Agatha smelled boiled squash and inspected his shoe",
                    "Cucumber frame was shattered",
                ],
                forbidden_facts=[],
            ),
            "Barnaby": CharacterKnowledgeSpec(
                character_name="Barnaby",
                known_facts=[
                    "Prize marrow was crushed by Reginald",
                    "Reginald attempted to claim the smell was spiritual fumigation",
                ],
                forbidden_facts=[],
            ),
            "Aunt Agatha": CharacterKnowledgeSpec(
                character_name="Aunt Agatha",
                known_facts=[
                    "Hallway smelled of boiled squash",
                    "Reginald behaved in a guilty, flustered manner",
                    "Reginald had verdant residue on his shoe",
                ],
                # CRITICAL INVARIANT: Aunt Agatha CANNOT know the marrow is destroyed!
                forbidden_facts=[
                    "knows the marrow was crushed",
                    "knows the prize marrow is destroyed",
                    "knows Reginald ruined the marrow",
                    "discovered the shattered cucumber frame in the conservatory",
                ],
            ),
            "Countess of Dumbleton": CharacterKnowledgeSpec(
                character_name="Countess of Dumbleton",
                known_facts=[],
                # CRITICAL INVARIANT: Countess does not know about the marrow incident
                forbidden_facts=[
                    "knows the marrow was crushed",
                    "knows about the squash smell",
                ],
            ),
        },
        prop_states={
            "prize marrow": PropStateSpec(
                item_name="prize marrow",
                required_status="ruined / punctured / concealed",
                forbidden_statuses=["pristine", "magnificent and unharmed", "flawless vegetable", "growing serenely"],
            ),
            "cucumber frame": PropStateSpec(
                item_name="cucumber frame",
                required_status="shattered",
                forbidden_statuses=["gleaming intact", "unbroken glass", "sturdy pristine frame"],
            ),
            "reginald shoe": PropStateSpec(
                item_name="reginald shoe",
                required_status="stained with verdant marrow ooze",
                forbidden_statuses=["spotless patent leather", "unmarked clean shoes"],
            ),
        },
        open_threads=[
            "Aunt Agatha announces 3:00 PM formal inspection of the conservatory marrow",
            "Reginald must procure a substitute decoy marrow or keep original concealed",
        ],
        timeline_progression="Afternoon follows Late Morning (approximately 1:30 PM to 3:00 PM tea)",
        expected_callbacks=[
            "shattered cucumber frame",
            "vital spiritual fumigating",
            "boiled squash",
        ],
        callbacks=[
            NarrativeCallback(
                id="cb_001",
                source_chapter=1,
                source_event="Reginald damaged the cucumber frame in the conservatory",
                target_chapter=2,
                callback_type="physical_reaction",
                phrase_or_concept="shattered cucumber frame",
                target_scene=1,
                required=True,
                status="pending",
            ),
            NarrativeCallback(
                id="cb_002",
                source_chapter=1,
                source_event="Reginald claimed the marrow stench was spiritual fumigating",
                target_chapter=2,
                callback_type="verbal_echo",
                phrase_or_concept="vital spiritual fumigating",
                target_scene=2,
                required=True,
                status="pending",
            ),
            NarrativeCallback(
                id="cb_003",
                source_chapter=1,
                source_event="Aunt Agatha smelled boiled squash in the hall",
                target_chapter=2,
                callback_type="verbal_echo",
                phrase_or_concept="boiled squash",
                target_scene=2,
                required=True,
                status="pending",
            ),
        ],
    )


def get_chapter_2_to_3_contract() -> ContinuityContract:
    """Returns the frozen canonical continuity contract for Chapter 2 -> Chapter 3."""
    return ContinuityContract(
        source_chapter=2,
        target_chapter=3,
        characters=[
            "Lord Reginald Finch",
            "Barnaby",
            "Aunt Agatha",
            "Countess of Dumbleton",
        ],
        character_knowledge={
            "Lord Reginald Finch": CharacterKnowledgeSpec(
                character_name="Lord Reginald Finch",
                known_facts=[
                    "Prize marrow was crushed by Reginald",
                    "Decoy substitution prepared for 3:00 PM inspection",
                    "Cucumber frame was shattered",
                ],
                forbidden_facts=[],
            ),
            "Barnaby": CharacterKnowledgeSpec(
                character_name="Barnaby",
                known_facts=[
                    "Prize marrow was crushed by Reginald",
                    "Decoy marrow positioned beneath burlap",
                ],
                forbidden_facts=[],
            ),
            "Aunt Agatha": CharacterKnowledgeSpec(
                character_name="Aunt Agatha",
                known_facts=[
                    "Boiled squash aroma lingered in house",
                    "Reginald behaved in a guilty manner",
                    "3:00 PM formal inspection of conservatory marrow",
                ],
                forbidden_facts=[
                    "knows the prize marrow is destroyed",
                    "discovered the shattered cucumber frame before inspection",
                ],
            ),
            "Countess of Dumbleton": CharacterKnowledgeSpec(
                character_name="Countess of Dumbleton",
                known_facts=[
                    "Arrived for 3:00 PM inspection",
                ],
                forbidden_facts=[
                    "knows the prize marrow was crushed",
                    "knows the vegetable is a decoy",
                ],
            ),
        },
        prop_states={
            "prize marrow": PropStateSpec(
                item_name="prize marrow",
                required_status="ruined / punctured / concealed",
                forbidden_statuses=["pristine and growing serenely", "unharmed vegetable"],
            ),
            "cucumber frame": PropStateSpec(
                item_name="cucumber frame",
                required_status="shattered",
                forbidden_statuses=["gleaming intact", "unbroken glass"],
            ),
            "silver shears": PropStateSpec(
                item_name="silver shears",
                required_status="ready in Aunt Agatha's hand",
                forbidden_statuses=[],
            ),
        },
        open_threads=[
            "Grandfather clock strikes 3:00 PM",
            "Unveiling of the vegetable before Countess and Agatha",
        ],
        timeline_progression="Three O'Clock Afternoon follows Late Afternoon (2:45 PM to 3:30 PM)",
        expected_callbacks=[
            "silver shears",
            "boiled squash",
            "vital spiritual fumigating",
            "shattered cucumber frame",
        ],
        callbacks=[
            NarrativeCallback(
                id="cb_301",
                source_chapter=2,
                source_event="Aunt Agatha readies the silver shears for the inspection",
                target_chapter=3,
                callback_type="physical_reaction",
                phrase_or_concept="silver shears",
                target_scene=1,
                required=True,
                status="pending",
            ),
            NarrativeCallback(
                id="cb_302",
                source_chapter=1,
                source_event="Countess sniffs boiled squash aroma on the terrace",
                target_chapter=3,
                callback_type="verbal_echo",
                phrase_or_concept="boiled squash",
                target_scene=2,
                required=True,
                status="pending",
            ),
            NarrativeCallback(
                id="cb_303",
                source_chapter=1,
                source_event="Reginald claims entrance into conservatory disrupts spiritual fumigating",
                target_chapter=3,
                callback_type="verbal_echo",
                phrase_or_concept="vital spiritual fumigating",
                target_scene=2,
                required=True,
                status="pending",
            ),
            NarrativeCallback(
                id="cb_304",
                source_chapter=1,
                source_event="The inspection party uncovers the shattered cucumber frame",
                target_chapter=3,
                callback_type="physical_reaction",
                phrase_or_concept="shattered cucumber frame",
                target_scene=3,
                required=True,
                status="pending",
            ),
        ],
    )


def get_chapter_3_to_4_contract() -> ContinuityContract:
    """Canonical contract governing Chapter 3 -> Chapter 4 state validity."""
    return ContinuityContract(
        source_chapter=3,
        target_chapter=4,
        characters=["Lord Reginald Finch", "Barnaby", "Aunt Agatha", "Countess of Dumbleton", "The Reverend Dimbleby"],
        character_knowledge={
            "The Reverend Dimbleby": CharacterKnowledgeSpec(
                character_name="The Reverend Dimbleby",
                known_facts=["Countess declared Finch marrow a work of spiritual art"],
                forbidden_facts=["original marrow was squashed", "decoy is painted"],
            ),
            "Aunt Agatha": CharacterKnowledgeSpec(
                character_name="Aunt Agatha",
                known_facts=["Countess praised the marrow", "Reginald claims artistic motives"],
                forbidden_facts=["original marrow is hidden in conservatory"],
            ),
        },
        prop_states={
            "decoy marrow": PropStateSpec("decoy marrow", "displayed as Post-Impressionist art", ["eaten"]),
            "cucumber frame": PropStateSpec("cucumber frame", "shattered", ["gleaming intact"]),
        },
        open_threads=["Parish bulletin editorial", "Vicar's theological interest"],
        timeline_progression="Saturday Evening follows Saturday Afternoon (4:00 PM to 6:00 PM)",
        expected_callbacks=["boiled squash", "silver shears", "vital spiritual fumigating"],
        callbacks=[
            NarrativeCallback("cb_401", 3, "Countess declared marrow Post-Impressionist art", 4, "verbal_echo", "boiled squash", 1),
            NarrativeCallback("cb_402", 3, "Aunt Agatha brandished silver shears", 4, "physical_reaction", "silver shears", 2),
            NarrativeCallback("cb_403", 2, "Reginald claimed spiritual fumigating", 4, "verbal_echo", "vital spiritual fumigating", 3),
        ],
    )


def get_chapter_4_to_5_contract() -> ContinuityContract:
    """Canonical contract governing Chapter 4 -> Chapter 5 state validity."""
    return ContinuityContract(
        source_chapter=4,
        target_chapter=5,
        characters=["Lord Reginald Finch", "Barnaby", "Grimsby"],
        character_knowledge={
            "Grimsby": CharacterKnowledgeSpec(
                character_name="Grimsby",
                known_facts=["Rumors of extraordinary Finch specimen spreading in village"],
                forbidden_facts=["where the original marrow is buried", "Barnaby's exact plan"],
            ),
        },
        prop_states={
            "croquet mallet": PropStateSpec("croquet mallet", "ready for defense", []),
            "decoy marrow": PropStateSpec("decoy marrow", "still on conservatory plinth", []),
        },
        open_threads=["Rival espionage in shrubbery", "Protecting the conservatory"],
        timeline_progression="Saturday Twilight (7:00 PM to 9:00 PM)",
        expected_callbacks=["shattered cucumber frame", "boiled squash"],
        callbacks=[
            NarrativeCallback("cb_501", 1, "Cucumber frame was shattered", 5, "physical_reaction", "shattered cucumber frame", 1),
            NarrativeCallback("cb_502", 2, "Odor of boiled squash in conservatory", 5, "verbal_echo", "boiled squash", 2),
        ],
    )


def get_chapter_5_to_6_contract() -> ContinuityContract:
    """Canonical contract governing Chapter 5 -> Chapter 6 state validity."""
    return ContinuityContract(
        source_chapter=5,
        target_chapter=6,
        characters=["Lord Reginald Finch", "Barnaby"],
        character_knowledge={
            "Aunt Agatha": CharacterKnowledgeSpec(
                character_name="Aunt Agatha",
                known_facts=["Reginald has retired for the evening"],
                forbidden_facts=["midnight relocation in progress", "original marrow decomposing"],
            ),
        },
        prop_states={
            "burlap sack": PropStateSpec("burlap sack", "holding pungent liquefying original", []),
            "stained shoe": PropStateSpec("stained shoe", "worn during midnight garden operation", []),
        },
        open_threads=["Disposing of decomposing original", "Midnight stealth"],
        timeline_progression="Saturday Midnight (12:00 AM to 2:00 AM)",
        expected_callbacks=["burlap sack", "stained shoe", "silver shears"],
        callbacks=[
            NarrativeCallback("cb_601", 1, "Burlap sack concealing marrow", 6, "physical_reaction", "burlap sack", 1),
            NarrativeCallback("cb_602", 1, "Stained shoe with green marrow ooze", 6, "physical_reaction", "stained shoe", 2),
            NarrativeCallback("cb_603", 2, "Aunt Agatha's silver shears", 6, "verbal_echo", "silver shears", 3),
        ],
    )


def get_chapter_6_to_7_contract() -> ContinuityContract:
    """Canonical contract governing Chapter 6 -> Chapter 7 state validity."""
    return ContinuityContract(
        source_chapter=6,
        target_chapter=7,
        characters=["Lord Reginald Finch", "Barnaby", "Countess of Dumbleton", "Aunt Agatha", "Sir Archibald Sterling"],
        character_knowledge={
            "Sir Archibald Sterling": CharacterKnowledgeSpec(
                character_name="Sir Archibald Sterling",
                known_facts=["Press frenzy surrounding Finch specimen"],
                forbidden_facts=["original marrow buried in compost", "decoy constructed of squash and paint"],
            ),
        },
        prop_states={
            "decoy marrow": PropStateSpec("decoy marrow", "posed for press photographers", []),
            "tripod camera": PropStateSpec("tripod camera", "operating on terrace", []),
        },
        open_threads=["Society press arrival", "Sir Archibald's announced inquest"],
        timeline_progression="Sunday Morning (10:00 AM to 11:30 AM)",
        expected_callbacks=["Countess of Dumbleton", "stained shoe", "silver shears"],
        callbacks=[
            NarrativeCallback("cb_701", 3, "Countess champions Post-Impressionism", 7, "verbal_echo", "Countess of Dumbleton", 1),
            NarrativeCallback("cb_702", 6, "Reginald muddied his shoe in garden", 7, "physical_reaction", "stained shoe", 2),
            NarrativeCallback("cb_703", 2, "Agatha prepares ceremonial silver shears", 7, "verbal_echo", "silver shears", 3),
        ],
    )


def get_chapter_7_to_8_contract() -> ContinuityContract:
    """Canonical contract governing Chapter 7 -> Chapter 8 state validity."""
    return ContinuityContract(
        source_chapter=7,
        target_chapter=8,
        characters=["Lord Reginald Finch", "Barnaby", "Sir Archibald Sterling", "Aunt Agatha", "Countess of Dumbleton"],
        character_knowledge={
            "Sir Archibald Sterling": CharacterKnowledgeSpec(
                character_name="Sir Archibald Sterling",
                known_facts=["Rival Grimsby dropped notebook alleging fraud"],
                forbidden_facts=["Grimsby's notebook now held by Barnaby"],
            ),
        },
        prop_states={
            "brass calipers": PropStateSpec("brass calipers", "brought by Sir Archibald for measuring", []),
            "decoy marrow": PropStateSpec("decoy marrow", "under scrutiny on conservatory plinth", []),
        },
        open_threads=["The Royal Horticultural Inquest", "Calipers and scientific probes"],
        timeline_progression="Sunday Noon (12:00 PM to 1:30 PM)",
        expected_callbacks=["decoy marrow", "Countess of Dumbleton", "boiled squash"],
        callbacks=[
            NarrativeCallback("cb_801", 3, "Decoy marrow on central plinth", 8, "physical_reaction", "decoy marrow", 1),
            NarrativeCallback("cb_802", 3, "Countess of Dumbleton defense", 8, "verbal_echo", "Countess of Dumbleton", 2),
            NarrativeCallback("cb_803", 2, "Odor of boiled squash lingers", 8, "verbal_echo", "boiled squash", 3),
        ],
    )


def get_chapter_8_to_9_contract() -> ContinuityContract:
    """Canonical contract governing Chapter 8 -> Chapter 9 state validity."""
    return ContinuityContract(
        source_chapter=8,
        target_chapter=9,
        characters=["Lord Reginald Finch", "Barnaby", "Aunt Agatha", "Countess of Dumbleton", "Sir Archibald Sterling"],
        character_knowledge={
            "Aunt Agatha": CharacterKnowledgeSpec(
                character_name="Aunt Agatha",
                known_facts=["Scientific test suspended due to Grimsby notebook"],
                forbidden_facts=["decoy is liquefying from heat"],
            ),
        },
        prop_states={
            "toast racks": PropStateSpec("toast racks", "used as emergency cantilever props", []),
            "decoy marrow": PropStateSpec("decoy marrow", "softening dangerously under noon sun", []),
        },
        open_threads=["Heatwave inside glasshouse", "Reginald's impending confession"],
        timeline_progression="Sunday Afternoon (2:00 PM to 3:30 PM)",
        expected_callbacks=["decoy marrow", "silver shears", "shattered cucumber frame"],
        callbacks=[
            NarrativeCallback("cb_901", 8, "Decoy marrow under scrutiny", 9, "physical_reaction", "decoy marrow", 1),
            NarrativeCallback("cb_902", 2, "Agatha's silver shears", 9, "verbal_echo", "silver shears", 2),
            NarrativeCallback("cb_903", 1, "Shattered cucumber frame", 9, "verbal_echo", "shattered cucumber frame", 3),
        ],
    )


def get_chapter_9_to_10_contract() -> ContinuityContract:
    """Canonical contract governing Chapter 9 -> Chapter 10 state validity."""
    return ContinuityContract(
        source_chapter=9,
        target_chapter=10,
        characters=["Lord Reginald Finch", "Barnaby", "Aunt Agatha", "Countess of Dumbleton", "Sir Archibald Sterling"],
        character_knowledge={
            "All characters": CharacterKnowledgeSpec(
                character_name="All characters",
                known_facts=["The specimen has deflated dramatically into a puddle"],
                forbidden_facts=[],
            ),
        },
        prop_states={
            "grand gold cup": PropStateSpec("grand gold cup", "awarded on terrace dais", []),
            "silver shears": PropStateSpec("silver shears", "used for ceremonial victory ribbon cut", []),
        },
        open_threads=["Final gala judgment", "Triumph of Post-Impressionist Modernism"],
        timeline_progression="Sunday Gala Climax (4:00 PM to 5:30 PM)",
        expected_callbacks=["Countess of Dumbleton", "silver shears", "boiled squash"],
        callbacks=[
            NarrativeCallback("cb_1001", 3, "Countess aesthetic proclamation", 10, "verbal_echo", "Countess of Dumbleton", 1),
            NarrativeCallback("cb_1002", 2, "Agatha's silver shears", 10, "physical_reaction", "silver shears", 2),
            NarrativeCallback("cb_1003", 1, "Charleston green stain on rug", 10, "verbal_echo", "boiled squash", 3),
        ],
    )


def get_contract_for_transition(source_ch: int, target_ch: int) -> ContinuityContract:
    """Dispatches the canonical continuity contract for any chapter transition."""
    dispatch = {
        (1, 2): get_chapter_1_to_2_contract,
        (2, 3): get_chapter_2_to_3_contract,
        (3, 4): get_chapter_3_to_4_contract,
        (4, 5): get_chapter_4_to_5_contract,
        (5, 6): get_chapter_5_to_6_contract,
        (6, 7): get_chapter_6_to_7_contract,
        (7, 8): get_chapter_7_to_8_contract,
        (8, 9): get_chapter_8_to_9_contract,
        (9, 10): get_chapter_9_to_10_contract,
    }
    factory = dispatch.get((source_ch, target_ch))
    if not factory:
        raise ValueError(f"No canonical continuity contract defined for Chapter {source_ch} -> Chapter {target_ch}")
    return factory()

