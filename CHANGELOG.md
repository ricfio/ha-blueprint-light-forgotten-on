# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v1.0.0/spec.version.html).

## [Unreleased]

## [0.1.0] - 2027-01-01

### Added

- Add a one-click Home Assistant blueprint import badge to the README.
- Document installation, requirements, configuration, runtime behavior, and troubleshooting.
- Add configurable snooze reminders with intervals from 1 to 1440 minutes.
- Add an optional Home Assistant persistent notification, updated for reminders and dismissed when the episode ends or is silenced.

### Changed

- Replace minute polling with light-duration and window-start triggers.
- Support overnight windows and disabled windows with no selected days.
- Keep each alert episode in one non-queued run; reminders repeat only when the user selects Snooze.
- Make mobile notifications optional and ignore unrelated notification actions.
- Order mobile actions as Silence, Snooze, and Turn off; repeat Alexa announcements with snoozed reminders.
- Include the author's nickname in the blueprint metadata.

### Tests

- Add static YAML, Jinja, schedule, snooze, and mobile-action regression tests.
