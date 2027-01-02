# Contributing

## What may go in this repository

Everything here is public. A skill qualifies only if all of these are true:

1. It is built from public sources (standards, laws, official guidance) or your own original work.
2. You have the right to share it. Work made for an employer usually needs the employer's approval first.
3. It contains no customer or member data, even masked. Examples are invented.
4. It names no employer, customer, vendor contract, internal system, host name, limit, threshold or fraud rule.
5. It leaves the decision to a person.

Keep company-specific policy out of the skill. Have the skill ask for it instead.

## Adding a skill

1. Pick a candidate from [CATALOG.md](CATALOG.md) or open an issue to propose one.
2. Create `skills/<group>/<name>/SKILL.md`, where the group is `verification`, `setup`, `general`, `financial`, `federal` or `state/<state>`. Add a new group's or state's folder to `skills` in `.claude-plugin/plugin.json`, or its skills will not load. If every state regulates the topic, do not make a skill for each state. Make one in `general` or `financial`, with a page for each state in `references`, and say which states it covers. The folder name and the `name` field must match. Start a state skill's name with the state's abbreviation, such as `fl-`.
3. In `description`, say what the skill does and when to use it.
4. Cite the source of each regulatory statement, with the date it was checked.
5. Name the standard behind any control.
6. Put language guidance in `references/node.md`, `python.md`, `dotnet.md`, `rust.md` and `react.md`, not in separate skills.
7. Write for any software. If a skill fits only one industry, say so in its `description` and put it in that group.
8. Put date or money arithmetic in a tested script, not in prose.
9. Add the skill to the README table and raise `version` in `.claude-plugin/plugin.json`.

## The directory edition

`directory-edition` is what Claude's directory lists. It may hold only Markdown, JSON and images, because the directory refuses scripts, PDFs and dependency lists from publishers it has not verified. Do not add a script under another name or inside a page. When you change a shared reference page, copy it there too, and keep both versions equal in the two `plugin.json` files. `tests/test_directory_edition.py` checks this.

## Checks

```bash
claude plugin validate . --profile directory --strict
claude plugin validate directory-edition --profile directory --strict
python3 -m unittest discover tests
```
