"""Fast offline integrity and regression checks for the field comparison."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import field_audit
import field_trial as field
import practical_blind as blind
import report
import run


class FieldTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.folder = Path(scratch.name) / 'panel'
        cases = report.read(field.CASES)
        self.arms = {'A': {}, 'B': {'AGENTS.md': b'test'}}
        with patch.object(field.subprocess, 'check_output', return_value='mock'):
            self.plan = field.make_plan(self.folder, {'studio': cases['studio']},
                                        self.arms, 'mock')
        self.plan_hash = run.digest(self.folder / 'plan.json')

    def simulate(self):
        for t in self.plan['trials']:
            f = self.folder / t['id']
            answer = f / 'answer.txt'
            answer.write_bytes(b'answer')
            events = f / 'events.jsonl'
            turn = [dict(type='item.completed', item=dict(type='agent_message', text='answer')),
                    dict(type='turn.completed', usage=dict(input_tokens=20, cached_input_tokens=5,
                                                           output_tokens=4))]
            events.write_text(''.join(json.dumps(e)+'\n' for e in turn), encoding='utf8')
            run.save(f / 'execution.json', dict(exit=0, unchanged=True, seconds=1,
                     answer=run.digest(answer), events=run.digest(events)))
        blind.blind(self.folder, self.plan)
        packet = self.folder / 'blind.json'
        run.save(self.folder / 'locked.json', dict(packet=run.digest(packet), ratings={
            k: dict(checks=[1]*6, reason='test') for k in report.read(packet)}))
        return run.digest(self.folder / 'locked.json')

    def test_reversed_pairs_and_no_rubric(self):
        trials = self.plan['trials']
        self.assertEqual(len(trials), 6)
        self.assertEqual(trials[0]['arm'], trials[3]['arm'])
        for a, b in zip(trials[::2], trials[1::2]):
            self.assertEqual(a['prompt'], b['prompt'])
            self.assertEqual(set(a['files']) ^ set(b['files']), {'AGENTS.md'})
            self.assertNotIn('checks', a['prompt'])
            self.assertNotIn('field_cases.json', a['files'])

    def test_audit_rejects_drift(self):
        digest = self.simulate()
        audit = lambda: field_audit.audit(self.folder, self.plan_hash, digest, self.arms)
        rows = audit()
        self.assertTrue(all(r['metrics']['uncached'] == 15 for r in rows))
        (self.folder / self.plan['trials'][0]['id'] / 'project' / 'unexpected').touch()
        with self.assertRaises(ValueError):
            audit()

    def test_reentry_control(self):
        case = report.read(field.CASES)['dispatchlog']
        namespace = {}
        exec(compile(case['files']['outbox.py'], 'outbox.py', 'exec'), namespace)
        for replace in (False, True):
            with self.subTest(replace=replace):
                q = namespace['Outbox']()
                q.put('t', 'first')
                sent, inner = [], []

                def sink(ticket, msg):
                    sent.append(msg)
                    if replace:
                        q.put(ticket, 'next')
                    inner.append(q.flush(ticket, lambda _, m: sent.append(m)))

                q.flush('t', sink)
                self.assertEqual(inner, [replace])
                self.assertEqual(sent, ['first', 'next'] if replace else ['first'])
                self.assertEqual(q.done, ['t'] * len(sent))
                self.assertEqual(q.queued, {})

    def test_path_escape(self):
        with self.assertRaises(ValueError):
            field.write_project(self.folder / 'bad', {'../outside': b'no'})


class ProjectTests(unittest.TestCase):
    def setUp(self):
        import field_project as project
        import field_evaluate as evaluator
        self.evaluator = evaluator
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name) / 'multi'
        self.arms = {'A': {}, 'C': {'AGENTS.md': b'test'}}
        with patch.object(project.subprocess, 'check_output', return_value='mock'):
            self.plan = project.prepare(self.root, self.arms, 'mock')
        self.checks = {k: True for k in evaluator.CHECKS}
        self.digests = run.digest(self.root/'plan.json'), run.digest(evaluator.PROBE)

        def fake_turn(*args, cwd, stdout, **kwargs):
            import subprocess
            with (cwd/'fees.py').open('ab') as f:
                f.write(b'# revision\n')
            answer = Path(stdout.name).with_name('answer.txt')
            answer.write_bytes(b'done')
            events = [dict(type='item.completed', item=dict(type='agent_message', text='done')),
                      dict(type='turn.completed', usage=dict(input_tokens=20, cached_input_tokens=5,
                                                            output_tokens=4))]
            for event in events:
                stdout.write((json.dumps(event)+'\n').encode())
            return subprocess.CompletedProcess(args, 0)

        with patch.object(project.subprocess, 'run', side_effect=fake_turn):
            project.execute(self.root, self.plan)
        self.first = self.root/self.plan['trials'][0]['id']

    def evaluate(self):
        with patch.object(self.evaluator, 'acceptance', return_value=self.checks):
            return self.evaluator.evaluate(self.root, *self.digests, self.arms)

    def test_two_distinct_revisions(self):
        rows = self.evaluate()
        self.assertEqual(len(rows), 12)
        self.assertNotEqual(rows[0]['files']['fees.py'], rows[1]['files']['fees.py'])
        self.assertTrue(all(r['metrics']['uncached'] == 15 for r in rows))

    def test_stale_intermediate_snapshot(self):
        (self.first/'1/artifact/fees.py').write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError, 'snapshot'):
            self.evaluate()

    def test_phase_two_must_use_phase_one(self):
        path = self.first/'2/execution.json'
        info = report.read(path)
        info['before'] = self.plan['trials'][0]['files']
        run.save(path, info)
        with self.assertRaisesRegex(ValueError, 'snapshot'):
            self.evaluate()

    def test_changed_answer(self):
        (self.first/'1/answer.txt').write_bytes(b'different')
        with self.assertRaisesRegex(ValueError, 'session'):
            self.evaluate()


class GuidanceTests(unittest.TestCase):
    def test_current_implementation_guide_is_available_before_commit(self):
        implementation = "skills/vegabond-code/references/local-implementation.md"
        with patch.object(field.blind, "guidance", return_value={}):
            files = field.guidance(run.ROOT, "mock")
        self.assertIn(implementation, files)
        self.assertIn(b"../vegabond-code/references/local-implementation.md",
                      files["skills/vegabond-scout/SKILL.md"])
        self.assertTrue(files[implementation].strip())

    def test_review_excerpt_and_whole_reads_are_distinct(self):
        from field_evaluate import reading_evidence

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            name = "skills/vegabond-review/references/local-review.md"
            path = root / name
            path.parent.mkdir(parents=True)
            section = "## Code review checks\nCheck the contract.\n### Detail\nRecheck."
            body = "# Local\n" + section + "\n## Next\nOther"
            path.write_text(body, encoding="utf8")
            events = root / "events.jsonl"

            def observe(*outputs):
                rows = [dict(type="item.completed", item=dict(type="command_execution",
                             aggregated_output=s)) for s in outputs]
                events.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf8")
                return reading_evidence(events, root, {name: "hash"})

            self.assertEqual(observe("## Code review checks"), dict(reads={}, review_sections=0))
            self.assertEqual(observe(section), dict(reads={}, review_sections=1))
            self.assertEqual(observe(body, body), dict(reads={name: 2}, review_sections=2))
