"""Bounded cabinet presentation inventory and two action-label corrections.

Reads exact a77 only. Never installs, launches, or changes mechanics.
"""
from pathlib import Path
import csv, hashlib, io, json, re, sys
ROOT = Path(r'C:\Users\Player\Downloads\Germany Overhaul')
assert Path.cwd() == ROOT
sys.path.insert(0, str(ROOT / 'tools'))
from frozen_campaign_source import FrozenCampaignSource
from phase0_inventory import parse, get
from native_event_layers import event_blocks
OUT = ROOT / 'src/presentation92/cabinet'
BUILD = 'a77d755e60df68c1'
TARGET = 'db/events/GMO/political_continuity.txt'
sha = lambda b: hashlib.sha256(b).hexdigest()
def write(path, data):
    assert path.resolve().is_relative_to(OUT)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.read_bytes() == data, ('Frozen output differs', str(path))
    else:
        path.write_bytes(data)
def dump(name, obj):
    data = (json.dumps(obj, indent=2, ensure_ascii=True) + '\n').encode()
    write(OUT / name, data)
    return sha(data)
def plain(tree):
    return [(k, plain(v) if isinstance(v, list) else v) for k, v, *_ in tree]
def walk(tree, path=()):
    for k, v, *_ in tree:
        yield path + (k,), v
        if isinstance(v, list):
            yield from walk(v, path + (k,))
with FrozenCampaignSource(BUILD) as frozen:
    before = frozen.read(TARGET)[0]
    mods = frozen.read('config/mods.csv')[0]
    text = frozen.read('config/text.csv')[0]
    loc = {}
    for source in [text, mods]:
        for row in csv.reader(io.StringIO(source.decode('cp1252', errors='surrogateescape')), delimiter=';'):
            if len(row) > 1:
                loc[row[0]] = row[1]
    oldblocks = event_blocks(before)
    inventory = []
    for eid, (_, _, raw) in oldblocks.items():
        body = parse(raw.decode('cp1252'))[0][0][1]
        fields = []
        for field in ['name', 'desc', 'decision_desc']:
            value = get(body, field)
            if value is not None:
                fields.append({'field': field, 'native_value': value, 'English': loc.get(value, value)})
        actions = []
        for k, a, *_ in body:
            if k.startswith('action'):
                value = get(a, 'name')
                actions.append({'index': len(actions), 'native_value': value,
                                'English': loc.get(value, value), 'ordered_content': plain(a)})
        technical_predicates = [{'path': '/'.join(path), 'value': value}
                                for path, value in walk(body)
                                if path[-1] in ('local_flag', 'flag', 'event', 'minister', 'headofstate', 'headofgovernment')]
        inventory.append({'event_id': int(eid), 'country': get(body, 'country'),
                          'decision': bool(get(body, 'decision')), 'fields': fields,
                          'actions': actions, 'generated_requirement_sources': technical_predicates})
    assert len(inventory) == 23
    # These are presentation token replacements only, not localisation-key renames.
    changes = [('28734204', 'GMO_PC_WITHDRAW_ACK'), ('28734205', 'GMO_PC_TIMEOUT_ACK')]
    after = before
    rows = []
    for eid, key in changes:
        start, end, raw = oldblocks[eid]
        pattern = re.compile(rb'(?m)(\bname\s*=\s*)' + key.encode() + rb'(?=\s*(?:\r?\n|#|}))')
        replacement = b'"Accept Papen\'s caretaker government"'
        newraw, count = pattern.subn(lambda m: m[1] + replacement, raw)
        assert count == 1
        assert after.count(raw) == 1
        after = after.replace(raw, newraw, 1)
        oldtree = plain(parse(raw.decode('cp1252'))[0])
        newtree = plain(parse(newraw.decode('cp1252'))[0])
        expected = [(k, v) for k, v in oldtree]
        # Full ordered tree comparison with exactly one expected action-name value.
        def replace_name(nodes):
            return [(k, "Accept Papen's caretaker government" if k == 'name' and v == key
                     else replace_name(v) if isinstance(v, list) else v) for k, v in nodes]
        assert newtree == replace_name(oldtree)
        rows.append({'file': TARGET, 'event_id': int(eid), 'before_sha256': sha(raw),
                     'after_sha256': sha(newraw), 'old_key': key, 'old_English': loc[key],
                     'new_English': "Accept Papen's caretaker government"})
    newblocks = event_blocks(after)
    assert set(newblocks) == set(oldblocks)
    for eid in oldblocks:
        if eid not in {e for e, _ in changes}:
            assert oldblocks[eid][2] == newblocks[eid][2]
    # Exact token-only contract preserves encoding, all line endings and every non-token byte.
    assert after.decode('cp1252').encode('cp1252') == after
    assert before.count(b'\r') == after.count(b'\r') and before.count(b'\n') == after.count(b'\n')
    output = OUT / 'native' / TARGET
    write(output, after)
    write(OUT / 'inputs' / TARGET, before)
    parent_hash = dump('parent_manifest.json', {'build_id': BUILD, 'files': {TARGET: sha(before)}})
    dump('INVENTORY.json', {'build_id': BUILD, 'target': TARGET, 'before_sha256': sha(before),
         'localisation_inputs': {'config/mods.csv': sha(mods), 'config/text.csv': sha(text)},
         'events': inventory,
         'native_requirement_templates': {k: loc[k] for k in ['TC_LOCAL_FLAG', 'TCNOT_LOCAL_FLAG', 'TC_FLAG', 'TCNOT_FLAG']},
         'findings': ['All 23 event titles/descriptions and all action labels resolve to English.',
                      '28734200 has no decision_desc; the ordinary description supplies descriptive hover text.',
                      '28734200 decision/decision_trigger use GMO_POL_C local flags and minister predicates; action effects also set/clear these flags.',
                      'Native TC_LOCAL_FLAG/TCNOT_LOCAL_FLAG templates expose a flag-name placeholder in generated requirement text.',
                      'Shipped event commands documentation supports decision_desc as descriptive tooltip text, not a documented suppression control for requirement/effect lines.',
                      'No hidden/silent command field, generic template rewrite, flag rename, trigger move or action change is authored.',
                      'No captured UI image establishes whether this user report concerns the main prose or a generated tooltip.']})
    manifest = {'module': 'presentation92_cabinet_action_wording', 'source_parent_build': BUILD,
                'authoring': 'direct_native', 'registered': False, 'enabled': False,
                'scope': 'Two plain-language action labels only. Does not claim to suppress generated requirement/effect text.',
                'parent_manifest': 'src/presentation92/cabinet/parent_manifest.json',
                'parent_manifest_sha256': parent_hash,
                'files': [{'path': TARGET, 'source': output.relative_to(ROOT).as_posix(),
                           'before_sha256': sha(before), 'after_sha256': sha(after)}],
                'event_modules': [], 'changed_native_events': rows, 'new_event_ids': [], 'engine_tested': False}
    manifest_hash = dump('manifest.json', manifest)
    dump('CHECKS.json', {'status': 'PASS', 'manifest_sha256': manifest_hash,
         'events_inventoried': len(inventory), 'changed_fields': 2,
         'exact_ordered_AST_only_expected_names': True, 'all_other_events_byte_identical': True,
         'all_line_endings_preserved': True, 'cp1252_roundtrip': True,
         'gameplay_commands_guards_costs_dates_ids_unchanged': True,
         'generated_tooltip_issue_fixed': False, 'runtime_tested': False})
    print(json.dumps({'manifest_sha256': manifest_hash, 'after_sha256': sha(after), 'fields': rows}, indent=2))
