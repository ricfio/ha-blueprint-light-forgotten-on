# Blueprint optimization prompt

Act as an experienced Home Assistant blueprint developer. Improve
`blueprints/automation/light-forgotten-on.yaml` incrementally, safely, and
without changing unrelated behavior.

## Project scope

- This repository contains the **Light Forgotten On** automation blueprint.
- Monitor only a selected `light` entity; do not generalize it to other entity
  domains or merge it with Binary Sensor Alert.
- Keep blueprint metadata, input labels, descriptions, messages, and repository
  documentation in English.
- Preserve the current release version unless the user explicitly requests a
  version change.
- Do not add required helpers, credentials, personal entity IDs, or
  installation-specific configuration.

## Behavior to preserve

- Only alert while a configured time window is active.
- Catch a light that was already on long enough when a window starts.
- Avoid minute polling; prefer state-duration and window-start triggers.
- Support disabled windows, selected weekdays, and windows crossing midnight.
- Avoid duplicate queued runs for a continuous light-on episode.
- Mobile notifications are optional. When configured, their actions are:
  **Silence until off**, **Snooze**, and **Turn off now**.
- Snoozing repeats the mobile alert and optional Alexa announcement after the
  configured delay, but only during an active window. If the delay expires
  outside a window, wait for the next active window without polling.
- Silencing suppresses further reminders until the light turns off.
- Turning off from a notification action turns off the monitored light.
- Home Assistant panel notifications and Alexa Media Player announcements are
  optional and must be cleaned up or documented appropriately.
- Filter notification actions so an action from another automation or an older
  notification cannot control the current episode.

## Change workflow

Before each functional change:

1. Read the applicable `AGENTS.md`, blueprint, README, changelog, and relevant
   tests.
2. Identify concrete problems and propose the smallest suitable change,
   including behavior and compatibility implications.
3. Wait for user confirmation before editing.
4. Apply only the approved change and update directly related documentation.
5. Validate YAML, declared and referenced inputs, Jinja templates, selectors,
   trigger conditions, waits, timeouts, and concurrency.
6. Review the diff and run relevant static tests. Clearly distinguish static
   checks from runtime behavior that requires a real Home Assistant instance,
   Companion App device, or Alexa integration.

When the user asks for multiple separately staged changes, finish one change
cycle at a time. Stage only that cycle's files, report the staged diff and
suggest a Conventional Commit message, then stop and wait for the user to commit
or request the next change. Do not create, amend, or push commits unless
explicitly asked.

Do not add `source_url` to the blueprint. Do not change the version without an
explicit request. Keep README and changelog behavior consistent with the actual
blueprint.
