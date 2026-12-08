from AI_Author.pipeline.authoring.story_planner import StoryPlanner, _clean_title, describe
from AI_Author.pipeline.authoring.story_spec import check_story

CAST = ["Mayor Pumble", "Beatrice", "Grumbles"]


class FakeLLM:
    """Returns canned planner replies, including the slips small models make."""

    def __init__(self):
        self.calls = []

    def generate_json(self, system_prompt, user_prompt, schema, **kw):
        self.calls.append((user_prompt, schema))
        props = schema["properties"]
        if "cast" in props:
            return {
                "title": "The Sourdough Affair",
                "setting": "A small town",
                "timeline": "One weekend",
                "theme": {"central_question": "Q?", "thesis": "T", "antithesis": "A", "motif": "M"},
                "cast": [
                    {"name": n, "archetype": "x", "voice": "v", "vulnerability": "w", "status": 5,
                     "catchphrases": [], "contradiction": ""}
                    for n in CAST + ["Mayor Pumble "]  # duplicate with stray space
                ],
                "objects": [{"name": "jar", "description": "The starter jar"}],
                "running_jokes": ["The starter seems to listen"],
            }
        if "chapters" in props:
            n = props["chapters"]["minItems"]
            return {"chapters": [
                {"title": f"Chapter {i + 1}: Part {i + 1}", "premise": "Things go wrong.", "secrets": [],
                 "callbacks": [], "characters": CAST}
                for i in range(n)
            ]}
        scenes = props["scenes"]["minItems"]
        beats = props["scenes"]["items"]["properties"]["beats"]["minItems"]
        return {"scenes": [
            {
                "title": f"Scene {j + 1}: Scene {j + 1}: Trouble",
                "setting": "Kitchen",
                "characters": ["Mayor Pumble"],  # slip: dialogue speakers missing from the scene
                "objective": "Hide the jar", "comic_opportunity": "c", "opposition": "o", "choice": "c",
                "emotional_movement": "e", "consequence": "c", "props": ["jar"],
                "beats": [
                    {"mechanism": "VERBAL_WIT" if k % 2 else "ESCALATION",
                     "type": "dialogue" if k % 2 else "narrative",
                     "objective": "o", "setup": "s", "escalation": "e", "payoff": "p",
                     "participants": ["Mayor Pumble", "Grumbles"] if k % 2 else ["Beatrice"]}
                    for k in range(beats)
                ],
            }
            for j in range(scenes)
        ]}


def test_plan_builds_a_valid_story_and_repairs_model_slips():
    llm = FakeLLM()
    spec = StoryPlanner(llm, log=lambda *_: None).plan(
        "A mayor hides a sourdough starter.", chapters=3, scenes_per_chapter=2, beats_per_scene=4
    )
    assert len(llm.calls) == 1 + 1 + 3
    assert list(spec.bible.characters) == CAST  # duplicate removed
    assert len(spec.chapters) == 3
    scene = spec.chapters[0].scenes[0]
    assert scene.title == "Trouble" and spec.chapters[1].title == "Part 2"
    assert "Grumbles" in scene.characters_present  # speaker added to the scene
    narrative = [b for b in scene.beats if b.beat_type == "NARRATIVE_BEAT"]
    assert all(b.dialogue_participants == [] for b in narrative)
    assert check_story(spec)[0] == []
    assert "3 chapters" in describe(spec)


def test_chapter_prompts_carry_story_so_far():
    llm = FakeLLM()
    StoryPlanner(llm, log=lambda *_: None).plan("premise", chapters=2, scenes_per_chapter=1, beats_per_scene=2)
    last_prompt = llm.calls[-1][0]
    assert "STORY SO FAR" in last_prompt and "This is the final chapter." in last_prompt


def test_clean_title():
    assert _clean_title("Scene 1: Scene 1: The Fiasco") == "The Fiasco"
    assert _clean_title("Plain") == "Plain"
