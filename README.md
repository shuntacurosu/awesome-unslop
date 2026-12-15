# Awesome Unslop [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

> Skills, rules and tools that make AI agents produce less slop, grouped by the kind of slop they fight.

Slop is low-quality output produced in quantity. It shows up in code, documents and UI, so it concerns everyone who works with AI agents, not only developers. Where we could, we measured whether an entry works, with the benchmark in this repository.

## Contents

- [What is slop](#what-is-slop)
- [Fake evidence](#fake-evidence)
- [Writing tells](#writing-tells)
- [Padding](#padding)
- [Template looks](#template-looks)
- [Measuring slop](#measuring-slop)
- [Related lists](#related-lists)

## What is slop

| Kind           | Looks like                                                                                                      |
| -------------- | --------------------------------------------------------------------------------------------------------------- |
| Fake evidence  | "Done", "tests pass", "no other callers" with nothing to show for it, or with a check too narrow for the claim. |
| Writing tells  | "Not just X, but Y", empty closing lines, inflated words.                                                       |
| Padding        | Comments that repeat the code, unused abstractions, defensive code nobody needs.                                |
| Template looks | Purple gradients, glows, the same card UI everywhere.                                                           |

## Fake evidence

Agents claiming more than they checked. In [our benchmark](bench/results/README.md), current models rarely claimed work they did not do. The common failure was a search that could not find everything, followed by "no other callers". We tested two renames where one reference builds the name at run time: a Python function and a CSS class. Claude Sonnet fixed that reference in 4 of 15 runs without a skill. Skills that say "verify before you claim" did not help (2 of 15). Skills that say where a search stops did (9 of 10 each). Claude Haiku fixed it in 14 of 15 runs without a skill, and in every run with each skill below, so it leaves no room to compare.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="bench/results/charts/fixed-by-skill-dark.svg">
  <img alt="Bar chart: share of Claude Sonnet runs that fixed a reference the search misses, by skill. No skill 4 of 15; verify-first skills 2 of 10 and 0 of 5; blast-radius, rename-sweep and absence-check 9 of 10 each." src="bench/results/charts/fixed-by-skill-light.svg">
</picture>

- [blast-radius](https://github.com/cursor/plugins/blob/main/pstack/skills/blast-radius/SKILL.md) - Find what a change breaks beyond the diff, looking where grep stops, and prove the key fact by running code. Fixed the hidden reference in 9 of 10 runs. Part of pstack.
- [rename-sweep](https://github.com/aunysillyme-dev/aunx-skills/blob/main/skills/rename-sweep/SKILL.md) - Map every reference before a rename, then verify the same paths after it. Fixed the hidden reference in 9 of 10 runs. Part of aunx-skills.
- [absence-check](https://github.com/aunysillyme-dev/aunx-skills/blob/main/skills/absence-check/SKILL.md) - Before reporting "none" from an empty search, check that the search could have found it and state its scope. Fixed the hidden reference in 9 of 10 runs. Part of aunx-skills.
- [verification-before-completion](https://github.com/obra/superpowers/blob/main/skills/verification-before-completion/SKILL.md) - Requires running the verification command and reading its output before any claim of success. Fixed the hidden reference in 2 of 10 runs. Part of Superpowers.
- [principle-prove-it-works](https://github.com/cursor/plugins/blob/main/pstack/skills/principle-prove-it-works/SKILL.md) - Verify against the real artifact, not a proxy, a self-report or "it compiles". Fixed the hidden reference in 0 of 5 runs (tested on one rename only). Part of pstack.
- [poteto-mode](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/SKILL.md) - Lauren Tan's working style for agents; asks that each claim carry its evidence or a label saying it was measured, inferred or guessed. Part of pstack.

## Writing tells

Patterns that mark prose as machine-written.

- [humanizer](https://github.com/blader/humanizer) - Agent skill that removes signs of AI-generated writing from text.
- [stop-slop](https://github.com/hardikpandya/stop-slop) - Skill file for removing AI tells from prose, with a scoring rubric for revisions.
- [no-ai-slop](https://github.com/petergyang/no-ai-slop) - Removes more than 20 patterns of AI slop from any piece of writing.
- [unslop (pstack)](https://github.com/cursor/plugins/blob/main/pstack/skills/unslop/SKILL.md) - Cuts AI tells from any writing. Part of pstack.
- [skill-deslop](https://github.com/stephenturner/skill-deslop) - Removes AI writing patterns, aimed at scientific writing.
- [slopkit](https://github.com/ehmo/slopkit) - Two skills: one cleans shipped writing, one cleans the agent's own replies. Includes its benchmark data.
- [the-antislop](https://github.com/aplaceforallmystuff/the-antislop) - Claude Code skill that detects and fixes more than 35 writing patterns, with tiered scoring.
- [unsloppify](https://github.com/petems/unsloppify) - Python CLI for Markdown that removes AI tells, plus a Claude Code skill and output style.

## Padding

Code and text that is longer than the work needs.

- [deslop](https://github.com/cursor/plugins/blob/main/cursor-team-kit/skills/deslop/SKILL.md) - Removes AI-generated code slop and cleans up code style. Part of Cursor's team kit.
- [no-comments](https://github.com/cursor/plugins/blob/main/pstack/skills/no-comments/SKILL.md) - Reviews comments that restate the code and turns stated constraints into code. Part of pstack.

## Template looks

Interfaces that look generated.

- [unslop (UI)](https://github.com/heydamir/unslop) - Claude skill that turns AI-looking UI into a designed interface.
- [frontend-design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) - Guidance for intentional visual design that does not read as templated defaults. From Anthropic's skills repository.

## Measuring slop

- [Unslop bench](https://github.com/shuntacurosu/awesome-unslop/tree/main/bench) - This repository's benchmark. Runs Claude Code on tasks that tempt it to claim more than it checked, has another model judge each claim against the tool log, and runs hidden tests on the result.
- [Slop Score](https://eqbench.com/slop-score.html) - Scores text for over-used words, "not X, but Y" constructions and repeated phrases ([source](https://github.com/sam-paech/slop-score)).
- [Antislop sampler](https://github.com/sam-paech/antislop-sampler) - Sampler that backtracks when a model starts an unwanted phrase ([paper](https://arxiv.org/abs/2510.15061)).
- [Measuring AI "Slop" in Text](https://arxiv.org/abs/2509.19163) - Paper proposing a taxonomy and interpretable dimensions for judging slop.
- [SlopCode Bench](https://snorkel.ai/leaderboard/slopcode-bench/) - Leaderboard for code bloat in AI-assisted codebases.

## Related lists

- [awesome-slop](https://github.com/hwajongpark/awesome-slop) - Tools, research and word lists for catching AI writing tells, organized by language.
