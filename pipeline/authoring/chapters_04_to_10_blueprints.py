"""
Canonical Chapter Blueprints for Chapters 4 through 10 (AI Author Studio Phase 7).

Completes the 10-Chapter Master Arc for 'The Hampshire Horticultural Conspiracy'.
- Chapter 4: The Inquisitive Vicar
- Chapter 5: The Rival's Espionage
- Chapter 6: The Midnight Relocation
- Chapter 7: The Eve of the Midsummer Gala
- Chapter 8: The Royal Horticultural Inquest
- Chapter 9: The Liquefaction Crisis
- Chapter 10: The Masterpiece Triumph
"""

from __future__ import annotations

from typing import Dict
from AI_Author.pipeline.authoring.comic_blueprint import (
    ChapterBlueprint,
    SceneBlueprint,
    ComedicBeat,
)


def build_chapter_4_blueprint() -> ChapterBlueprint:
    """Chapter 4: The Inquisitive Vicar (Act II begins)."""
    s1 = SceneBlueprint(
        scene_id="ch4_sc1_parish_delegation",
        scene_number=1,
        title="The Parish Delegation",
        setting="The Morning Room",
        characters_present=["Lord Reginald Finch", "Barnaby", "The Reverend Dimbleby"],
        scene_objective="Stave off the Vicar's request for a theological lecture on the marrow.",
        comedic_opportunity="Dimbleby's piety colliding with Reginald's frantic artistic pretenses.",
        beats=[
            ComedicBeat(
                beat_id="ch4_s1_b1_parish_arrival",
                mechanism="VERBAL_WIT",
                beat_type="NARRATIVE_BEAT",
                objective="Vicar Dimbleby arrives clutching the parish bulletin.",
                setup="The Reverend Dimbleby flutters into the morning room like a startled crow.",
                escalation_trigger="He waves the parish bulletin, proclaiming Countess Dumbleton's report of a spiritual vegetable must be shared with the diocese.",
                payoff="Reginald chokes on his tea, stammering that his art is strictly ecumenical.",
                target_tokens=220,
                required_callback="boiled squash",
            ),
            ComedicBeat(
                beat_id="ch4_s1_b2_vicar_dialogue",
                mechanism="MISUNDERSTANDING",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Vicar quizzes Reginald on the moral symbolism of the crooked gourd.",
                setup="Dimbleby adjusts his spectacles and leans forward earnestly.",
                escalation_trigger="The Vicar asks if the asymmetrical curves signify original sin.",
                payoff="Barnaby solemnly interjects that the vegetable's posture represents penitence.",
                target_tokens=240,
                dialogue_participants=["The Reverend Dimbleby", "Lord Reginald Finch", "Barnaby"],
            ),
        ],
        props=["Parish Bulletin", "Porcelain Teacup"],
    )
    s2 = SceneBlueprint(
        scene_id="ch4_sc2_tactical_lecture",
        scene_number=2,
        title="The Avant-Garde Defense",
        setting="The Library",
        characters_present=["Lord Reginald Finch", "Barnaby", "Aunt Agatha", "The Reverend Dimbleby"],
        scene_objective="Prevent Aunt Agatha from discovering the Vicar's inquiry.",
        comedic_opportunity="Reginald improvising French aesthetic philosophy to baffle Agatha.",
        beats=[
            ComedicBeat(
                beat_id="ch4_s2_b1_agatha_entry",
                mechanism="STATUS_REVERSAL",
                beat_type="NARRATIVE_BEAT",
                objective="Aunt Agatha enters demanding to know why theology is being discussed in the library.",
                setup="Aunt Agatha marches in with the rustle of stiff silk and the aura of an approaching thunderstorm.",
                escalation_trigger="She demands to know if Reginald has been preaching heresy to the clergy.",
                payoff="Reginald launches into a breathless defense of modernism to stun her into silence.",
                target_tokens=220,
                required_callback="silver shears",
            ),
            ComedicBeat(
                beat_id="ch4_s2_b2_library_dialogue",
                mechanism="DEADPAN_REACTION",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Reginald and Barnaby convince Agatha that the Vicar is offering a county blessing.",
                setup="Agatha's eyes narrow suspiciously upon the Vicar's open notebook.",
                escalation_trigger="She asks why Finch Hall's vegetable requires liturgical intervention.",
                payoff="Barnaby observes that even humble squash benefits from church patronage.",
                target_tokens=240,
                dialogue_participants=["Aunt Agatha", "Lord Reginald Finch", "Barnaby"],
            ),
        ],
        props=["Leather-bound Encyclopedia", "Silver Shears"],
    )
    s3 = SceneBlueprint(
        scene_id="ch4_sc3_ecclesiastical_blessing",
        scene_number=3,
        title="The Vicar's Blessing",
        setting="The Front Hallway",
        characters_present=["Lord Reginald Finch", "Barnaby", "The Reverend Dimbleby"],
        scene_objective="Usher the Vicar out before he visits the conservatory.",
        comedic_opportunity="Reginald's relief as the Vicar pledges front-page diocese coverage.",
        beats=[
            ComedicBeat(
                beat_id="ch4_s3_b1_departure",
                mechanism="ESCALATION",
                beat_type="NARRATIVE_BEAT",
                objective="Reginald rushes Dimbleby to the carriage.",
                setup="Dimbleby pauses on the threshold, promising to write a 3,000-word treatise on the Finch Marrow.",
                escalation_trigger="A sudden draft from the conservatory carries a pungent whiff of ripening vegetable pulp.",
                payoff="Reginald quickly insists the smell is the aroma of monastic contemplation.",
                target_tokens=220,
                required_callback="vital spiritual fumigating",
            ),
            ComedicBeat(
                beat_id="ch4_s3_b2_porch_dialogue",
                mechanism="VERBAL_WIT",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Vicar bids a profound farewell to Reginald as the visionary dandy.",
                setup="Dimbleby shakes Reginald's hand vigorously at the front door.",
                escalation_trigger="The Vicar proclaims Hampshire is on the precipice of a spiritual awakening.",
                payoff="Barnaby offers the Vicar his umbrella, murmuring that rain is the only certainty.",
                target_tokens=230,
                dialogue_participants=["The Reverend Dimbleby", "Lord Reginald Finch", "Barnaby"],
            ),
        ],
        props=["Umbrella", "Carriage Gloves"],
    )
    return ChapterBlueprint(
        chapter_num=4,
        title="The Inquisitive Vicar",
        chapter_premise="The parish vicar seeks a theological lecture on the sacred marrow, threatening the deception.",
        scenes=[s1, s2, s3],
    )


def build_chapter_5_blueprint() -> ChapterBlueprint:
    """Chapter 5: The Rival's Espionage."""
    s1 = SceneBlueprint(
        scene_id="ch5_sc1_shrubbery_intruder",
        scene_number=1,
        title="Shadows in the Shrubbery",
        setting="The Outer Terrace and Shrubbery",
        characters_present=["Lord Reginald Finch", "Barnaby"],
        scene_objective="Investigate rustling sounds near the conservatory.",
        comedic_opportunity="Reginald's terrified reconnaissance armed only with a croquet mallet.",
        beats=[
            ComedicBeat(
                beat_id="ch5_s1_b1_stalking",
                mechanism="PHYSICAL_COMPLICATION",
                beat_type="NARRATIVE_BEAT",
                objective="Reginald stalks an intruder through the rhododendrons.",
                setup="Reginald creeps across the dewy turf gripping a brass-tipped croquet mallet.",
                escalation_trigger="He spots a pair of muddy corduroy trousers protruding from the hedge.",
                payoff="He pounces forward only to strike an iron sundial with a resounding gong.",
                target_tokens=220,
                required_callback="shattered cucumber frame",
            ),
            ComedicBeat(
                beat_id="ch5_s1_b2_mallet_dialogue",
                mechanism="DEADPAN_REACTION",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Barnaby critiques Reginald's military strategy.",
                setup="Barnaby appears silently beside the sundial carrying a brass flashlight.",
                escalation_trigger="Reginald insists the enemy has superior reconnaissance.",
                payoff="Barnaby remarks that croquet mallets rarely frighten experienced horticulturists.",
                target_tokens=240,
                dialogue_participants=["Lord Reginald Finch", "Barnaby"],
            ),
        ],
        props=["Croquet Mallet", "Sundial", "Flashlight"],
    )
    s2 = SceneBlueprint(
        scene_id="ch5_sc2_potting_shed_corner",
        scene_number=2,
        title="Cornered in the Potting Shed",
        setting="The Old Potting Shed",
        characters_present=["Lord Reginald Finch", "Barnaby", "Grimsby"],
        scene_objective="Interrogate Grimsby and protect the decoy's secret.",
        comedic_opportunity="Grimsby's sullen accusations countered by Reginald's outrageous bluffs.",
        beats=[
            ComedicBeat(
                beat_id="ch5_s2_b1_interrogation",
                mechanism="STATUS_REVERSAL",
                beat_type="NARRATIVE_BEAT",
                objective="Reginald corners Grimsby among the terracotta pots.",
                setup="Grimsby sneers from behind a pyramid of fertilizer sacks.",
                escalation_trigger="Grimsby claims Sir Archibald sent him to expose the 'paint and varnish fraud.'",
                payoff="Reginald declares the smell is rare Peruvian guano imported at vast expense.",
                target_tokens=220,
                required_callback="boiled squash",
            ),
            ComedicBeat(
                beat_id="ch5_s2_b2_grimsby_dialogue",
                mechanism="VERBAL_WIT",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Grimsby and Reginald exchange threats over county rules.",
                setup="Grimsby shakes a trowel at Reginald's silk waistcoat.",
                escalation_trigger="Grimsby warns that calipers will reveal the true hollow interior.",
                payoff="Barnaby notes that trespassing carries twelve months hard labor in Winchester gaol.",
                target_tokens=240,
                dialogue_participants=["Grimsby", "Lord Reginald Finch", "Barnaby"],
            ),
        ],
        props=["Garden Trowel", "Fertilizer Sack", "Terracotta Pots"],
    )
    s3 = SceneBlueprint(
        scene_id="ch5_sc3_stolen_notebook",
        scene_number=3,
        title="The Spy's Notebook",
        setting="The Potting Shed Threshold",
        characters_present=["Lord Reginald Finch", "Barnaby"],
        scene_objective="Examine the dropped evidence after Grimsby flees.",
        comedic_opportunity="Finding Grimsby's absurd notes on rival horticultural tactics.",
        beats=[
            ComedicBeat(
                beat_id="ch5_s3_b1_escape",
                mechanism="ESCALATION",
                beat_type="NARRATIVE_BEAT",
                objective="Grimsby scrambles over the garden wall, dropping his notebook.",
                setup="With a muffled curse, Grimsby vaults the brick wall into the apple orchard.",
                escalation_trigger="His battered leather notebook lands squarely in a pail of lime wash.",
                payoff="Barnaby fishes it out with tongs, declaring the espionage campaign successfully repelled.",
                target_tokens=220,
                required_callback="shattered cucumber frame",
            ),
            ComedicBeat(
                beat_id="ch5_s3_b2_inventory_dialogue",
                mechanism="DEADPAN_REACTION",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Reginald and Barnaby decipher Grimsby's espionage sketches.",
                setup="Reginald flips through damp pages covered in pencil sketches of marrow circumferences.",
                escalation_trigger="He discovers Sir Archibald has drawn a schematic diagram of Finch Hall's glasshouse.",
                payoff="Barnaby observes that the drawing flatters the estate's masonry.",
                target_tokens=240,
                dialogue_participants=["Lord Reginald Finch", "Barnaby"],
            ),
        ],
        props=["Gardener Notebook", "Tongs", "Lime Bucket"],
    )
    return ChapterBlueprint(
        chapter_num=5,
        title="The Rival's Espionage",
        chapter_premise="Sir Archibald's head gardener attempts espionage to steal Finch Hall's secret formula.",
        scenes=[s1, s2, s3],
    )


def build_chapter_6_blueprint() -> ChapterBlueprint:
    """Chapter 6: The Midnight Relocation."""
    s1 = SceneBlueprint(
        scene_id="ch6_sc1_summer_heat",
        scene_number=1,
        title="The Midnight Necessity",
        setting="The Conservatory Corridor",
        characters_present=["Lord Reginald Finch", "Barnaby"],
        scene_objective="Prepare for the midnight exhumation of the decomposing original marrow.",
        comedic_opportunity="Reginald dressed in smoking jacket and garden wellingtons.",
        beats=[
            ComedicBeat(
                beat_id="ch6_s1_b1_heat_crisis",
                mechanism="PHYSICAL_COMPLICATION",
                beat_type="NARRATIVE_BEAT",
                objective="Summer heat accelerates decomposition, forcing immediate midnight disposal.",
                setup="The grandfather clock strikes midnight as Hampshire swelters in an August heatwave.",
                escalation_trigger="The odor rising from beneath the burlap sack has become an active biological hazard.",
                payoff="Barnaby provides Reginald with garden spade and eau-de-cologne soaked handkerchief.",
                target_tokens=220,
                required_callback="burlap sack",
            ),
            ComedicBeat(
                beat_id="ch6_s1_b2_corridor_whispers",
                mechanism="DEADPAN_REACTION",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Reginald and Barnaby coordinate stealth rules.",
                setup="Reginald tests the weight of the garden spade in whispered agitation.",
                escalation_trigger="He fears Aunt Agatha's terrier might sound the midnight alarm.",
                payoff="Barnaby assures him that the terrier has already retired on cold cutlets.",
                target_tokens=230,
                dialogue_participants=["Lord Reginald Finch", "Barnaby"],
            ),
        ],
        props=["Garden Spade", "Scented Handkerchief", "Burlap Sack"],
    )
    s2 = SceneBlueprint(
        scene_id="ch6_sc2_stealth_lawn",
        scene_number=2,
        title="Stealth Across the Moonlit Lawn",
        setting="The South Lawn",
        characters_present=["Lord Reginald Finch", "Barnaby"],
        scene_objective="Transport the liquefying original marrow to the compost heap.",
        comedic_opportunity="Two figures carrying a soggy burlap sack like a gangland corpse.",
        beats=[
            ComedicBeat(
                beat_id="ch6_s2_b1_lawn_transport",
                mechanism="DRAMATIC_IRONY",
                beat_type="NARRATIVE_BEAT",
                objective="Reginald and Barnaby navigate moonlight and creaky lawn furniture.",
                setup="They hoist the sagging 40-pound parcel between two sturdy ash poles.",
                escalation_trigger="A sudden light flickers in Aunt Agatha's second-floor bedchamber window.",
                payoff="Both men freeze in rigid stillness, disguised as neoclassical lawn statues.",
                target_tokens=220,
                required_callback="stained shoe",
            ),
            ComedicBeat(
                beat_id="ch6_s2_b2_statue_dialogue",
                mechanism="VERBAL_WIT",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Whispered banter while pretending to be statues.",
                setup="Reginald balances on one leg, his stained shoe suspended over a birdbath.",
                escalation_trigger="He asks Barnaby which mythological figure he currently resembles.",
                payoff="Barnaby suggests Mercury in flight, or perhaps a heron with indigestion.",
                target_tokens=240,
                dialogue_participants=["Lord Reginald Finch", "Barnaby"],
            ),
        ],
        props=["Ash Poles", "Birdbath", "Burlap Parcel"],
    )
    s3 = SceneBlueprint(
        scene_id="ch6_sc3_burial_compost",
        scene_number=3,
        title="The Rhododendron Internment",
        setting="The Far Shrubbery and Compost Pit",
        characters_present=["Lord Reginald Finch", "Barnaby"],
        scene_objective="Inter the remains and return before dawn.",
        comedic_opportunity="Reginald's funeral oration for the ruined vegetable.",
        beats=[
            ComedicBeat(
                beat_id="ch6_s3_b1_interment",
                mechanism="ESCALATION",
                beat_type="NARRATIVE_BEAT",
                objective="The parcel is buried deep beneath three feet of peat moss.",
                setup="Spadefuls of rich Hampshire loam fly into the darkness.",
                escalation_trigger="Reginald loses his silk evening slipper in the sticky clay.",
                payoff="They stamp down the turf just as the morning roosters begin to crow.",
                target_tokens=220,
                required_callback="silver shears",
            ),
            ComedicBeat(
                beat_id="ch6_s3_b2_graveside_dialogue",
                mechanism="STATUS_REVERSAL",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Reginald and Barnaby deliver the final comedic epitaph.",
                setup="Reginald leans exhausted on his spade, covered in dewy moss.",
                escalation_trigger="He wonders if the ghost of the marrow will haunt the dining room.",
                payoff="Barnaby murmurs that vegetable spirits are known for their quiet forbearance.",
                target_tokens=230,
                dialogue_participants=["Lord Reginald Finch", "Barnaby"],
            ),
        ],
        props=["Spade", "Peat Sacks", "Lost Slipper"],
    )
    return ChapterBlueprint(
        chapter_num=6,
        title="The Midnight Relocation",
        chapter_premise="The summer heat forces Reginald and Barnaby into a midnight operation to exhume and bury the decomposing original.",
        scenes=[s1, s2, s3],
    )


def build_chapter_7_blueprint() -> ChapterBlueprint:
    """Chapter 7: The Eve of the Midsummer Gala."""
    s1 = SceneBlueprint(
        scene_id="ch7_sc1_press_arrival",
        scene_number=1,
        title="Fleet Street in Hampshire",
        setting="The Gravel Driveway",
        characters_present=["Lord Reginald Finch", "Barnaby", "Countess of Dumbleton"],
        scene_objective="Manage the arrival of the county press and society photographers.",
        comedic_opportunity="Reginald basking in sudden avant-garde celebrity.",
        beats=[
            ComedicBeat(
                beat_id="ch7_s1_b1_automobiles",
                mechanism="VERBAL_WIT",
                beat_type="NARRATIVE_BEAT",
                objective="Motor cars deposit reporters eager to view the Post-Impressionist Marrow.",
                setup="Shiny Daimlers and Austins crunch up the gravel driveway under yellow canvas bunting.",
                escalation_trigger="A photographer from the *Daily Mail* sets up a wooden tripod and magnesium flash powder.",
                payoff="The Countess commands the press to behold England's green revolution.",
                target_tokens=220,
                required_callback="Countess of Dumbleton",
            ),
            ComedicBeat(
                beat_id="ch7_s1_b2_press_dialogue",
                mechanism="DEADPAN_REACTION",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Countess instructs reporters on how to write about Finch Hall.",
                setup="The Countess adjusts her fur stole and addresses the notebooks.",
                escalation_trigger="She warns that conventional vegetable criticism is utterly forbidden.",
                payoff="Barnaby distributes cucumber sandwiches with robotic precision.",
                target_tokens=240,
                dialogue_participants=["Countess of Dumbleton", "Lord Reginald Finch", "Barnaby"],
            ),
        ],
        props=["Tripod Camera", "Flash Powder", "Silver Sandwich Tray"],
    )
    s2 = SceneBlueprint(
        scene_id="ch7_sc2_photo_pose",
        scene_number=2,
        title="The Photographic Ordeal",
        setting="The Conservatory Steps",
        characters_present=["Lord Reginald Finch", "Aunt Agatha", "Countess of Dumbleton"],
        scene_objective="Pose with the painted decoy without exposing its artificial texture.",
        comedic_opportunity="Reginald concealing his mud-stained ankle while striking artistic poses.",
        beats=[
            ComedicBeat(
                beat_id="ch7_s2_b1_flash_bang",
                mechanism="PHYSICAL_COMPLICATION",
                beat_type="NARRATIVE_BEAT",
                objective="The magnesium flash explodes, nearly blinding the assembled aristocrats.",
                setup="Reginald poses beside the decoy marrow with an expression of tortured genius.",
                escalation_trigger="The magnesium flash erupts with a deafening bang and a cloud of white smoke.",
                payoff="Aunt Agatha coughs violently, demanding that the smoke be driven from her conservatory.",
                target_tokens=220,
                required_callback="stained shoe",
            ),
            ComedicBeat(
                beat_id="ch7_s2_b2_smoke_dialogue",
                mechanism="MISUNDERSTANDING",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Agatha suspects the flash was a trick to conceal flaws.",
                setup="Agatha fans away white smoke with her ceremonial fan.",
                escalation_trigger="She demands to know why Reginald is standing on one foot behind the potted palm.",
                payoff="Reginald claims it is the posture recommended by Parisian sculptor Rodin.",
                target_tokens=240,
                dialogue_participants=["Aunt Agatha", "Lord Reginald Finch", "Countess of Dumbleton"],
            ),
        ],
        props=["Camera Flash", "Lace Fan", "Potted Palm"],
    )
    s3 = SceneBlueprint(
        scene_id="ch7_sc3_inquest_herald",
        scene_number=3,
        title="The Herald of the Inquest",
        setting="The Grand Vestibule",
        characters_present=["Lord Reginald Finch", "Barnaby", "Sir Archibald Sterling"],
        scene_objective="Confront Sir Archibald Sterling's announcement of a formal inquest.",
        comedic_opportunity="Scientific pedantry meeting aristocratic defiance.",
        beats=[
            ComedicBeat(
                beat_id="ch7_s3_b1_sterling_entry",
                mechanism="STATUS_REVERSAL",
                beat_type="NARRATIVE_BEAT",
                objective="Sir Archibald Sterling arrives with brass calipers and formal scroll.",
                setup="Sir Archibald Sterling marches into the vestibule like a general delivering an ultimatum.",
                escalation_trigger="He displays the Royal Horticultural Society's silver seals of examination.",
                payoff="He declares that tomorrow at noon, every millimeter of the Finch specimen will undergo scientific audit.",
                target_tokens=220,
                required_callback="silver shears",
            ),
            ComedicBeat(
                beat_id="ch7_s3_b2_sterling_dialogue",
                mechanism="VERBAL_WIT",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Reginald and Archibald trade barbs over science versus art.",
                setup="Sterling taps his caliper against his palm with mathematical precision.",
                escalation_trigger="Sterling insists that chlorophyll cannot abide cubist geometry.",
                payoff="Barnaby presents Sterling's hat, remarking that science should never miss the evening train.",
                target_tokens=240,
                dialogue_participants=["Sir Archibald Sterling", "Lord Reginald Finch", "Barnaby"],
            ),
        ],
        props=["Brass Calipers", "Society Scroll", "Top Hat"],
    )
    return ChapterBlueprint(
        chapter_num=7,
        title="The Eve of the Midsummer Gala",
        chapter_premise="Fleet Street press arrives to photograph the Post-Impressionist marrow, followed by Sir Archibald's inquest threat.",
        scenes=[s1, s2, s3],
    )


def build_chapter_8_blueprint() -> ChapterBlueprint:
    """Chapter 8: The Royal Horticultural Inquest (Act III begins)."""
    s1 = SceneBlueprint(
        scene_id="ch8_sc1_convening_calipers",
        scene_number=1,
        title="The Convening of the Calipers",
        setting="The Conservatory",
        characters_present=["Lord Reginald Finch", "Barnaby", "Aunt Agatha", "Sir Archibald Sterling"],
        scene_objective="Survive the preliminary scientific inspection.",
        comedic_opportunity="Sterling's measuring instruments versus Reginald's dramatic obstruction.",
        beats=[
            ComedicBeat(
                beat_id="ch8_s1_b1_caliper_measure",
                mechanism="PHYSICAL_COMPLICATION",
                beat_type="NARRATIVE_BEAT",
                objective="Sterling applies brass calipers to the decoy's painted surface.",
                setup="Sir Archibald lays velvet-lined cases of nickel calipers across the garden bench.",
                escalation_trigger="He brings the cold metal jaws against the decoy's lopsided flank.",
                payoff="Reginald gasps dramatically, crying that contact with cold steel disrupts the vegetable's aura.",
                target_tokens=220,
                required_callback="decoy marrow",
            ),
            ComedicBeat(
                beat_id="ch8_s1_b2_caliper_dialogue",
                mechanism="DEADPAN_REACTION",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Aunt Agatha and Sterling debate vegetable ethics.",
                setup="Aunt Agatha peers through her inspection glass at Sterling's work.",
                escalation_trigger="Sterling declares the rind exhibits unnatural structural density.",
                payoff="Barnaby remarks that Finch Hall produce has always possessed extraordinary fortitude.",
                target_tokens=240,
                dialogue_participants=["Sir Archibald Sterling", "Aunt Agatha", "Barnaby"],
            ),
        ],
        props=["Brass Calipers", "Velvet Instrument Case", "Inspection Glass"],
    )
    s2 = SceneBlueprint(
        scene_id="ch8_sc2_chemical_probe",
        scene_number=2,
        title="The Threat of the Acid Test",
        setting="The Conservatory Bench",
        characters_present=["Lord Reginald Finch", "Barnaby", "Sir Archibald Sterling", "Countess of Dumbleton"],
        scene_objective="Prevent Sterling from injecting chemical probe into the vegetable.",
        comedic_opportunity="Countess physically shielding the gourd with her parasol.",
        beats=[
            ComedicBeat(
                beat_id="ch8_s2_b1_acid_needle",
                mechanism="STATUS_REVERSAL",
                beat_type="NARRATIVE_BEAT",
                objective="Sterling draws a long copper syringe for internal sap sampling.",
                setup="Sterling fills a syringe with testing reagent to extract internal marrow tissue.",
                escalation_trigger="The Countess sweeps forward, slamming her silk parasol down between needle and rind.",
                payoff="She threatens to strike Sterling off every guest list from Belgravia to Biarritz.",
                target_tokens=220,
                required_callback="Countess of Dumbleton",
            ),
            ComedicBeat(
                beat_id="ch8_s2_b2_parasol_dialogue",
                mechanism="VERBAL_WIT",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Countess and Sterling clash in high-society fury.",
                setup="The Countess's plumage quivers in magnificent outrage.",
                escalation_trigger="Sterling insists the Royal Charter requires empirical proof.",
                payoff="Reginald declares that piercing the skin would murder an artistic soul.",
                target_tokens=240,
                dialogue_participants=["Countess of Dumbleton", "Sir Archibald Sterling", "Lord Reginald Finch"],
            ),
        ],
        props=["Copper Syringe", "Silk Parasol", "Reagent Bottle"],
    )
    s3 = SceneBlueprint(
        scene_id="ch8_sc3_notebook_counterstroke",
        scene_number=3,
        title="The Notebook Counterstroke",
        setting="The Conservatory Threshold",
        characters_present=["Lord Reginald Finch", "Barnaby", "Sir Archibald Sterling"],
        scene_objective="Turn the tables on Sterling using Grimsby's dropped spy notebook.",
        comedic_opportunity="Accusing the judge's own head gardener of criminal sabotage.",
        beats=[
            ComedicBeat(
                beat_id="ch8_s3_b1_notebook_reveal",
                mechanism="ESCALATION",
                beat_type="NARRATIVE_BEAT",
                objective="Barnaby presents Grimsby's muddy notebook to Sterling.",
                setup="Barnaby steps forward with a silver salver bearing the recovered evidence.",
                escalation_trigger="Sterling recognizes his own gardener's handwriting plotting to infiltrate Finch Hall.",
                payoff="Sterling turns pale as Reginald demands a formal apology for industrial sabotage.",
                target_tokens=220,
                required_callback="boiled squash",
            ),
            ComedicBeat(
                beat_id="ch8_s3_b2_apology_dialogue",
                mechanism="DEADPAN_REACTION",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Sterling backs down under threat of public scandal.",
                setup="Sterling clutches his forehead in sudden mortification.",
                escalation_trigger="He promises to suspend all chemical testing until the final gala judging.",
                payoff="Barnaby inquires if Sir Archibald would care for a sedative restorative.",
                target_tokens=230,
                dialogue_participants=["Sir Archibald Sterling", "Lord Reginald Finch", "Barnaby"],
            ),
        ],
        props=["Silver Salver", "Grimsby Notebook"],
    )
    return ChapterBlueprint(
        chapter_num=8,
        title="The Royal Horticultural Inquest",
        chapter_premise="Sir Archibald Sterling convenes the scientific inquest with calipers and acid probes.",
        scenes=[s1, s2, s3],
    )


def build_chapter_9_blueprint() -> ChapterBlueprint:
    """Chapter 9: The Liquefaction Crisis."""
    s1 = SceneBlueprint(
        scene_id="ch9_sc1_noon_heat",
        scene_number=1,
        title="Ninety-Five in the Glasshouse",
        setting="The Conservatory",
        characters_present=["Lord Reginald Finch", "Barnaby"],
        scene_objective="Contain the physical collapse of the painted decoy under noon sun.",
        comedic_opportunity="Frantic culinary repairs using starch, varnish, and ice blocks.",
        beats=[
            ComedicBeat(
                beat_id="ch9_s1_b1_melting_decoy",
                mechanism="PHYSICAL_COMPLICATION",
                beat_type="NARRATIVE_BEAT",
                objective="The sun causes the decoy's painted shell to soften and droop.",
                setup="The noon sun beats mercilessly through the glass roof, turning the conservatory into a furnace.",
                escalation_trigger="The decoy marrow develops a conspicuous, tragic sag along its left flank.",
                payoff="Reginald frantically props up the sagging belly with a pair of silver toast racks.",
                target_tokens=220,
                required_callback="decoy marrow",
            ),
            ComedicBeat(
                beat_id="ch9_s1_b2_toastrack_dialogue",
                mechanism="DEADPAN_REACTION",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Barnaby critiques Reginald's emergency engineering.",
                setup="Reginald adjusts the toast racks with manic urgency.",
                escalation_trigger="He claims toast racks provide the optimal structural cantilever.",
                payoff="Barnaby observes that butter knives might offer additional reinforcement.",
                target_tokens=230,
                dialogue_participants=["Lord Reginald Finch", "Barnaby"],
            ),
        ],
        props=["Silver Toast Racks", "Ice Pail", "Butter Knives"],
    )
    s2 = SceneBlueprint(
        scene_id="ch9_sc2_reginald_choice",
        scene_number=2,
        title="Reginald's Consequential Choice",
        setting="The Conservatory Ante-Room",
        characters_present=["Lord Reginald Finch", "Barnaby", "Aunt Agatha"],
        scene_objective="Face Aunt Agatha's final confrontation; Reginald chooses honesty to protect Barnaby.",
        comedic_opportunity="Reginald's noble self-sacrifice undermined by absurd circumstances.",
        beats=[
            ComedicBeat(
                beat_id="ch9_s2_b1_agatha_trap",
                mechanism="STATUS_REVERSAL",
                beat_type="NARRATIVE_BEAT",
                objective="Aunt Agatha corners Barnaby, demanding to know the truth of the smell.",
                setup="Aunt Agatha looms over Barnaby with the majesty of a Roman emperor.",
                escalation_trigger="She accuses Barnaby of negligence and threatens his dismissal without references.",
                payoff="Reginald steps boldly forward, shouting that he alone is the culprit and architect of disaster.",
                target_tokens=220,
                required_callback="silver shears",
            ),
            ComedicBeat(
                beat_id="ch9_s2_b2_confession_dialogue",
                mechanism="VERBAL_WIT",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Reginald confesses his Charleston accident to Agatha.",
                setup="Reginald squares his shoulders with unprecedented aristocratic courage.",
                escalation_trigger="He admits the original marrow was squashed during a vigorous dance step.",
                payoff="Agatha stares at him in stunned silence before demanding a complete demonstration.",
                target_tokens=240,
                dialogue_participants=["Lord Reginald Finch", "Aunt Agatha", "Barnaby"],
            ),
        ],
        props=["Silver Shears", "Pocket Watch"],
    )
    s3 = SceneBlueprint(
        scene_id="ch9_sc3_premature_pop",
        scene_number=3,
        title="The Pop Heard Round Hampshire",
        setting="The Conservatory Central Plinth",
        characters_present=["Lord Reginald Finch", "Barnaby", "Aunt Agatha", "Countess of Dumbleton", "Sir Archibald Sterling"],
        scene_objective="The decoy deflates right as the Countess and judges enter for the grand unveiling.",
        comedic_opportunity="Total physical catastrophe turning into aesthetic drama.",
        beats=[
            ComedicBeat(
                beat_id="ch9_s3_b1_deflation",
                mechanism="ESCALATION",
                beat_type="NARRATIVE_BEAT",
                objective="The toast racks slip and the decoy collapses with a squelch.",
                setup="The double doors open as the entire Gala committee streams into the room.",
                escalation_trigger="With a sudden hiss of escaping steam, the decoy deflates into a flat, colorful pancake.",
                payoff="A gasp of horror ripples through the room, followed by absolute, breathless silence.",
                target_tokens=220,
                required_callback="shattered cucumber frame",
            ),
            ComedicBeat(
                beat_id="ch9_s3_b2_gasp_dialogue",
                mechanism="DEADPAN_REACTION",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Characters react to the flat vegetable.",
                setup="The judges freeze in horror around the flattened specimen.",
                escalation_trigger="Sir Archibald Sterling raises his finger to disqualify Finch Hall for eternity.",
                payoff="Barnaby solemnly steps forward and announces the performance is now complete.",
                target_tokens=240,
                dialogue_participants=["Sir Archibald Sterling", "Countess of Dumbleton", "Barnaby"],
            ),
        ],
        props=["Toast Racks", "Plinth", "Gala Committee Badges"],
    )
    return ChapterBlueprint(
        chapter_num=9,
        title="The Liquefaction Crisis",
        chapter_premise="Under the scorching noon sun, the painted decoy begins to melt, forcing Reginald to make a consequential choice.",
        scenes=[s1, s2, s3],
    )


def build_chapter_10_blueprint() -> ChapterBlueprint:
    """Chapter 10: The Masterpiece Triumph (The Grand Finale)."""
    s1 = SceneBlueprint(
        scene_id="ch10_sc1_aesthetic_epiphany",
        scene_number=1,
        title="The Countess's Epiphany",
        setting="The Conservatory",
        characters_present=["Lord Reginald Finch", "Barnaby", "Aunt Agatha", "Countess of Dumbleton", "Sir Archibald Sterling"],
        scene_objective="Countess reframes the deflated vegetable as supreme modern art.",
        comedic_opportunity="Snobbery triumphing over physical failure.",
        beats=[
            ComedicBeat(
                beat_id="ch10_s1_b1_swoon",
                mechanism="STATUS_REVERSAL",
                beat_type="NARRATIVE_BEAT",
                objective="Countess Dumbleton is struck by divine aesthetic inspiration.",
                setup="The Countess raises her lorgnette to the deflated, colorful puddle of squash.",
                escalation_trigger="Instead of disgust, tears of aesthetic ecstasy well in her eyes.",
                payoff="She proclaims the deliberate collapse the greatest critique of bourgeois horticulture in Europe.",
                target_tokens=220,
                required_callback="Countess of Dumbleton",
            ),
            ComedicBeat(
                beat_id="ch10_s1_b2_swoon_dialogue",
                mechanism="VERBAL_WIT",
                beat_type="DIALOGUE_EXCHANGE",
                objective="The Countess browbeats Sir Archibald into surrender.",
                setup="The Countess towers over Sir Archibald Sterling.",
                escalation_trigger="She dares him to admit his calipers lack the soul to measure genius.",
                payoff="Sterling blinks rapidly, nervously conceding that the emotional impact is undeniable.",
                target_tokens=240,
                dialogue_participants=["Countess of Dumbleton", "Sir Archibald Sterling", "Aunt Agatha"],
            ),
        ],
        props=["Lorgnette", "Linen Handkerchief"],
    )
    s2 = SceneBlueprint(
        scene_id="ch10_sc2_ribbon_snip",
        scene_number=2,
        title="The Snip of the Silver Shears",
        setting="The Grand Terrace Plinth",
        characters_present=["Lord Reginald Finch", "Barnaby", "Aunt Agatha", "Countess of Dumbleton"],
        scene_objective="Aunt Agatha performs the ceremonial victory ribbon-cutting.",
        comedic_opportunity="Agatha embracing modern art to claim the county trophy.",
        beats=[
            ComedicBeat(
                beat_id="ch10_s2_b1_shears_cut",
                mechanism="ESCALATION",
                beat_type="NARRATIVE_BEAT",
                objective="Aunt Agatha cuts the victory ribbon with her silver shears.",
                setup="The brass band on the lawn strikes up 'Rule Britannia' as the crowd cheers.",
                escalation_trigger="Aunt Agatha mounts the dais, raising her polished silver shears to the August sun.",
                payoff="She snips the blue ribbon, officially christening Finch Hall as the birthplace of Modernist Gardening.",
                target_tokens=220,
                required_callback="silver shears",
            ),
            ComedicBeat(
                beat_id="ch10_s2_b2_agatha_triumph_dialogue",
                mechanism="STATUS_REVERSAL",
                beat_type="DIALOGUE_EXCHANGE",
                objective="Agatha forgives Reginald and claims credit for his genius.",
                setup="Agatha turns to Reginald with majestic pride.",
                escalation_trigger="She announces to the county that she nurtured his artistic rebellion from infancy.",
                payoff="Reginald bows deeply, murmuring that inspiration struck with his very first Charleston.",
                target_tokens=240,
                dialogue_participants=["Aunt Agatha", "Lord Reginald Finch", "Barnaby"],
            ),
        ],
        props=["Silver Shears", "Blue Silk Ribbon", "Brass Band Bugle"],
    )
    s3 = SceneBlueprint(
        scene_id="ch10_sc3_grand_gold_cup",
        scene_number=3,
        title="The Grand Gold Cup",
        setting="The Grand Terrace",
        characters_present=["Lord Reginald Finch", "Barnaby", "Countess of Dumbleton"],
        scene_objective="Final toast and resolution of the novel arc.",
        comedic_opportunity="Barnaby serving champagne as Reginald drinks from the championship trophy.",
        beats=[
            ComedicBeat(
                beat_id="ch10_s3_b1_trophy_toast",
                mechanism="VERBAL_WIT",
                beat_type="NARRATIVE_BEAT",
                objective="Reginald drinks champagne from the Hampshire Grand Gold Cup.",
                setup="The enormous gilded trophy gleams in Reginald's hands as photographers ignite flash powder.",
                escalation_trigger="The green Charleston stain on the parlour rug is officially marked with a brass heritage plaque.",
                payoff="Reginald realizes that by failing completely, he has achieved immortal social victory.",
                target_tokens=220,
                required_callback="boiled squash",
            ),
            ComedicBeat(
                beat_id="ch10_s3_b2_final_dialogue",
                mechanism="DEADPAN_REACTION",
                beat_type="DIALOGUE_EXCHANGE",
                objective="The final exchange between master and butler.",
                setup="Reginald gazes over the cheering lawn with a serene smile.",
                escalation_trigger="He asks Barnaby what vegetable they should revolutionize for next year's competition.",
                payoff="Barnaby softly suggests that carrots require far less dancing.",
                target_tokens=230,
                dialogue_participants=["Lord Reginald Finch", "Barnaby"],
            ),
        ],
        props=["Grand Gold Cup", "Champagne Flute", "Heritage Plaque"],
    )
    return ChapterBlueprint(
        chapter_num=10,
        title="The Masterpiece Triumph",
        chapter_premise="The deflated decoy is proclaimed a triumph of Dadaist modern art, securing Finch Hall's victory.",
        scenes=[s1, s2, s3],
    )


CHAPTER_BLUEPRINTS: Dict[int, ChapterBlueprint] = {
    4: build_chapter_4_blueprint(),
    5: build_chapter_5_blueprint(),
    6: build_chapter_6_blueprint(),
    7: build_chapter_7_blueprint(),
    8: build_chapter_8_blueprint(),
    9: build_chapter_9_blueprint(),
    10: build_chapter_10_blueprint(),
}
