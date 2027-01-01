import re
import unittest
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import yaml
from jinja2 import Environment


BLUEPRINT = (
    Path(__file__).parents[1]
    / "blueprints/automation/light-forgotten-on.yaml"
)


def load_blueprint():
    class Loader(yaml.SafeLoader):
        pass

    Loader.add_constructor(
        "!input",
        lambda loader, node: loader.construct_scalar(node),
    )
    return yaml.load(BLUEPRINT.read_text(encoding="utf-8"), Loader=Loader)


def walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


class BlueprintTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document = load_blueprint()
        cls.source = BLUEPRINT.read_text(encoding="utf-8")
        cls.jinja = Environment()

    def test_blueprint_inputs_and_templates_are_valid(self):
        declared_inputs = set(self.document["blueprint"]["input"])
        referenced_inputs = set(
            re.findall(r"!input\s+([A-Za-z0-9_]+)", self.source)
        )
        self.assertEqual(referenced_inputs, declared_inputs)
        self.assertEqual(self.document["blueprint"]["domain"], "automation")
        self.assertEqual(
            self.document["blueprint"]["author"],
            "Riccardo Fiorenza (ricfio)",
        )

        for value in walk(self.document):
            for key, template in value.items():
                if isinstance(template, str) and ("{{" in template or "{%" in template):
                    with self.subTest(template_key=key):
                        self.jinja.parse(template)

    def test_initial_triggers_check_duration_and_window_start(self):
        triggers = self.document["trigger"]
        duration_trigger = next(
            trigger
            for trigger in triggers
            if trigger.get("platform") == "state"
            and trigger.get("id") == "light_on_for_duration"
        )
        self.assertEqual(duration_trigger["to"], "on")
        self.assertEqual(duration_trigger["for"], "duration_time")
        self.assertEqual(
            {
                trigger["id"]
                for trigger in triggers
                if trigger.get("platform") == "time"
            },
            {"slot1_start", "slot2_start"},
        )
        self.assertFalse(
            any(trigger.get("platform") == "time_pattern" for trigger in triggers)
        )

        conditions = self.document["condition"]
        self.assertTrue(
            any(
                condition.get("condition") == "state"
                and condition.get("state") == "on"
                for condition in conditions
            )
        )
        condition_templates = [
            condition.get("value_template", "")
            for condition in conditions
            if condition.get("condition") == "template"
        ]
        self.assertTrue(
            any("duration_seconds" in value for value in condition_templates)
        )
        self.assertTrue(
            any(
                "slot1_active" in value and "slot2_active" in value
                for value in condition_templates
            )
        )

    def test_window_templates_cover_weekdays_overnight_and_empty_days(self):
        for slot in ("slot1", "slot2"):
            template = self.jinja.from_string(
                self.document["variables"][f"{slot}_active"]
            )

            def active(date, days, start, stop):
                rendered = template.render(
                    **{
                        f"{slot}_days": days,
                        f"{slot}_start": start,
                        f"{slot}_stop": stop,
                    },
                    now=lambda: date,
                )
                return rendered.strip().lower() == "true"

            with self.subTest(slot=slot, case="normal start"):
                self.assertTrue(
                    active(datetime(2027, 1, 4, 7), ["mon"], "07:00:00", "13:00:00")
                )
            with self.subTest(slot=slot, case="normal end"):
                self.assertTrue(
                    active(datetime(2027, 1, 4, 13), ["mon"], "07:00:00", "13:00:00")
                )
            with self.subTest(slot=slot, case="overnight next morning"):
                self.assertTrue(
                    active(datetime(2027, 1, 5, 2), ["mon"], "22:00:00", "06:00:00")
                )
            with self.subTest(slot=slot, case="wrong overnight start day"):
                self.assertFalse(
                    active(datetime(2027, 1, 5, 2), ["tue"], "22:00:00", "06:00:00")
                )
            with self.subTest(slot=slot, case="empty days"):
                self.assertFalse(
                    active(datetime(2027, 1, 4, 10), [], "07:00:00", "13:00:00")
                )

    def test_mobile_actions_are_ordered_and_episode_specific(self):
        mobile_notifications = [
            node
            for node in walk(self.document["action"])
            if isinstance(node.get("service"), str)
            and node["service"].startswith("notify.mobile_app_")
        ]
        self.assertEqual(len(mobile_notifications), 1)
        actions = mobile_notifications[0]["data"]["data"]["actions"]
        self.assertEqual(
            [action["action"].split("_", 1)[0] for action in actions],
            ["SILENCE", "SNOOZE", "TURN"],
        )
        for action in actions:
            self.assertIn("automation_slug", action["action"])
            self.assertIn("notification_token", action["action"])

        waits = [
            node["wait_for_trigger"]
            for node in walk(self.document["action"])
            if "wait_for_trigger" in node
        ]
        filtered_actions = {
            trigger["event_data"]["action"]
            for wait in waits
            for trigger in wait
            if trigger.get("platform") == "event"
            and "action" in trigger.get("event_data", {})
        }
        self.assertTrue(
            {action["action"] for action in actions} <= filtered_actions
        )
        self.assertTrue(
            any(
                node.get("service") == "light.turn_off"
                and node.get("target", {}).get("entity_id") == "light_entity"
                for node in walk(self.document["action"])
            )
        )

    def test_silence_waits_for_light_off_and_dismisses_panel_notification(self):
        branches = [
            branch
            for node in walk(self.document["action"])
            for branch in node.get("choose", [])
            if "SILENCE_" in str(branch.get("conditions", []))
        ]
        self.assertTrue(branches)
        silence_actions = [str(branch["sequence"]) for branch in branches]
        self.assertTrue(
            any(
                "episode_silenced" in sequence
                and "persistent_notification.dismiss" in sequence
                and "wait_template" in sequence
                and "light_entity" in sequence
                for sequence in silence_actions
            )
        )

        off_triggers = [
            trigger
            for node in walk(self.document["action"])
            for wait in [node.get("wait_for_trigger", [])]
            for trigger in wait
            if trigger.get("platform") == "state" and trigger.get("to") == "off"
        ]
        self.assertTrue(off_triggers)

    def test_episode_execution_is_not_queued(self):
        self.assertEqual(self.document["mode"], "single")
        self.assertEqual(self.document["max_exceeded"], "silent")

    def test_snooze_timeout_repeats_alert_until_episode_ends(self):
        mobile_branch = next(
            action
            for action in self.document["action"]
            if "if" in action
            and "push_devices" in action["if"][0].get("value_template", "")
        )
        alert_repeat = mobile_branch["then"][0]["repeat"]
        alert_repeat_until = alert_repeat["until"][0]["value_template"]

        self.assertNotIn("wait.trigger is none", alert_repeat_until)
        self.assertIn("episode_ended", alert_repeat_until)
        self.assertIn("SILENCE_", alert_repeat_until)
        self.assertIn("TURN_OFF_", alert_repeat_until)

        snooze_repeats = [
            node["repeat"]
            for node in walk(alert_repeat)
            if "repeat" in node
            and "snooze_minutes" in str(node["repeat"].get("sequence", ""))
            and "wait.trigger is none" in str(node["repeat"].get("until", ""))
        ]
        self.assertEqual(len(snooze_repeats), 1)
        snooze_wait = snooze_repeats[0]["sequence"][0]
        self.assertEqual(
            snooze_wait["timeout"]["seconds"],
            "{{ (snooze_minutes | int) * 60 }}",
        )
        self.assertTrue(snooze_wait["continue_on_timeout"])

    def test_snooze_wait_uses_window_start_ids_and_selected_days(self):
        start_trigger_ids = []
        window_check_templates = []

        def find_schedule_waits(value):
            if isinstance(value, dict):
                wait_triggers = value.get("wait_for_trigger", [])
                start_trigger_ids.extend(
                    trigger.get("id")
                    for trigger in wait_triggers
                    if trigger.get("platform") == "time"
                )
                variables = value.get("variables", {})
                if (
                    isinstance(variables, dict)
                    and isinstance(variables.get("window_active_now"), str)
                ):
                    window_check_templates.append(variables["window_active_now"])
                for child in value.values():
                    find_schedule_waits(child)
            elif isinstance(value, list):
                for child in value:
                    find_schedule_waits(child)

        find_schedule_waits(self.document["action"])
        self.assertIn("slot1_start", start_trigger_ids)
        self.assertIn("slot2_start", start_trigger_ids)

        schedule_check = next(
            template
            for template in window_check_templates
            if "wait.trigger.id == 'slot1_start'" in template
        )
        self.assertIn("today in days1", schedule_check)
        self.assertIn("today in days2", schedule_check)
        self.assertIn("slot1_start == slot2_start", schedule_check)

        template = self.jinja.from_string(schedule_check)

        def starts_active_window(date, trigger_id, days1, days2, start1, start2):
            rendered = template.render(
                slot1_days=days1,
                slot2_days=days2,
                slot1_start=start1,
                slot2_start=start2,
                now=lambda: date,
                wait=SimpleNamespace(
                    trigger=SimpleNamespace(id=trigger_id, platform="time")
                ),
            )
            return rendered.strip().lower() == "true"

        self.assertTrue(
            starts_active_window(
                datetime(2027, 1, 4, 22),
                "slot1_start",
                ["mon"],
                [],
                "22:00:00",
                "08:00:00",
            )
        )
        self.assertFalse(
            starts_active_window(
                datetime(2027, 1, 5, 22),
                "slot1_start",
                ["mon"],
                [],
                "22:00:00",
                "08:00:00",
            )
        )
        self.assertTrue(
            starts_active_window(
                datetime(2027, 1, 5, 8),
                "slot2_start",
                ["mon"],
                ["tue"],
                "22:00:00",
                "08:00:00",
            )
        )
        self.assertTrue(
            starts_active_window(
                datetime(2027, 1, 5, 22),
                "slot1_start",
                [],
                ["tue"],
                "22:00:00",
                "22:00:00",
            )
        )

if __name__ == "__main__":
    unittest.main()
