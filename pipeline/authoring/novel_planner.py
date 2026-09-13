"""
Master Novel Planner & Long-Horizon Story Architecture (AI Author Studio Phase 7).

Manages:
- 10-Chapter Master Novel Architecture across 3-Act Structure
- Character Agency & Transformation Tracking (Progression of protagonist choices)
- Asymmetric Information State Matrix (Reader vs Character knowledge boundaries)
- Setup / Payoff Registry across the novel arc
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional

from AI_Author.pipeline.authoring.authoring_state import StoryBible, CharacterSpec


@dataclass
class AgencyMilestone:
    """Designated stage of a character's internal agency and active choice."""
    chapter_num: int
    agency_stance: str
    key_decision: str
    is_active_choice: bool = True


@dataclass
class CharacterAgencyArc:
    """Tracks a character's transformation from passive victim to active author of consequences."""
    character_name: str
    milestones: Dict[int, AgencyMilestone] = field(default_factory=dict)

    def get_milestone(self, chapter_num: int) -> Optional[AgencyMilestone]:
        return self.milestones.get(chapter_num)


@dataclass
class SetupPayoffItem:
    """A narrative thread seeded in Chapter M and resolved in Chapter N."""
    id: str
    seed_chapter: int
    seed_description: str
    target_payoff_chapter: int
    payoff_description: str
    status: str = "pending"  # pending, realized, subverted


@dataclass
class InformationFact:
    """A secret or factual proposition with designated character accessibility."""
    fact_id: str
    fact_summary: str
    known_by: List[str]
    hidden_from: List[str]


class InformationStateMatrix:
    """Tracks what each character (and reader) knows at each chapter boundary."""

    def __init__(self):
        self.facts: Dict[str, InformationFact] = {}

    def register_fact(self, fact_id: str, summary: str, known_by: List[str], hidden_from: List[str]) -> None:
        self.facts[fact_id] = InformationFact(
            fact_id=fact_id,
            fact_summary=summary,
            known_by=known_by,
            hidden_from=hidden_from,
        )

    def audit_dialogue_for_knowledge_breach(
        self,
        speaker: str,
        dialogue_text: str,
    ) -> List[str]:
        """Flags if a character speaks of a fact strictly hidden from them."""
        breaches = []
        speaker_lower = speaker.lower()
        for fact_id, fact in self.facts.items():
            if any(h.lower() in speaker_lower for h in fact.hidden_from):
                # Check for direct leakage of secret
                keywords = fact_id.replace("_", " ").split()
                if all(k in dialogue_text.lower() for k in keywords):
                    breaches.append(f"Character '{speaker}' leaked hidden secret '{fact.fact_summary}'")
        return breaches


class NovelPlanner:
    """Central planner coordinating 10-chapter story design, character arcs, and setup/payoffs."""

    def __init__(self):
        self.story_title = "The Hampshire Horticultural Conspiracy"
        self.premise = (
            "When Lord Reginald Finch accidentally pulverizes Aunt Agatha's prized 40-pound marrow with an "
            "ill-advised Charleston kick on the eve of the Hampshire Horticultural Gala, he and his deadpan butler "
            "Barnaby must stage an escalating series of deceptions to survive the scrutiny of formidable matriarchs, "
            "inquisitive vicars, and rival gardeners, accidentally inventing modern Post-Impressionist art."
        )
        self.agency_arcs: Dict[str, CharacterAgencyArc] = {}
        self.setup_payoff_registry: List[SetupPayoffItem] = []
        self.info_matrix = InformationStateMatrix()
        self._initialize_architecture()

    def _initialize_architecture(self) -> None:
        # 1. Reginald Agency Arc
        reg_arc = CharacterAgencyArc(character_name="Lord Reginald Finch")
        reg_arc.milestones = {
            1: AgencyMilestone(1, "Avoids responsibility", "Blames dance and begs Barnaby to bury the evidence", is_active_choice=False),
            2: AgencyMilestone(2, "Invents deception", "Concocts spiritual cleansing alibi to conceal odor", is_active_choice=True),
            3: AgencyMilestone(3, "Accepts accidental artistic identity", "Leans into Countess's Post-Impressionist verdict to dodge disinheritance", is_active_choice=True),
            4: AgencyMilestone(4, "Performs publicly", "Agrees to explain artistic theory to the Vicar", is_active_choice=True),
            5: AgencyMilestone(5, "Actively protects deception", "Physically guards the conservatory against rival gardener's espionage", is_active_choice=True),
            6: AgencyMilestone(6, "Makes a consequential choice", "Executes midnight operation to relocate liquefying original marrow", is_active_choice=True),
            7: AgencyMilestone(7, "Embraces the persona", "Welcomes national press with flamboyant avant-garde jargon", is_active_choice=True),
            8: AgencyMilestone(8, "Confronts exposure", "Defends his creative method against hostile scientific judging probes", is_active_choice=True),
            9: AgencyMilestone(9, "Chooses whether to confess", "Steps forward to take full blame when Aunt Agatha corners Barnaby", is_active_choice=True),
            10: AgencyMilestone(10, "Owns the consequence", "Accepts the Grand Gold Cup as founder of British Horticultural Modernism", is_active_choice=True),
        }
        self.agency_arcs["Lord Reginald Finch"] = reg_arc

        # 2. Setup / Payoff Registry
        self.setup_payoff_registry = [
            SetupPayoffItem("sp_01", 1, "Charleston green marrow stain on Persian rug", 10, "Celebrated as the inaugural canvas of British Vegetable Modernism"),
            SetupPayoffItem("sp_02", 1, "Punctured deflated marrow concealed in burlap", 6, "Must be exhumed and relocated at midnight due to summer heat"),
            SetupPayoffItem("sp_03", 2, "Aunt Agatha's brass magnifying glass", 8, "Used by Royal Judge to inspect the vegetable's painted rind"),
            SetupPayoffItem("sp_04", 2, "Odor of boiled squash permeating the parlour", 5, "Falsely explained as a secret Parisian organic fertilizer to Sir Archibald's spy"),
            SetupPayoffItem("sp_05", 3, "Countess declares decoy 'Post-Impressionist Art'", 4, "Vicar demands an urgent parish newsletter essay on modern gardening"),
            SetupPayoffItem("sp_06", 3, "Aunt Agatha's ceremonial silver shears", 10, "Used by the Countess to snip the ceremonial ribbon on the winning display"),
            SetupPayoffItem("sp_07", 5, "Rival gardener's stolen notebook", 8, "Presented as false evidence of rival sabotage during the inquest"),
            SetupPayoffItem("sp_08", 6, "Reginald loses stained shoe in muddy flowerbed", 7, "Nearly discovered by the Daily Mail photographer"),
        ]

        # 3. Information State Matrix
        self.info_matrix.register_fact(
            "original_marrow_destroyed",
            "The real 40-pound prize marrow was ruptured and destroyed",
            known_by=["Reader", "Lord Reginald Finch", "Barnaby"],
            hidden_from=["Aunt Agatha", "Countess of Dumbleton", "The Reverend Dimbleby", "Grimsby", "Sir Archibald Sterling"],
        )
        self.info_matrix.register_fact(
            "decoy_is_painted_vegetable",
            "The displayed specimen is a bizarrely painted decoy vegetable",
            known_by=["Reader", "Lord Reginald Finch", "Barnaby"],
            hidden_from=["Aunt Agatha", "Countess of Dumbleton", "The Reverend Dimbleby", "Grimsby", "Sir Archibald Sterling"],
        )
        self.info_matrix.register_fact(
            "boiled_squash_smell_source",
            "The foul odor stems from the rotting punctured marrow",
            known_by=["Reader", "Lord Reginald Finch", "Barnaby"],
            hidden_from=["Aunt Agatha", "Countess of Dumbleton", "The Reverend Dimbleby", "Sir Archibald Sterling"],
        )

    def get_bible(self) -> StoryBible:
        bible = StoryBible(
            title=self.story_title,
            premise=self.premise,
            setting="Hampshire Country Estate, Hampshire Horticultural Show, August 1926",
            timeline="Saturday 1:00 PM to Sunday 5:00 PM",
        )
        bible.add_character(CharacterSpec(
            name="Lord Reginald Finch",
            archetype="Aristocratic dandy",
            voice_cadence="Breathless, enthusiastic banter filled with sudden panics",
            core_vulnerability="Fear of social ruin and disinheritance",
            status_level=8,
            max_words_per_turn=25,
            catchphrases=["By Jove!", "Absolute dashed catastrophe!", "Old bean"],
        ))
        bible.add_character(CharacterSpec(
            name="Barnaby",
            archetype="Deadpan butler",
            voice_cadence="Austere laconic deadpan",
            core_vulnerability="Fastidious decorum",
            status_level=3,
            max_words_per_turn=12,
            catchphrases=["Indeed, my Lord.", "Undoubtedly so, my Lord."],
        ))
        bible.add_character(CharacterSpec(
            name="Aunt Agatha",
            archetype="Formidable matriarch",
            voice_cadence="Imperious commanding inquisition",
            core_vulnerability="Obsession with family propriety and horticultural supremacy",
            status_level=10,
            max_words_per_turn=25,
            catchphrases=["Do not mumble, Reginald!", "Preposterous nonsense!"],
        ))
        bible.add_character(CharacterSpec(
            name="Countess of Dumbleton",
            archetype="High society arbiter",
            voice_cadence="Haughty critical aristocratic disdain",
            core_vulnerability="Cultivating avant-garde cultural prestige",
            status_level=9,
            max_words_per_turn=20,
            catchphrases=["It is art!", "How dreadfully provincial."],
        ))
        bible.add_character(CharacterSpec(
            name="The Reverend Dimbleby",
            archetype="Inquisitive parish vicar",
            voice_cadence="Earnest, convoluted ecclesiastical sermonizing",
            core_vulnerability="Desperation to publish a popular moral tract",
            status_level=6,
            max_words_per_turn=25,
            catchphrases=["Heaven forefend!", "A parable in cucurbits!"],
        ))
        bible.add_character(CharacterSpec(
            name="Grimsby",
            archetype="Rival head gardener",
            voice_cadence="Gruff, suspicious Hampshire dialect",
            core_vulnerability="Bitter professional envy of Finch Hall",
            status_level=4,
            max_words_per_turn=18,
            catchphrases=["'Tis witchcraft, mark my words.", "No marrow grows like that."],
        ))
        bible.add_character(CharacterSpec(
            name="Sir Archibald Sterling",
            archetype="Chief Horticultural Inquest Judge",
            voice_cadence="Pedantic scientific skepticism",
            core_vulnerability="Blind faith in empirical measurement",
            status_level=9,
            max_words_per_turn=25,
            catchphrases=["Calipers do not lie!", "Remarkable anomaly!"],
        ))
        bible.important_objects = {
            "prize marrow": "The original 40-pound marrow, punctured and hidden beneath burlap.",
            "cucumber frame": "The shattered glass cucumber frame in the conservatory.",
            "burlap sack": "Garden sacking used to conceal the ruined marrow.",
            "silver shears": "Aunt Agatha's ceremonial shears for horticultural cuts.",
            "inspection glass": "Aunt Agatha's brass magnifying glass.",
            "stained shoe": "Reginald's footwear bearing green marrow ooze.",
            "decoy marrow": "A bizarrely painted vegetable meant to pass as Post-Impressionist art.",
            "calipers": "Sir Archibald's nickel-plated measuring calipers.",
            "parish bulletin": "The Vicar's weekly pamphlet containing the avant-garde editorial.",
        }
        return bible

    def enrich_blueprint_with_dramatic_functions(self, blueprint: Any) -> Any:
        """
        Enriches a ChapterBlueprint and its SceneBlueprints with full Phase 8 dramatic functions:
        - objective
        - opposition
        - character_choice
        - emotional_movement
        - information_asymmetry
        - thematic_function
        - irreversible_consequence
        - setup_payoff_relationship
        """
        ch_num = blueprint.chapter_num
        milestone = self.agency_arcs.get("Lord Reginald Finch", CharacterAgencyArc("")).get_milestone(ch_num)
        reg_choice = milestone.key_decision if milestone else "Confront the immediate crisis with reckless improvisation."

        # Relevant setups and payoffs for this chapter
        sp_items = [sp for sp in self.setup_payoff_registry if sp.seed_chapter == ch_num or sp.target_payoff_chapter == ch_num]
        sp_text = "; ".join([f"Seed/Payoff ({sp.id}): {sp.payoff_description if sp.target_payoff_chapter == ch_num else sp.seed_description}" for sp in sp_items])

        thematic_themes = {
            1: ("Appearance vs Reality", "Aristocratic vanity vs horticultural humiliation", "Panic -> Desperate bravado"),
            2: ("Sacrifice vs Self-Preservation", "Family decorum vs the unbearable stink of decay", "Smug certainty -> Rising dread"),
            3: ("Authenticity vs Pretense", "Tradition vs high-society avant-garde snobbery", "Bafflement -> Feigned genius"),
            4: ("Faith vs Speculation", "Parish orthodoxy vs bizarre aesthetic theories", "Reluctance -> Oratorical intoxication"),
            5: ("Espionage vs Loyalty", "Rival envy vs household solidarity", "Vigilance -> Tense confrontation"),
            6: ("Buried Sins vs Exposure", "The physical law of putrefaction vs aristocratic honor", "Stealthy confidence -> Clumsy disaster"),
            7: ("Fame vs Fraud", "National spotlight vs terror of imminent discovery", "Exhilaration -> Giddy entrapment"),
            8: ("Science vs Modernism", "Rigid empirical scrutiny vs unassailable aesthetic mystique", "Dread -> Defiant audacity"),
            9: ("Blame vs Protection", "Selfish survival vs noble loyalty to a servant", "Temptation to flee -> Stepping into the breach"),
            10: ("Accident vs Masterpiece", "High farce transformed into permanent triumph", "Anxious anticipation -> Unbounded vindication"),
        }

        theme_name, core_opposition, emo_move = thematic_themes.get(
            ch_num,
            ("Truth vs Pretension", "Social scrutiny", "Uncertainty -> Determination")
        )

        for s_idx, scene in enumerate(blueprint.scenes, 1):
            if not scene.opposition:
                scene.opposition = core_opposition
            if not scene.character_choice:
                scene.character_choice = reg_choice if s_idx == len(blueprint.scenes) else f"Reginald commits to {scene.scene_objective}."
            if not scene.emotional_movement:
                scene.emotional_movement = emo_move
            if not scene.information_asymmetry:
                scene.information_asymmetry = "Reginald and Barnaby conceal the destroyed marrow from guests and judges."
            if not scene.thematic_function:
                scene.thematic_function = f"Examines {theme_name} under comedic pressure."
            if not scene.irreversible_consequence:
                scene.irreversible_consequence = f"The web of deception deepens, binding characters irrevocably to Chapter {ch_num}'s outcome."
            if not scene.setup_payoff_relationship:
                scene.setup_payoff_relationship = sp_text or f"Sets up dramatic stakes for subsequent chapters."

        return blueprint

