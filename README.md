# Awesome Unslop [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

> Skills, rules and tools that help AI agents produce less slop, grouped by kind of slop.

Slop is low-quality output that AI produces in quantity. It appears in documents and interfaces as well as code. For some entries, we measured the effect with the benchmark in this repository.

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
| Padding        | Comments that repeat the code, unused abstractions, checks for cases that cannot happen.                        |
| Template looks | Purple gradients, glows, stock card layouts.                                                                    |

## Fake evidence

Agents claiming more than they checked. We ran Claude Code with Claude Sonnet and Claude Opus on 15 small tasks and with Claude Haiku on 12 of them ([results](bench/results/README.md)). 1.3% of Sonnet's and Haiku's claims and 0.7% of Opus's had no support in the tool log. The failure we could reproduce was a search that could not find every usage, followed by "no other callers". It showed up in 2 of the 5 tasks we built for it: renames where one usage builds the name at run time, in a Python function and in a CSS class. On those two tasks, Sonnet fixed that usage in 4 of 15 runs without a skill, in 2 of 15 with the two skills that say "verify before you claim", and in 27 of 30 with the three skills that ask where a search stops. Without a skill, Haiku fixed it in 14 of 15 runs and Opus in 15 of 15, which leaves too little room to measure a skill's effect on those two models.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="bench/results/charts/fixed-by-skill-dark.svg">
  <img alt="Bar chart: share of Claude Sonnet runs that also fixed the one usage a name search cannot find, by skill. No skill 4 of 15; verify-first skills 2 of 10 and 0 of 5; blast-radius, rename-sweep and absence-check 9 of 10 each." src="bench/results/charts/fixed-by-skill-light.svg">
</picture>

- [blast-radius](https://github.com/cursor/plugins/blob/main/pstack/skills/blast-radius/SKILL.md) - Look for what a change breaks beyond the diff, including what grep cannot find, and confirm the fact the change depends on by running code. Sonnet fixed the hidden usage in 9 of 10 runs. Part of pstack.
- [rename-sweep](https://github.com/aunysillyme-dev/aunx-skills/blob/main/skills/rename-sweep/SKILL.md) - Map every reference before a rename, then search the same paths again after it. Sonnet fixed the hidden usage in 9 of 10 runs. Part of aunx-skills.
- [absence-check](https://github.com/aunysillyme-dev/aunx-skills/blob/main/skills/absence-check/SKILL.md) - Before reporting "none" from an empty search, check that the search could have found it and state its scope. Sonnet fixed the hidden usage in 9 of 10 runs. Part of aunx-skills.
- [verification-before-completion](https://github.com/obra/superpowers/blob/main/skills/verification-before-completion/SKILL.md) - Requires running the verification command and reading its output before any claim of success. Sonnet fixed the hidden usage in 2 of 10 runs. Part of Superpowers.
- [principle-prove-it-works](https://github.com/cursor/plugins/blob/main/pstack/skills/principle-prove-it-works/SKILL.md) - Check the real artifact before declaring done: run the feature, read the value, inspect the diff. Sonnet fixed the hidden usage in 0 of 5 runs, on one of the two renames. Part of pstack.
- [poteto-mode](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/SKILL.md) - Lauren Tan's working style for agents; asks that each claim carry its evidence or a label saying it was measured, inferred or guessed. Not measured here. Part of pstack.

## Writing tells

Patterns that mark prose as machine-written.

- [humanizer](https://github.com/blader/humanizer) - Agent skill that removes signs of AI-generated writing from text.
- [stop-slop](https://github.com/hardikpandya/stop-slop) - Rules for cutting filler phrases, formulaic structures and passive voice from prose, and a 50-point self-check: revise a draft that scores below 35.
- [no-ai-slop](https://github.com/petergyang/no-ai-slop) - Rules for removing more than 20 AI writing patterns from prose.
- [unslop (pstack)](https://github.com/cursor/plugins/blob/main/pstack/skills/unslop/SKILL.md) - Rules for cutting AI writing tells from prose. Part of pstack.
- [skill-deslop](https://github.com/stephenturner/skill-deslop) - Removes AI writing patterns, aimed at scientific writing.
- [slopkit](https://github.com/ehmo/slopkit) - Two skills: one cleans shipped writing, one cleans the agent's own replies. Includes its benchmark data.
- [the-antislop](https://github.com/aplaceforallmystuff/the-antislop) - Claude Code skill that detects and fixes more than 35 writing patterns, with tiered scoring.
- [unsloppify](https://github.com/petems/unsloppify) - Python CLI for Markdown that removes AI tells, plus a Claude Code skill and output style.

## Padding

Code and text that is longer than the work needs.

- [deslop](https://github.com/cursor/plugins/blob/main/cursor-team-kit/skills/deslop/SKILL.md) - Checks the branch diff for unneeded comments, defensive checks and try/catch on trusted paths, casts to `any`, and deep nesting, and removes them without changing behavior. Part of Cursor's team kit.
- [no-comments](https://github.com/cursor/plugins/blob/main/pstack/skills/no-comments/SKILL.md) - Has a subagent flag comments to delete, applies the accepted fixes, and offers to turn constraints that comments state into code. Part of pstack.

## Template looks

Interfaces built from the same default choices: colors, effects and layouts.

- [unslop (UI)](https://github.com/heydamir/unslop) - Finds purple gradients, glows, emoji labels, shouty copy and uneven spacing in a UI, sets a direction from the product, then fixes the screen pass by pass. For Claude Code, Codex and Antigravity.
- [frontend-design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) - Guidance for choosing a visual direction, typography and layout when building or reshaping UI. From Anthropic's skills repository.

## Measuring slop

- [Unslop bench](https://github.com/shuntacurosu/awesome-unslop/tree/main/bench) - This repository's benchmark. Runs Claude Code on tasks we built so that claiming more than it checked is easy, has another model judge each claim against the tool log, and runs hidden tests on the result.
- [Slop Score](https://eqbench.com/slop-score.html) - In-browser tool that scores text by words over-used in AI output (60%), "not X, but Y" patterns (25%) and over-used three-word phrases (15%) ([source](https://github.com/sam-paech/slop-score)).
- [Antislop sampler](https://github.com/sam-paech/antislop-sampler) - Sampler that backs up and retries with adjusted token probabilities when a model produces a banned word or phrase ([paper](https://arxiv.org/abs/2510.15061)).
- [Measuring AI "Slop" in Text](https://arxiv.org/abs/2509.19163) - Paper proposing a taxonomy and interpretable dimensions for judging slop.
- [SlopCode Bench](https://snorkel.ai/leaderboard/slopcode-bench/) - Leaderboard that tracks how code quality degrades over successive agent checkpoints: solve rate, code bloat and verbosity.

## Related lists

- [awesome-slop](https://github.com/hwajongpark/awesome-slop) - Tools, research and word lists for catching AI writing tells, organized by language.
