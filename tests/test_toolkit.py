import copy
import json
import tempfile
import unittest
from pathlib import Path
from toolkit import validate, compile_prompt, compare_identity, append_log, read_json, main

class ToolkitTests(unittest.TestCase):
    def setUp(self):
        self.project = {'name':'Demo', 'identity':{'hair':'black'}, 'scene':{'action':'walking'}, 'references':[{'id':'b','scope':'light','priority':2},{'id':'a','scope':'face','priority':1}]}

    def test_valid(self):
        self.assertEqual(validate(self.project), self.project)

    def test_missing_identity(self):
        with self.assertRaises(ValueError): validate({'name':'Demo'})

    def test_scene_override(self):
        self.project['scene']['HAIR'] = 'red'
        with self.assertRaises(ValueError): validate(self.project)

    def test_reference_sort(self):
        prompt = compile_prompt(self.project)
        self.assertLess(prompt.index('1. a'), prompt.index('2. b'))
        self.assertIn('LOCKED IDENTITY', prompt)

    def test_duplicate_reference(self):
        self.project['references'].append(self.project['references'][0])
        with self.assertRaises(ValueError): validate(self.project)

    def test_bool_priority(self):
        self.project['references'][0]['priority'] = True
        with self.assertRaises(ValueError): validate(self.project)

    def test_identity_diff(self):
        other = copy.deepcopy(self.project)
        other['identity']['hair'] = 'red'
        self.assertEqual(compare_identity(self.project, other), {'hair':{'approved':'black','candidate':'red'}})

    def test_temporary_change_not_identity(self):
        other = copy.deepcopy(self.project)
        other['scene']['action'] = 'sitting'
        self.assertEqual(compare_identity(self.project, other), {})

    def test_log_append(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'log.jsonl'
            append_log(path, 'S1','demo','planned')
            append_log(path, 'S1','demo','rejected','continuity')
            self.assertEqual([json.loads(line)['status'] for line in path.read_text().splitlines()], ['planned','rejected'])

    def test_invalid_status(self):
        with self.assertRaises(ValueError): append_log('unused.jsonl','S1','demo','fake')

    def test_example(self):
        self.assertIn('Demo fictional character', compile_prompt(read_json(Path(__file__).resolve().parents[1]/'examples/character.json')))

if __name__ == '__main__': unittest.main()
