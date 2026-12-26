# Elo Rating

Rates sports teams from game results and turns rating gaps into win probabilities and spreads.

## Language

**Sport**:
One league as ESPN defines it, such as the NFL or men's college basketball; each has its own **Ratings** and settings.
_Avoid_: League

**Season**:
The year label ESPN gives a run of games in a **Sport**, which may begin in the previous calendar year.

**Event**:
A single regular-season or postseason game between a home team and an away team.
_Avoid_: Match, matchup

**Neutral site**:
An **Event** where neither team receives **Home field advantage**.

**Elo rating**:
A team's strength as a number, moved after each **Event** by how far the result differed from expectation.
_Avoid_: Power ranking, score

**Pre rating / Post rating**:
A team's **Elo rating** before and after one **Event**.

**K factor**:
The per-**Sport** size of a rating change.

**Home field advantage**:
Rating points added to the home team when working out expectation.
_Avoid_: HFA in prose

**Margin of victory multiplier**:
The adjustment that makes a larger or more surprising win move **Elo ratings** further.

**Mean reversion**:
Pulling every **Elo rating** part of the way back to the mean between **Seasons**.
_Avoid_: Rating reset

**Elo probability**:
The expected result for a team in an **Event**, between 0 and 1.

**Elo spread**:
The predicted away score minus home score; negative when the home team is favoured.
_Avoid_: Line

**Simulated result**:
The assumed narrow win by the favourite that carries **Elo ratings** forward through unplayed **Events**.

**System evaluation**:
How well a **Sport**'s past **Elo probabilities** and **Elo spreads** matched results.

**System score**:
The evaluation number built from how far **Elo probabilities** sat from home results.
