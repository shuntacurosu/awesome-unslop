# Contributing

Suggestions are welcome. Open a pull request that adds one entry, or an issue that names it.

## Adding an entry

- It helps an AI agent produce less slop, or measures slop. Skills, rules, prompts, tools, benchmarks and papers all count.
- It is public, maintained, and has documentation. No archived or deprecated projects.
- It goes in the section for the kind of slop it fights. If it fights several, pick the main one.
- Format: `- [Name](link) - Description.` The description is one or two plain sentences that say what it does, starts with a capital letter and ends with a period. No marketing words.
- Say "Part of X." when the entry is one skill inside a larger collection.

## Measuring an entry

The [bench](bench/) can compare skills on its tasks. To have a skill measured, add it to [bench/skills.toml](bench/skills.toml) with its repository and the path to its `SKILL.md`. A maintainer runs the comparison, since a run uses paid model time. See [bench/README.md](bench/README.md) for how the measurement works.

By contributing, you agree that your contribution to the list is released under [CC0](LICENSE) and your contribution to `bench/` under [MIT](bench/LICENSE).
