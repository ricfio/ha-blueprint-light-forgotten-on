import re
import unittest
from pathlib import Path

import yaml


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


class BlueprintTest(unittest.TestCase):
    def test_snooze_timeout_repeats_alert_until_episode_ends(self):
        document = load_blueprint()
        source = BLUEPRINT.read_text(encoding="utf-8")
        declared_inputs = set(document["blueprint"]["input"])
        referenced_inputs = set(
            re.findall(r"!input\s+([A-Za-z0-9_]+)", source)
        )
        self.assertEqual(referenced_inputs, declared_inputs)

        mobile_branch = next(
            action
            for action in document["action"]
            if "if" in action
            and "push_devices" in action["if"][0].get("value_template", "")
        )
        alert_repeat = mobile_branch["then"][0]["repeat"]
        alert_repeat_until = alert_repeat["until"][0]["value_template"]

        self.assertNotIn("wait.trigger is none", alert_repeat_until)
        self.assertIn("episode_ended", alert_repeat_until)
        self.assertIn("SILENCE_", alert_repeat_until)
        self.assertIn("TURN_OFF_", alert_repeat_until)

        snooze_repeats = []

        def find_snooze_repeats(value):
            if isinstance(value, dict):
                repeat = value.get("repeat")
                if (
                    isinstance(repeat, dict)
                    and "snooze_minutes" in str(repeat.get("sequence", ""))
                    and "wait.trigger is none" in str(repeat.get("until", ""))
                ):
                    snooze_repeats.append(repeat)
                for child in value.values():
                    find_snooze_repeats(child)
            elif isinstance(value, list):
                for child in value:
                    find_snooze_repeats(child)

        find_snooze_repeats(alert_repeat)
        self.assertEqual(len(snooze_repeats), 1)
        snooze_wait = snooze_repeats[0]["sequence"][0]
        self.assertEqual(
            snooze_wait["timeout"]["seconds"],
            "{{ (snooze_minutes | int) * 60 }}",
        )
        self.assertTrue(snooze_wait["continue_on_timeout"])


if __name__ == "__main__":
    unittest.main()
