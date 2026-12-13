import unittest

from input_profile import command_groups, summarize


def command(key, done=False):
    return dict(type="item.completed" if done else "item.started",
                item=dict(type="command_execution", id=key, aggregated_output="abc"))


class ProfileTests(unittest.TestCase):
    def test_overlap_chain_and_gap(self):
        events = [command(1), command(2), command(1, True), command(3),
                  command(2, True), command(3, True), command(4), command(4, True)]
        self.assertEqual(command_groups(events), dict(commands=4, groups=2, output_chars=12))

    def test_non_commands(self):
        self.assertEqual(command_groups([dict(type="turn.completed"),
                                         dict(type="item.completed", item=dict(type="agent_message"))]),
                         dict(commands=0, groups=0, output_chars=0))

    def test_incomplete_or_repeated_commands(self):
        for events in ([command(1)], [command(1, True)], [command(1), command(1)],
                       [command(1), command(1, True), command(1, True)]):
            with self.assertRaises(ValueError):
                command_groups(events)

    def test_pairs_use_input_including_cache_only_once(self):
        def sample(values):
            return {(arm, "test", i): dict(input=n, cached=n - 1, uncached=1, groups=g)
                    for i, (arm, n, g) in enumerate(values)}
        old = sample([("B", 5, 2), ("B", 6, 2), ("C", 7, 2), ("A", 50, 4)])
        new = sample([("B", 4, 1), ("B", 5, 2), ("C", 10, 3), ("A", 1, 1)])
        result = summarize(old, dict(reversed(list(new.items()))), "BC")
        self.assertEqual(result["before"]["input"], 18)
        self.assertEqual(result["after"]["input"], 19)
        changes = result["by_group_change"]
        self.assertEqual(changes["more"], dict(trials=1, input_delta=3, input_increases=1))
        self.assertEqual(changes["same"]["input_delta"], -1)
        self.assertEqual(changes["fewer"]["input_delta"], -1)
