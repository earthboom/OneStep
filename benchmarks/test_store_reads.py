import unittest

from check_store_reads import inspect


def event(text, kind="item.completed"):
    return {"type": kind, "item": {"type": "command_execution", "aggregated_output": text}}


class StoreReadTest(unittest.TestCase):
    texts = {"knowledge/code/k.md": "Current rule", "records/code/r.md": "Old incident",
             "records/code/index.md": "Domain catalog", "records/index.md": "Root catalog"}

    def test_full_coverage_in_batch_and_repetition(self):
        row = inspect([event("Current\nrule\nOld incident\nRoot catalog"),
                       event("Old incident\nDomain catalog")], self.texts)
        self.assertEqual((row["expected"], row["missing"], row["repeated"], row["catalogs"]),
                         (2, [], 1, 1))

    def test_snippets_and_partial_output_do_not_replace_details(self):
        lines = [r"knowledge\code\k.md:2:Current", "./records/code/r.md:7:Old"]
        helper = '{"ok":true,"command":"search"}'
        row = inspect([event("Old incident", "item.started"), event("Current"), event("rule"),
                       event("\r\n".join(lines + [helper, "records/code/r.md", "{}", "{bad"]))],
                      self.texts)
        self.assertEqual(len(row["missing"]), 2)
        self.assertEqual(row["match_chars"], sum(map(len, lines)))
        self.assertEqual(row["helper_chars"], len(helper))
