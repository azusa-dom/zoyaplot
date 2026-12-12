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
