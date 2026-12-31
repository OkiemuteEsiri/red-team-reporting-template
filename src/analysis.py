"""Produces an evidence-based finding register and verifies whether each reported remediation is eligible for closure."""
from .core import InputError, choice, require_object, rows, text, timestamp, unique

SEVERITIES = {'critical', 'high', 'medium', 'low'}
STATES = {'open', 'fix_claimed', 'risk_accepted'}
KEYS = {'id', 'title', 'severity', 'owner', 'evidence_id', 'state', 'fixed_at', 'retest', 'accepted_ref'}


def assess(data):
    require_object(data, {'findings'}, 'assessment')
    seen, findings = set(), []
    for item in rows(data['findings'], 'findings'):
        require_object(item, KEYS, 'finding')
        fid = unique(item['id'], seen, 'finding ID')
        title = text(item['title'], 'title')
        severity = choice(item['severity'], SEVERITIES, 'severity')
        owner = text(item['owner'], 'owner')
        evidence = text(item['evidence_id'], 'evidence reference')
        state = choice(item['state'], STATES, 'state')
        retest = item['retest']
        fixed_at = timestamp(item['fixed_at'], 'fixed_at') if item['fixed_at'] is not None else None
        if state != 'fix_claimed' and (fixed_at is not None or retest is not None):
            raise InputError(f'{fid}: fix/retest fields require fix_claimed state')
        if state != 'risk_accepted' and item['accepted_ref'] is not None:
            raise InputError(f'{fid}: risk approval reference requires accepted state')
        if state == 'risk_accepted':
            text(item['accepted_ref'], 'risk approval reference')
            status, reason = 'accepted_not_closed', 'Documented exception; review on expiry.'
        elif state == 'open':
            status, reason = 'open', 'Remediation still required.'
        else:
            if fixed_at is None:
                raise InputError(f'{fid}: claimed fix needs fixed_at')
            status, reason = 'pending_retest', 'Independent passing retest is missing.'
            if retest is not None:
                require_object(retest, {'result', 'at', 'tester', 'evidence_id'}, 'retest')
                result = choice(retest['result'], {'pass', 'fail'}, 'retest result')
                at = timestamp(retest['at'], 'retest time')
                tester = text(retest['tester'], 'retest reviewer')
                retest_evidence = text(retest['evidence_id'], 'retest evidence')
                if at <= fixed_at or tester == owner or retest_evidence == evidence:
                    status, reason = 'invalid_retest', 'Require later, independent test and distinct evidence.'
                elif result == 'fail':
                    status, reason = 'retest_failed', 'Remediation remains open.'
                else:
                    status, reason = 'verified_closed', 'Independent later retest passed.'
        findings.append(dict(id=fid, title=title, severity=severity, owner=owner, evidence=evidence,
                             status=status, reason=reason))
    findings.sort(key=lambda f: f['id'])
    return {'mode': 'synthetic-offline', 'total': len(findings),
            'verified_closed': sum(f['status'] == 'verified_closed' for f in findings),
            'critical_high_unclosed': sum(f['severity'] in {'critical', 'high'} and f['status'] != 'verified_closed' for f in findings),
            'findings': findings}
