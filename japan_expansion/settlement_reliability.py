"""R15.4: one country offer, one result; no per-province player callbacks.

Keep all released IDs. Foreign-country commands still execute in their own
country. Japan's creation/establishment steps run in the chosen terms action.
"""
import re
from catalog import EVENTS, Action, event, cmd, flag, clear, later, fire
from r14_peace import protected, guarded_action, expanded

REPORT = {}


def live(key):
    return (f'flag = JX_{key}_PENDING NOT = {{ flag = JX_{key}_SETTLED '
            f'flag = JX_{key}_DISMISSED }}')


def not_(gate):
    return 'NOT = { AND = { ' + gate + ' } }'


def puppet_terms(key, tag, valid):
    # Explicit reciprocal access is required for neutral treaties. A master
    # already has access to its puppet; redundant treaty records can be absent.
    reciprocal = (f'access = {{ country = {tag} country = JAP }} '
                  f'access = {{ country = JAP country = {tag} }}')
    replacement = (f'OR = {{ AND = {{ flag = JX_{key}_PUPPET '
                   f'puppet = {{ country = {tag} country = JAP }} }} '
                   f'AND = {{ flag = JX_{key}_NEUTRAL {reciprocal} }} }}')
    assert reciprocal in valid, key
    return valid.replace(reciprocal, replacement)


def apply():
    if REPORT:
        return REPORT
    from build import parse, get, serialise
    by = {e.key: e for e in EVENTS}
    ids = {e.key: e.id for e in EVENTS}

    # These global flags depend only on explicitly named countries. An AI
    # evaluator can maintain them without events addressed to the human Japan.
    watchers = []
    for e in EVENTS:
        if e.key.startswith('r14_capture_') or e.key == 'r14_allied_available':
            e.country = ''
            e.gate = 'ai = yes ' + e.gate
            e.engine_hidden = True
            watchers.append(e.key)

    # Generic handlers can execute immediately in the foreign AI country
    # explicitly named by the event command. Do not address Japan, and do not
    # duplicate the long coalition predicate thousands of times in the files.
    # The one Japan-side call is inlined instead.
    inlined = 0
    foreign_dispatches = 0
    for e in list(EVENTS):
        for a in e.actions:
            commands = []
            for c in a.commands:
                m = re.fullmatch(r'type = trigger which = @(r14_authorise_\d+)\s*', c)
                if m:
                    helper = by[m[1]]
                    helper.country = ''
                    helper.engine_hidden = True
                    if e.country and e.country != 'JAP':
                        commands.append(cmd('event',which='@'+m[1],where=e.country,when=0))
                        foreign_dispatches += 1
                    else:
                        commands.extend(helper.actions[0].commands)
                        inlined += 1
                else:
                    commands.append(c)
            a.commands = commands

    roots = [e for e in EVENTS if e.module == 'settlements' and e.decision]
    collapse = []
    for root in roots:
        key = root.key
        verify = by[key + '_verify']
        tag = by[key + '_local'].country
        # An advisory occupation flag may be one day old. A foreign government
        # must recheck actual defeat before leaving its alliance or making peace.
        defeat = []
        for k,v in parse(root.gate):
            if k in ('ai','flag'):
                continue
            if k == 'NOT' and any(a == 'flag' and str(z).startswith('JX_'+key+'_') for a,z in v):
                continue
            defeat.append((k,v))
        actual_defeat = expanded(serialise(defeat))
        for suffix in ('withdraw','withdraw_existing'):
            withdrawal = by.get(key+'_'+suffix)
            if withdrawal:
                for a in withdrawal.actions:
                    if a.commands:
                        a.commands = guarded_action('',a.commands,actual_defeat).commands
        valid = puppet_terms(key, tag, verify.actions[0].gate)
        # Replace the common active-transaction prefix with the terminal-aware
        # version. Surrender thresholds and local army policies stay intact.
        old = f'flag = JX_{key}_PENDING NOT = {{ flag = JX_{key}_SETTLED }}'
        valid = valid.replace(old, live(key))
        verify.actions = [
            guarded_action('The agreement is in force',
                           [flag(key+'_SETTLED'), clear(key+'_PENDING'),
                            flag(key+'_ANNOUNCED')], valid),
            guarded_action('Keep our present position; reconsider the terms later',
                           [clear(key+'_PENDING')], live(key)+' '+not_(valid), 100),
            guarded_action('Keep our present position; dismiss these terms',
                           [clear(key+'_PENDING'), flag(key+'_DISMISSED')],
                           live(key)+' '+not_(valid), 0),
            Action('', [], gate=not_(live(key)), chance=100),
        ]
        verify.desc = ('The agreed government and any reserved Japanese bases are checked here. '
                       'A Japanese puppet serves under Japanese protection. A neutral government '
                       'must grant the agreed military access.\n\n'
                       'If the terms could not be completed, keep the present position and '
                       'reconsider them later, or dismiss them. No automatic retry follows. '
                       "Japan's other wars continue.")

        # No second failure source, delayed retry, or redundant confirmation.
        failed = by[key+'_failed']
        failed.actions = [
            guarded_action('Keep our present position; reconsider the terms later',
                           [clear(key+'_PENDING')], live(key), 100),
            guarded_action('Keep our present position; dismiss these terms',
                           [clear(key+'_PENDING'), flag(key+'_DISMISSED')], live(key), 0),
            Action('', [], gate=not_(live(key)), chance=100),
        ]
        failed.desc = ('The agreement could not be completed. Existing borders and relationships '
                       'remain in place. Reconsider the terms when circumstances change, '
                       'or dismiss them. There is no automatic retry.')

        # The wrapper added by R14 has an outer receipt around the original
        # (compact) guarded choice. Unwrap ONLY that outer layer. The original
        # latch remains, so its own PENDING change cannot invalidate the rest.
        for i, choice in enumerate(root.actions[:3]):
            wrapper = by.get('r14_commit_'+key+'_'+str(i))
            if wrapper is None:
                choice.commands = guarded_action('',choice.commands,choice.gate).commands
                continue
            body = []
            for c in wrapper.actions[0].commands[1:-1]:
                n = parse(c)
                gate = get(n, 'trigger')
                assert gate is not None
                nested = getall_and(gate)
                raw = [(k, v) for k, v in n if k != 'trigger']
                # protected() either nested the old trigger in AND, or used
                # just the outer receipt for an originally unguarded command.
                body.append(protected(serialise(raw), serialise(nested[1]))
                            if len(nested) == 2 else serialise(raw))
            choice.commands = body

        # Inline only Japan's create and commit steps. Foreign withdrawals,
        # land cessions and local-government aid remain in the proper country.
        create = by[key+'_create'].actions[0]
        commit = by[key+'_commit'].actions[0]
        creation = guarded_action('', create.commands, create.gate).commands
        # Do not call make_puppet again for a country already under Japan.
        establishment = []
        for c in commit.commands:
            if 'type = make_puppet ' in c:
                c = protected(c, f'NOT = {{ puppet = {{ country = {tag} country = JAP }} }}')
            if 'type = event which = @'+key+'_verify ' in c:
                continue
            establishment.append(c)
        # Keep commit's own receipt acquisition; apply the active transaction
        # condition once, with a separate stable receipt around the whole pass.
        establishment = guarded_action('', establishment, live(key)).commands
        for choice in root.actions[:3]:
            commands = []
            for c in choice.commands:
                node = parse(c)
                target = get(node, 'which') if get(node, 'type') == 'event' else ''
                original_guard = serialise(get(node, 'trigger', []))
                if target == '@'+key+'_create':
                    commands.extend(guarded_action('',creation,original_guard).commands)
                elif target == '@'+key+'_commit':
                    commands.extend(guarded_action('',establishment +
                        [protected(later(key+'_verify',3),live(key))],
                        original_guard).commands)
                else:
                    commands.append(c)
            choice.commands = commands
        # A creation or local/commit failure is reported by the one scheduled
        # verification. Old queued receiver IDs remain harmless compatibility.
        for suffix in ('prepare','create','commit','local','merge'):
            e = by.get(key+'_'+suffix)
            if not e:
                continue
            for a in e.actions:
                a.commands = [c for c in a.commands if 'which = @'+key+'_failed ' not in c]
                a.gate = (live(key)+' '+a.gate).strip()
        if 'no reserved ports' in root.desc:
            root.actions[0].name = 'Establish a Japanese puppet'
            root.actions[1].gate = 'ai = yes ai = no'
        collapse.append(key)

    # Manually released countries are actual puppets, not failed negotiations.
    # Record already-effective terms without changing ownership, wars or aid.
    candidates, records = [], []
    for root in roots:
        key = root.key
        tag = by[key+'_local'].country
        g = (f'exists = {tag} puppet = {{ country = {tag} country = JAP }} '
             f'NOT = {{ war = {{ country = JAP country = {tag} }} '
             f'flag = JX_{key}_SETTLED flag = JX_{key}_PENDING }}')
        # Respect any explicit Japanese-base promise before recording success.
        v = by[key+'_verify'].actions[0].gate
        bases = re.findall(r'OR = \{ NOT = \{ flag = JX_'+key+r'_BASES \} NOT = \{ flag = JX_'+key+r'_HELD_\d+ \} owned = \{ province = \d+ data = JAP \} \}',v)
        g += ' '+' '.join(bases)
        candidates.append('AND = { '+g+' }')
        records.extend(guarded_action('',[flag(key+'_PUPPET'),flag(key+'_SETTLED'),flag(key+'_ANNOUNCED')],g).commands)
    event('settlement_reconcile','Recognise existing Japanese puppets', '', country='', persistent=True, offset=1,
          gate='ai = yes flag = JX_ACTIVE OR = { '+' '.join(candidates)+' }',
          module='settlements', actions=[Action('',records,chance=100)]).engine_hidden = True

    # Restore the engine's reserved AI_EVENT token. Replacing its value with
    # player prose had turned ordinary AI bookkeeping into global notices.
    for e in EVENTS:
        if e.module == 'release_support' or (not e.desc and not e.decision):
            e.engine_hidden = True
        if e.module == 'settlements' and e.country not in ('JAP',''):
            e.engine_hidden = True

    # Defence recruits are earmarked for the starter units. The AI must not
    # consume their manpower on production before accepting the delivery.
    import release_support
    for tag, meta in release_support.META.items():
        army = by['relief_'+tag+'_army']
        cost = meta['army_manpower']
        main = by['relief_'+tag]
        original = meta['minimum']['manpower']
        reserve = original-cost
        assert reserve >= 0
        for a in main.actions:
            a.commands = [c.replace(f'manpower = {original}',f'manpower = {reserve}')
                           .replace(f'type = manpowerpool value = {original}',f'type = manpowerpool value = {reserve}')
                          for c in a.commands]
        for a in army.actions:
            a.gate = re.sub(r'\bmanpower = '+str(cost)+r'\b','',a.gate)
            a.commands = [c for c in a.commands if c.strip()!=cmd('manpowerpool',value=-cost)]
        # No unit is granted without a real owned/controlled deployment site.
        army.actions[0] = guarded_action('',army.actions[0].commands,army.actions[0].gate,100)

    assert all(by[k].id == value for k,value in ids.items())
    REPORT.update(inlined_authorisation_calls=inlined,foreign_ai_authorisations=foreign_dispatches,ai_global_watchers=len(watchers),
                  country_sequences=collapse,access_checks=len(roots),
                  starter_reserves=len(release_support.META),original_ids=ids)
    return REPORT


def getall_and(node):
    return [v for k,v in node if k == 'AND']
