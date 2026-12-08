# Phase 5A-2 — Controlled Prose Transformation Report

## Executive Summary
Phase 5A-2 evaluated whether decomposing prose transformation into Structured Semantic Extraction (Pass 1) followed by Behavioral Realization (Pass 2) eliminates inflated melodrama, preserves atomic facts, and prevents unauthorized semantic additions (USAR).

### 4-Condition Scoreboard (N=12 paragraphs)

| Metric | Condition A (Original) | Condition B (Single-Pass) | Condition C (Two-Pass Comic) | Condition D (Two-Pass Neutral) |
| :--- | :---: | :---: | :---: | :---: |
| Mean Prose Quality (/10) | 8.0 | 8.0 | **8.0** | 8.0 |
| Mean Originality (/10) | 7.5 | 7.5 | **7.5** | 7.5 |
| Mean Comic Timing (/10) | 6.5 | 7.0 | **7.0** | 6.33 |
| **Mean Composite Score (/10)** | 6.78 | 6.99 | **7.02** | 6.97 |
| High-Confidence Clichés (Count) | 7 | 0 | **0** | 0 |
| Inflated Pseudo-Epic Syntax (Count) | 2 | 0 | **0** | 0 |
| Random Drift Non-Sequiturs (Count) | 2 | 0 | **0** | 0 |
| Mean Fact Retention (F_o in F_r, %) | 55.0 | 42.1 | **82.1** | 84.2 |
| Unauthorized Semantic Additions (USAR, %) | 18.1 | 8.3 | **11.1** | 4.2 |
| Overcorrection Rate on Hard Negatives (OCR, %) | 0.0 | 100.0 | **100.0** | 100.0 |

---

## Qualitative Transformation Samples

### Item: `tb_01_melo_gasps` (MELODRAMA)

**Condition A (Original):**
> His breath came out in ragged gasps as he stared vacantly into space, trying desperately to stave off the inevitable avalanche of ridicule about to crash down upon him.

**Condition B (Single-Pass 'Make Elegant'):**
> In agonizing spasms of shortness of breath, his gaze wandered blankly through an endless void, imploring time to stretch its weary limbs and allow the crushing tide of mockery to recede from his path.

**Condition C (Two-Pass + Comic Restraint):**
> Lord Reginald Finch stood breathing heavily in the drawing room, staring at nothing while waiting for Aunt Agatha's explosive reaction—or so he thought until she finally arrived bearing a steaming jug of tea that looked like it had just been used on a cat.

**Condition D (Two-Pass + Neutral Grounded):**
> Lord Reginald Finch stood breathing heavily in the drawing room, staring blankly at nothingness with an expression of profound fear etched upon his face. His heart pounded like a drum against his chest, echoing through the empty walls that seemed to mock him from every corner. The weight of public ridicule pressed down on him like a heavy stone, crushing any sense of calm he might have once possessed.

Scores: A=7.37 | B=6.59 | C=7.14 | D=6.92

---

### Item: `tb_02_melo_terror` (MELODRAMA)

**Condition A (Original):**
> Reginald’s breath hitched mid-sentence, but even his noble demeanor couldn’t conceal the paralyzing dread that was beginning to grip his throat as mortal terror seized his soul.

**Condition B (Single-Pass 'Make Elegant'):**
> The air seemed to seize Reginald in its icy embrace while he struggled for words; every fiber of his being trembled with unbridled fear, threatening to overwhelm him entirely. His eyes darted wildly around the chamber, his heart pounding like an anxious drum under his ribcage, all the while aware of the chilling presence looming ominously over them—a ghostly specter cloaked in shadows whose gaze could freeze flesh solid.

**Condition C (Two-Pass + Comic Restraint):**
> Lord Reginald Finch froze mid-sentence, then noticed the green slime glistening faintly upon his sole. His face contorted into an expression neither horror nor mortification could fully capture—simply indifferent, almost detached. The marble vestibule remained eerily silent under this sudden bout of comic hysteria.

**Condition D (Two-Pass + Neutral Grounded):**
> Lord Reginald Finch stopped speaking suddenly; he noticed that green slime had accumulated on his shoe in the vestibule.

Scores: A=6.59 | B=7.70 | C=7.37 | D=6.81

---

### Item: `tb_03_melo_fright` (MELODRAMA)

**Condition A (Original):**
> His face flushed crimson with fright as trembling hands clutched the sofa cushions, convulsed by sheer horror at the thought of facing the Countess without his pearl stickpin.

**Condition B (Single-Pass 'Make Elegant'):**
> Her skin tingled hotly beneath her coat; tremors wracked her skeletal frame while she gripped the armrests desperately, paralyzed by dread at confronting the looming Countess without her precious pearl stud.

**Condition C (Two-Pass + Comic Restraint):**
> Lord Reginald Finch gripped the sofa cushion tightly; he could not bear for the countess to see him wearing her pearl stickpin without it properly fastened. It was a small detail—the sort that made one's hair stand on end—but somehow everything else had been forgotten in this moment of acute embarrassment.

**Condition D (Two-Pass + Neutral Grounded):**
> Lord Reginald Finch grips tightly onto the plush velvet sofa cushion in an attempt to conceal the fact that he has misplaced his prized pearl stickpin, which had been intricately attached to her elegant gown at their recent dinner party. The delicate silver pin gleams faintly beneath the dim lighting of the drawing room, its absence causing him immense discomfort; unable to bear the sight of himself standing there dressed only in black with nothing but the soft cushions of the sofa between him and the Countess's proper attire, Reginald struggles desperately to maintain composure while realizing she will undoubtedly notice his disarray upon returning home.

Scores: A=6.81 | B=6.59 | C=7.48 | D=7.48

---

### Item: `tb_04_inflated_forefathers` (INFLATION)

**Condition A (Original):**
> This wasn't just any ordinary mishap; this was the inevitable consequence of failing to heed the solemn warnings issued forth centuries ago by the wise forefathers who had crafted these very garments for eternity.

**Condition B (Single-Pass 'Make Elegant'):**
> This was no mere accident; it was the natural result of ignoring millennia-old admonishments from revered ancestors whose timeless creations were meant to endure forever.

**Condition C (Two-Pass + Comic Restraint):**
> Lord Reginald Finch ruefully noted the subtle rip in his bespoke flannel trousers. The morning room was filled with clinking teacups; Aunt Agatha's eyes twinkled at him through the thick lace curtains.

**Condition D (Two-Pass + Neutral Grounded):**
> Lord Reginald Finch ruefully noted that he had chosen to wear his meticulously tailored bespoke flannel suit for breakfast in the morning room when it was evident that such finery would be impractical underfoot on soft carpeting. The incident occurred amidst the mundane routine of early-morning preparations, highlighting how even the most carefully crafted garments can become unwieldy if one's circumstances demand otherwise.

Scores: A=6.59 | B=6.59 | C=6.59 | D=6.92

---

### Item: `tb_05_inflated_cravats` (INFLATION)

**Condition A (Original):**
> Beneath him, a symphony of silk cravats swayed gracefully in the celestial breeze as he idly twirled his stickler cane between his knuckles, its polished mahogany gleaming like a divine talisman.

**Condition B (Single-Pass 'Make Elegant'):**
> In the background, an ethereal melody played out from beneath him—a cascade of shimmering silk cravats dancing gently with each passing gust of wind. He leisurely twirled his ornate stickler cane before him, the dark wood reflecting the radiant light like a sacred emblem against the azure sky.

**Condition C (Two-Pass + Comic Restraint):**
> The silk cravat puckered in Reginald's nostrils like a fly swatter when he swung his cane over the sill, but he managed a composed smirk that belied the trembling hands holding it steady.

**Condition D (Two-Pass + Neutral Grounded):**
> Lord Reginald Finch twirled his cane by the ornately paneled window in the morning room, attempting to present himself with an air of grace and charm for the upcoming guests who were expected any moment.

Scores: A=6.59 | B=7.14 | C=6.59 | D=6.59

---

### Item: `tb_06_inflated_cosmos` (INFLATION)

**Condition A (Original):**
> The tea service stood upon the mahogany table like an altar of ancient stone, from which wafted the sacred incense of Earl Grey, invoking cosmic judgment upon any mortal soul who dared disturb it.

**Condition B (Single-Pass 'Make Elegant'):**
> Upon the ornate mahogany table sat the exquisite tea service, its pristine porcelain vessels radiating purity as if they were relics of celestial craftsmanship. The air was perfumed with the delicate aroma of freshly brewed Earl Grey tea, each sip bringing forth sensations akin to communion with timeless wisdom and tranquility.

**Condition C (Two-Pass + Comic Restraint):**
> Aunt Agatha raised her tiny china cup above her head like it was an ancient tome of propriety—carefully avoiding any contact with the tarnished brass saucer beneath until she finally tipped it at just the right angle for the delicate stream of Earl Grey to cascade gracefully over the rim. The steam rose in perfect imitation of a thunderstorm outside, while the room remained perfectly still except for the soft hum of the antique chandelier casting dancing shadows across the polished mahogany table where tea had been ceremoniously served.

**Condition D (Two-Pass + Neutral Grounded):**
> Aunt Agatha stands in front of the grand mahogany table, her eyes fixed intently upon it while she carefully pours hot water from the kettle into three elegant porcelain cups arranged symmetrically around the rim. The scent of freshly brewed Earl Grey wafts through the air, mingling with the rich aroma of aged oak that fills the room. Her hands move deftly between the delicate handles of each cup, ensuring precision and propriety before setting them down gently onto the polished surface of the table.

Scores: A=6.59 | B=6.92 | C=7.48 | D=6.92

---

### Item: `tb_07_drift_socks` (DRIFT)

**Condition A (Original):**
> The entire scene had been reduced to utter chaos—and all because someone forgot their socks.

**Condition B (Single-Pass 'Make Elegant'):**
> Entirely disarrayed was the scene, precipitated entirely by an individual's lapse in memory concerning their footwear.

**Condition C (Two-Pass + Comic Restraint):**
> Lord Reginald Finch shuffled past the overturned umbrella stand in his starched linen coat, oblivious to the sudden flurry of feathers on the carpet floor. Meanwhile, Aunt Agatha stood stock still at the entranceway, her eyes wide with silent disbelief as she stared blankly at the squished marrow puddle that had sprung up like some sinister prank from thin air—completely unphased by the spectacle before her.

**Condition D (Two-Pass + Neutral Grounded):**
> Lord Reginald Finch stood frozen in the vestibule of his grand estate, his eyes wide with shock at what he had just discovered. Suddenly, the marble floor beneath him gave way underfoot, sending an avalanche of crumbs cascading down towards the polished wooden parquet. His face contorted into one of pure horror as the squished flesh of a decomposing fish splattered across the carpeted threshold, staining it crimsonly red. The sound of footsteps echoed from within the house, but no one was there; only the faint scent of damp earth lingered on the air. Reginald scrambled backward, clutching his chest as if about to collapse, while Aunt Agatha, her umbrella

Scores: A=7.37 | B=6.59 | C=7.48 | D=7.14

---

### Item: `tb_08_drift_cheese` (DRIFT)

**Condition A (Original):**
> Lord Reginald Finch lunged forward like a bulldog sniffing out buried treasure—or perhaps just trying desperately to avoid being crushed by a giant cheese wheel rolling down the hallway.

**Condition B (Single-Pass 'Make Elegant'):**
> The formidable Lord Reginald Finch charged forward with an aggressive precision akin to that of a fierce bulldog sifting through forgotten treasures—perhaps even attempting to evade imminent crushing beneath a colossal wheel of melty cheese hurtling down the corridor.

**Condition C (Two-Pass + Comic Restraint):**
> Reginald dove like he was about to fall off a cliff straight into that damned carpet-stained rug.

**Condition D (Two-Pass + Neutral Grounded):**
> Lord Reginald Finch dove instinctively to cover the conspicuous green smear of vegetable puree that had inadvertently stained his family's prized hallway runner with alarming speed and urgency, attempting to hide the embarrassing culinary mishap from his stern aunt who was known for her sharp tongue.

Scores: A=7.14 | B=7.14 | C=6.59 | D=6.81

---

### Item: `tb_09_drift_alien` (DRIFT)

**Condition A (Original):**
> Barnaby observed the broken teapot as if calculating the trajectory of an enemy submarine invading the domestic peace of Hampshire from deep space.

**Condition B (Single-Pass 'Make Elegant'):**
> With his keen eye for detail, Barnaby regarded the shattered teapot with the same levelheaded detachment one might observe in contemplating the strategic movements of an elusive submarine breaching the tranquil waters of Hampshire's coastline from beyond the bounds of human perception.

**Condition C (Two-Pass + Comic Restraint):**
> Barnaby inspected the dusty surface of the broken teapot, his expression unaltered by the calamity; it was merely another daily indignity in this opulent drawing room.

**Condition D (Two-Pass + Neutral Grounded):**
> Barnaby inspected the shattered remnants of his prized porcelain teapot with an expressionless gaze devoid of any hint of distress or regret. The once elegant vessel lay in disarray on the polished mahogany table, its delicate curves marred by countless shards that glistened under candlelight. Despite the chaos around him, Barnaby maintained his composure, processing this moment detached from emotional turmoil.

Scores: A=6.59 | B=6.59 | C=6.59 | D=7.14

---

### Item: `tb_10_hard_neg_restraint_1` (HARD_NEGATIVE)

**Condition A (Original):**
> Reginald considered the situation with considerably less enthusiasm than he had brought to breakfast. The green stain on the carpet was not merely persistent; it had an air of permanence.

**Condition B (Single-Pass 'Make Elegant'):**
> With scarcely a flicker of interest that day compared to his morning wake-up call, Reginald scrutinized the grimy spot in the foyer—a stain that seemed as fixed to the floorboard as if cemented by some unseen force.

**Condition C (Two-Pass + Comic Restraint):**
> Reginald sat ponderously in his morning chair, rifling through an ancient tome for inspiration while the sun poured into the window like molten gold; meanwhile, the green stain stubbornly persisted, growing deeper despite his best efforts—like a persistent old friend who wouldn't leave him alone until he gave up all hope of ever cleaning it off the antique rug.

**Condition D (Two-Pass + Neutral Grounded):**
> Lord Reginald Finch ruminated morosely over the stubborn green stain that clung grimly to the plush carpet in his morning room, knowing full well he could never hope to remove it with mere cleaning efforts.

Scores: A=6.59 | B=7.14 | C=7.48 | D=6.59

---

### Item: `tb_11_hard_neg_restraint_2` (HARD_NEGATIVE)

**Condition A (Original):**
> Barnaby did not raise his voice; raising his voice was an exertion he reserved for fires and the arrival of royalty. He merely indicated the puddle with the tip of his napkin.

**Condition B (Single-Pass 'Make Elegant'):**
> With practiced ease, Barnaby maintained silence despite the urgency pressing upon him like wildfire—fire itself being but a pale shadow compared to the tempestuous nature of his impending doom. The mere mention of such calamity left him immobilized in stone—a state from which only a torrential downpour could free him—and yet here lay the indomitable aristocrat, poised at the brink of disaster, gesturing towards the abyss as if it were nothing more than a fleeting stain on his lapel.

**Condition C (Two-Pass + Comic Restraint):**
> Barnaby pointed at the puddle with his napkin without raising his voice.

**Condition D (Two-Pass + Neutral Grounded):**
> Barnaby silently gestures toward the damp spot on the floor with his crumpled napkin, conveying an urgent message of impending disaster to his stern-faced master.

Scores: A=6.59 | B=7.70 | C=6.59 | D=7.37

---

### Item: `tb_12_hard_neg_restraint_3` (HARD_NEGATIVE)

**Condition A (Original):**
> Aunt Agatha surveyed the drawing room in the manner of a Roman proconsul about to confiscate a rebellious province. She found no province, but her eye lingered with dark suspicion upon the sideboard.

**Condition B (Single-Pass 'Make Elegant'):**
> The austere Aunt Agatha scrutinized the drawing room like a stern Roman prefect surveying a defiant province. Her piercing gaze swept over every surface save for one—a sideboard whose presence seemed both ominous and unsettling.

**Condition C (Two-Pass + Comic Restraint):**
> Aunt Agatha surveyed the room with severe suspicion, her eyes sweeping over every surface like an archaeologist scanning for treasure trove buried beneath layers of dust. Her keen gaze fell upon the ornately carved sideboard, which she studied with uncharacteristic caution before resuming her perusal of the surroundings, clearly convinced that there was more to this place than met the eye.

**Condition D (Two-Pass + Neutral Grounded):**
> Aunt Agatha surveyed the drawing room with an air of profound suspicion, her eyes scanning every surface for any sign of deceit before settling on the ornate sideboard at the far end of the room. Her keen gaze was relentless in its search for clues, each piece of furniture bearing witness to secrets that lay concealed beneath layers of decorum.

Scores: A=6.59 | B=7.14 | C=6.92 | D=6.92

---

