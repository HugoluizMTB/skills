---
name: verify
description: Checks a change by using the real system and trying to break it, before saying it is done. Opens the page, calls the API or runs the command, compares the result with what was asked and shows what came back. Keeps one recipe per project (how to start it, how to sign in, what to test). Use when the user types /verify, asks to "really test it", "check that it works", "is it actually working?", "try to break it", and before saying "done" on any change to what the system does. Not for changes to text, documentation or tests only.
---

# /verify

Compiling and passing tests do not prove that it works. Proof is using the finished thing and looking at the result.

## 1. The project's recipe

1. If the repository has `.claude/skills/verify/SKILL.md`, follow that one.
2. Otherwise read `~/.claude/skills/verify/recipes/<repository-name>.md`.
3. No recipe? Work it out from the README, scripts and Dockerfile, check that it starts, and write the recipe (template at the end). Only what really ran goes in. Never write it inside the repository unless the user asks.

A command in the recipe fails? Find the right one and fix the recipe right away.

## 2. What must be true

Before opening anything, write in 1 to 3 lines what the user asked for, in their words, and what they would see if it were right. That is what gets checked, not what the code says it does.

Bug fix: reproduce the error on the old version first, when possible. If you did not see it fail, say you did not reproduce it.

## 3. Use it

| What | How |
|---|---|
| Site or web page | `node ~/.claude/skills/verify/look.mjs <url> --out <folder>` and **look at the screenshots with Read**. Clicks, forms and sign-in: your own Playwright script in a temporary folder |
| API | `curl` against the local server: status, body and what was stored |
| Command or script | run it with real input |
| MCP server | list the tools and call the one that changed |
| Mobile or desktop app | build it and open it in a simulator or on the machine; what only a real device shows, ask the user in one line |

## 4. Try to break it

Pick the 3 to 5 that make sense for the change:
- empty, huge, accents and emoji, a negative number, a date in another month;
- the same action twice in a row;
- cancel or reload midway;
- signed out, or a user without permission;
- the API down or slow;
- a list with zero, one and many items;
- a phone screen (390 px);
- what already worked right next to the change.

## 5. Report

Short, in this order:
1. **Works**, **does not work** or **could not test**.
2. What you ran and what came back, in 2 to 4 lines.
3. What broke, and what was left untested.

Broken by the change: fix it and check again. Already broken before: only report it. Never say "it should work". It did not start or did not open: show the error.

## Rules

- Local or test environment only. In production, read only. No writing to a real database, sending messages or email, charging or spending on paid APIs unless the user asks.
- Never the user's own browser: only Playwright's headless Chromium.
- Run only what touches the change, once, and one heavy thing at a time. The whole suite only when asked.
- At the end, stop only what this check started.
- Never print a password, a token or `.env`. The recipe holds the variable's name, not its value.
- With `/graph`: whatever can become a command goes into `done_when`.

## Recipe template

```markdown
# <repository>
Checked on YYYY-MM-DD.
- **Start:** command, port, how long it takes
- **Ready when:** url or log line
- **Sign in:** test user and where the password is kept (never the value)
- **Main paths:** 3 to 5 things that must always work
- **Usually breaks:** what has caused trouble before
- **Do not touch:** production, sending, charging
- **Stop:** command
```
