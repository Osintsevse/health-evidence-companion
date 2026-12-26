"""Read-only follow-up candidates from an authorized file-ledger snapshot."""
import importlib.util
from pathlib import Path


_spec = importlib.util.spec_from_file_location('file_ledger', Path(__file__).with_name('file_ledger.py'))
ledger = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ledger)

_PLAN_KINDS = {'planned_followup', 'recommendation'}
_AMBIGUOUS_KINDS = {'follow_up', 'followup', 'follow-up'}
_DISPOSITIONS = {'completed', 'deferred', 'cancelled'}
_FIELDS = {'start', 'end', 'label', 'precision', 'status', 'evidence', 'assessed_on'}


def _check_day(value):
    if not isinstance(value, str) or not ledger.check_date(value, 'day'):
        raise ValueError('Expected a calendar day in YYYY-MM-DD format')


def _review(data):
    if not isinstance(data, dict) or data.keys() - _FIELDS:
        raise ValueError('Invalid follow-up review fields')
    if not data:
        return
    for key in ('label', 'precision', 'evidence'):
        value = data.get(key)
        if key == 'evidence' or value is not None:
            if not isinstance(value, str) or not value.strip():
                raise ValueError('Review requires evidence and nonblank text')
    if data.get('status', 'open') not in _DISPOSITIONS | {'open', 'due'}:
        raise ValueError('Invalid reviewed disposition')
    start, end = data.get('start'), data.get('end')
    for value in (start, end):
        if value is not None:
            _check_day(value)
    if start and end and start > end:
        raise ValueError('Inverted follow-up window')
    if data.get('status') == 'due':
        assessed = data.get('assessed_on')
        _check_day(assessed)
        if start or not end or assessed > end or data.get('precision') != 'approximate':
            raise ValueError('An approximate due review requires only an inclusive end and assessment day')
    elif 'assessed_on' in data:
        raise ValueError('Only an approximate due review accepts an assessment day')


def _window(raw, review):
    start, end = review.get('start'), review.get('end')
    if start or end:
        return start, end, review.get('precision') or ('day' if start == end else 'window')
    # Compare source precision directly. A year or month never acquires a day.
    precision = {4: 'year', 7: 'month', 10: 'day'}.get(len(raw))
    if precision:
        try:
            if ledger.check_date(raw, precision):
                return raw, raw, precision
        except ValueError:
            pass  # A free-text field may also be an invalid date.
    return None, None, review.get('precision') or 'unknown'


def _status(row, review, start, end, as_of):
    if row['review_status'] not in ledger.REVIEWED:
        return 'needs_review'
    kind = row['entry_kind']
    # A legacy follow-up label alone may refer to an encounter or a plan.
    if kind in _AMBIGUOUS_KINDS and not (row.get('followup_raw') or '').strip() and not review:
        return 'needs_review'
    reviewed = review.get('status')
    # A completed encounter can itself recommend another visit.
    disposition = (row.get('completion_status_raw') or '').strip().casefold()
    if kind in _PLAN_KINDS and disposition in _DISPOSITIONS:
        if reviewed and reviewed != disposition:
            return 'needs_review'
        return disposition
    if reviewed in _DISPOSITIONS:
        return reviewed
    if not start and not end:
        if kind == 'recommendation' and not row.get('followup_raw') and not review:
            return 'needs_review'
        return 'unspecified'
    if end and as_of[:len(end)] > end:
        return 'window_passed_unconfirmed'
    if reviewed == 'due':
        # The review says the window is open now. Its actual first day is unknown.
        return 'due' if as_of >= review['assessed_on'] else 'unspecified'
    first = start or end
    return 'upcoming' if as_of[:len(first)] < first else 'due'


def build_register(tables, as_of, reviews=None):
    """Classify effective plans using an explicit local day and private reviews.

    Reviews are keyed by entry ID. Each includes evidence and optionally a
    label, precision, inclusive ISO day bounds and a disposition. An approximate
    'due' assessment needs assessed_on and end, leaving start unknown. Passing
    a window cannot establish nonattendance. No reminders or writes occur.
    """
    _check_day(as_of)
    if reviews is None:
        reviews = {}
    if not isinstance(reviews, dict):
        raise ValueError('Expected reviews keyed by entry ID')
    plans = {key: row for key, row in ledger.effective(tables, 'clinical_entries').items()
             if row.get('followup_raw') or row['entry_kind'] in _PLAN_KINDS | _AMBIGUOUS_KINDS}
    if reviews.keys() - plans.keys():
        raise ValueError('Recheck follow-up reviews against the current plans')
    result = []
    for key, row in plans.items():
        review = reviews.get(key, {})
        _review(review)
        raw = (row.get('followup_raw') or '').strip()
        date_text = raw or (row['statement_raw'].strip() if row['entry_kind'] == 'planned_followup' else '')
        start, end, precision = _window(date_text, review)
        result.append(dict(row, start=start, end=end, precision=precision,
                           assessed_on=review.get('assessed_on'),
                           label=review.get('label') or raw or row['statement_raw'],
                           evidence=review.get('evidence'),
                           status=_status(row, review, start, end, as_of)))
    return sorted(result, key=lambda r: (r['start'] or r['end'] or '~', r['entry_id']))
