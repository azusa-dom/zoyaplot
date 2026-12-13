# Making more skills (one-click)

This repo uses Anthropic's official **skill-creator** to scaffold and test skills. It is not copied into this repo; install it from its own repository (Apache-2.0):

```
/plugin marketplace add anthropics/skills
/plugin install example-skills@anthropic-agent-skills
```

Then in Claude Code ask, for example: *"Use skill-creator to make a skill for Bland–Altman panels that follows tokens/zoya_tokens.json."* Put the new skill in `skills/<name>/SKILL.md`; it ships automatically with this plugin.

Rules for skills in this repo:
1. Read colours, sizes and lines from `tokens/zoya_tokens.json`; never hard-code a new colour.
2. Every human step is a stop: show the step block and wait for the user.
3. Record provenance: *author manual judgement* vs *model proposal* (with model name).

## Add capabilities without duplicating the workflow

Keep the author-led 0+16 steps as the entrypoint. Put conditional detail under
`skills/zoyaplot-figure/references/` and link it from the relevant step. Reuse the
figure's brief, source records and CHECK.md instead of asking for the same information
or creating another approval process.

A plotting backend is optional unless every figure needs it. It must read the same
tokens, preserve source IDs/order/units, and export editable outputs. Continuous maps
have a separate region-scoped contract: do not broaden the categorical whitelist.
See `references/composite-panels.md` relative to the figure skill directory.

Validate behavior with real exported files and targeted counterexamples. Static
checks report unsupported cases as NOT_CHECKED. Update the Chinese guide, README
workflow diagram and CREDITS when changing the steps; preserve third-party notices
if any upstream implementation is actually copied.
