# Light Forgotten On

A Home Assistant automation blueprint that alerts you when a light has been on
for longer than expected during configured time windows. Use the windows to
exclude times when leaving the light on is intentional, such as overnight.

## Requirements

- Home Assistant with blueprint support.
- A `light` entity to monitor.
- Optional: the Home Assistant Companion App and `mobile_app` integration for
  actionable push notifications.
- Optional: the [Alexa Media Player integration](https://github.com/custom-components/alexa_media)
  for announcements on Alexa speakers.

## Installation

[![Add blueprint to Home Assistant](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https://github.com/ricfio/ha-blueprint-light-forgotten-on/blob/main/blueprints/automation/light-forgotten-on.yaml)

Copy `blueprints/automation/light-forgotten-on.yaml` to:

```text
config/blueprints/automation/<your_namespace>/light-forgotten-on.yaml
```

In Home Assistant, open **Settings → Automations & scenes → Blueprints** and
create an automation from **Light Forgotten On**. Reload automations or restart
Home Assistant if the blueprint does not appear.

## Configuration

| Input | Default | Description |
| --- | --- | --- |
| Light to monitor | Required | The `light` entity whose continuous on-time is checked. |
| Minimum duration | `08:00:00` | How long the light must remain on before an alert is eligible. |
| Slot 1 active days | Monday–Friday | Days on which Slot 1 starts. Leave empty to disable it. |
| Slot 1 start / stop | `07:00` / `13:00` | Start and end of Slot 1. |
| Slot 2 active days | Saturday–Sunday | Days on which Slot 2 starts. Leave empty to disable it. |
| Slot 2 start / stop | `08:00` / `13:00` | Start and end of Slot 2. |
| Notification message | `A light has been left on for too long.` | Message shown in the Home Assistant panel, sent to selected mobile devices, and announced by selected speakers. |
| Home Assistant notification | `true` | Create a persistent notification in the Home Assistant notification panel. |
| Snooze duration | `30 min` | Delay before a snoozed alert is sent again. Choose `1–1440` minutes; suggested values are `15`, `30`, `60` (1 hour), and `120` (2 hours). |
| Push notification devices | None | Optional Companion App devices. Notifications include **Silence until off**, **Snooze**, and **Turn off now** actions. |
| TTS speakers | None | Optional Alexa Media Player `media_player` entities. |

Window start and stop times are inclusive. If a stop time is earlier than its
start time, that window runs overnight. The selected weekdays refer to the day
the overnight window starts; for example, a Monday window from `22:00` to
`06:00` also covers Tuesday morning. A window with no selected days is disabled.

## Behavior

- The automation evaluates the light when it has been on for the configured
  duration and at the start of each enabled window. This also catches a light
  that was already on long enough when a window begins.
- An alert is sent only while an enabled window is active. If the light reaches
  the minimum duration outside a window, it is considered at the next enabled
  window start if it is still on.
- Mobile notifications show three actions, in this order: **Silence until off**,
  **Snooze**, and **Turn off now**. Three actions are supported by Android
  notifications.
- **Silence until off** dismisses the Home Assistant panel notification and
  suppresses further reminders for the current light-on episode.
- **Snooze** waits for the configured duration. If the light is still on, the
  alert is sent again in an active window; if the snooze expires outside a
  window, the reminder waits for the next enabled window. Alexa announcements
  repeat with each snoozed reminder.
- **Turn off now** turns off the monitored light. When it turns off, the episode
  ends and a later turn-on can be alerted independently.
- The Home Assistant panel notification is enabled by default, updated when a
  snoozed reminder is sent, and dismissed when the light turns off or the
  episode is silenced.
- Mobile notifications and Alexa announcements are optional. At least one
  mobile device is needed to use the response actions; without one, the alert
  is sent through the enabled panel and/or TTS channels without snoozing.
- Ignoring a mobile notification does not send repeated alerts automatically;
  reminders repeat only after **Snooze** is selected.

## Limitations and troubleshooting

- Episode suppression and snooze timers are held in the automation's active
  run and are not persisted. A Home Assistant restart or automation reload can
  interrupt them; a later eligible trigger may then alert again.
- State-trigger duration timers are also not restored after a restart. If the
  light is already on when Home Assistant starts, it is checked at the next
  enabled window start.
- If no alert arrives, confirm the light is `on`, the minimum duration has
  elapsed, the current time and weekday are inside an enabled window, and the
  selected notification devices or speakers are available.
- If a mobile action does not work, confirm the Companion App device is selected
  and that Home Assistant can call its `notify.mobile_app_<device_name>` service.
- Alexa announcements require Alexa Media Player and a selected speaker with a
  matching `notify.alexa_media_<speaker_name>` service.

## Validation

Install the test dependencies and run the static blueprint checks:

```bash
python3 -m pip install -r requirements-test.txt
python3 -m unittest discover -s tests -v
```

These tests parse the blueprint YAML and Jinja templates and check selected
trigger, schedule, snooze, notification-action, and episode-ending behavior.
They do not replace testing the automation in a running Home Assistant
instance with real entities and notification services.

## License

Released under the [MIT License](LICENSE).
