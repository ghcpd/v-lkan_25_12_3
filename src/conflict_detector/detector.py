import json
from collections import Counter, defaultdict
from typing import List, Dict, Any, Tuple
import re

# Core functionality: detect conflicts in multi-annotator labels

def load_jsonl(path: str) -> List[dict]:
    samples = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            samples.append(json.loads(line))
    return samples


def make_label(ann: dict) -> str:
    # Combine intent + urgency into a single label string for conflict detection
    intent = ann.get('intent') or ann.get('label') or ''
    urgency = ann.get('urgency') or ''
    label = intent.strip()
    if urgency:
        label = f"intent={label}|urgency={urgency.strip()}"
    return label


def labels_by_annotator(sample: dict) -> List[Dict[str, str]]:
    out = []
    for a in sample.get('annotations', []):
        out.append({'annotator': a.get('annotator', 'unknown'), 'label': make_label(a)})
    return out


def detect_conflict(sample: dict) -> Tuple[bool, dict]:
    """Return (is_conflict, details)

    details includes field-level disagreement (intent, urgency) and per-annotator labels.
    """
    anns = sample.get('annotations', [])
    intents = [a.get('intent') for a in anns if 'intent' in a]
    urgencies = [a.get('urgency') for a in anns if 'urgency' in a]

    intent_conflict = len(set([i for i in intents if i is not None])) > 1
    urgency_conflict = len(set([u for u in urgencies if u is not None])) > 1

    is_conflict = intent_conflict or urgency_conflict

    details = {
        'intent_conflict': intent_conflict,
        'urgency_conflict': urgency_conflict,
        'unique_intents': sorted(set([i for i in intents if i is not None])),
        'unique_urgencies': sorted(set([u for u in urgencies if u is not None])),
    }
    return is_conflict, details


def extract_conflict_samples(samples: List[dict]) -> List[dict]:
    conflicts = []
    for s in samples:
        is_conflict, details = detect_conflict(s)
        if is_conflict:
            conflicts.append(s)
    return conflicts


# Simple heuristic label suggestion (not just majority)
KEYWORD_MAP = {
    'bug': [r'bug', r'error', r'fail', r'crash', r'exception', r'unexpected'],
    'feature': [r'feature', r'add', r'implement', r'could you', r'could we', r'would be nice'],
    'support': [r'how to', r'tutorial', r'document', r'help', r'how do i', r'question'],
    'billing': [r'bill', r'billing', r'charge', r'refund', r'payment', r'invoice']
}


def text_keyword_score(text: str) -> Counter:
    text = text.lower()
    cnt = Counter()
    for label, patterns in KEYWORD_MAP.items():
        for p in patterns:
            if re.search(p, text):
                cnt[label] += 1
    return cnt


def majority_vote(items: List[str]) -> Tuple[str,int]:
    if not items:
        return '', 0
    c = Counter(items)
    top, count = c.most_common(1)[0]
    return top, count


def suggest_label(sample: dict) -> dict:
    """Produce a suggested label + confidence and explanation for a sample.

    Process:
    - Compute majority label for intent and urgency separately.
    - Use text keyword heuristics to break ties or increase confidence.
    - Provide reasoning text and final suggested label in combined format.
    """
    anns = sample.get('annotations', [])
    intents = [a.get('intent') for a in anns if 'intent' in a]
    urgencies = [a.get('urgency') for a in anns if 'urgency' in a]

    suggested = {'intent': None, 'urgency': None}
    reasoning_parts = []

    if intents:
        maj_intent, maj_count = majority_vote(intents)
        # tie detection
        intent_counts = Counter(intents)
        if len(intent_counts) > 1 and list(intent_counts.values()).count(maj_count) > 1:
            # tie(s) exist, break with keywords
            keywords = text_keyword_score(sample.get('text', ''))
            if keywords:
                best_kw, kw_count = keywords.most_common(1)[0]
                suggested['intent'] = best_kw
                reasoning_parts.append(f"Intent tie; chose '{best_kw}' because text contains {kw_count} matching keyword(s).")
            else:
                suggested['intent'] = maj_intent
                reasoning_parts.append(f"Intent tie; using majority label '{maj_intent}'.")
        else:
            suggested['intent'] = maj_intent
            reasoning_parts.append(f"Intent majority is '{maj_intent}' ({maj_count}/{len(intents)} annotators).")

    if urgencies:
        maj_urg, maj_u_count = majority_vote(urgencies)
        u_counts = Counter(urgencies)
        if len(u_counts) > 1 and list(u_counts.values()).count(maj_u_count) > 1:
            # tie for urgency, fallback to majority
            suggested['urgency'] = maj_urg
            reasoning_parts.append(f"Urgency tie; using majority label '{maj_urg}'.")
        else:
            suggested['urgency'] = maj_urg
            reasoning_parts.append(f"Urgency majority is '{maj_urg}' ({maj_u_count}/{len(urgencies)} annotators).")

    # Add confidence heuristic: proportion of annotators in agreement (averaged per-field)
    intent_conf_score = 1.0
    urgency_conf_score = 1.0
    if intents:
        intent_conf_score = Counter(intents)[suggested['intent']] / len(intents)
    if urgencies:
        urgency_conf_score = Counter(urgencies)[suggested['urgency']] / len(urgencies)

    confidence = (intent_conf_score + urgency_conf_score) / (2 if intents and urgencies else 1)

    # Final combined label
    final_label = suggested['intent'] or ''
    if suggested['urgency']:
        final_label = f"intent={final_label}|urgency={suggested['urgency']}"

    reasoning = " ".join(reasoning_parts)

    # If annotators disagree a lot (low confidence), flag further reasons
    disagreements = []
    if len(set([a.get('intent') for a in anns if 'intent' in a])) > 1:
        disagreements.append('annotators differ on intent')
    if len(set([a.get('urgency') for a in anns if 'urgency' in a])) > 1:
        disagreements.append('annotators differ on urgency')

    # Provide possible causes
    causes = []
    text = sample.get('text', '')
    if not text or len(text.strip()) < 10:
        causes.append('short or incomplete text may be ambiguous')
    if any(x in text.lower() for x in ['and', 'also', ';', '/', 'but']):
        causes.append('text contains multiple clauses/aspects, possibly multiple intents')
    if not KEYWORD_MAP or not text_keyword_score(text):
        causes.append('no strong lexical indicators present; guidelines may be needed to disambiguate')

    if not causes:
        causes.append('ambiguous or multi-aspect content')

    explanation = {
        'confidence': round(confidence, 3),
        'reasoning': reasoning,
        'disagreements_summary': disagreements,
        'possible_causes': causes
    }

    return {
        'suggested_label': final_label,
        'explanation': explanation
    }


def transform_sample(sample: dict) -> dict:
    """Transform a single sample into the requested output structure."""
    out = {
        'id': sample.get('id'),
        'text': sample.get('text'),
        'labels': labels_by_annotator(sample),
        'is_conflict': False,
        'conflict_reason': None,
        'suggested_label': None,
        'suggestion_explanation': None
    }

    is_conflict, details = detect_conflict(sample)
    out['is_conflict'] = is_conflict
    if is_conflict:
        # build a human-friendly conflict reason
        parts = []
        if details['intent_conflict']:
            parts.append('annotators disagree on intent')
        if details['urgency_conflict']:
            parts.append('annotators disagree on urgency')
        out['conflict_reason'] = '; '.join(parts)

        # add suggested label + explanation
        sugg = suggest_label(sample)
        out['suggested_label'] = sugg['suggested_label']
        out['suggestion_explanation'] = sugg['explanation']

    return out


def process_file(infile: str, outfile: str, conflict_only: bool=True) -> dict:
    """Process a JSONL dataset and write results to outfile.

    Returns a summary dict for reporting.
    """
    samples = load_jsonl(infile)
    results = []
    conflicts = 0
    for s in samples:
        t = transform_sample(s)
        if conflict_only and not t['is_conflict']:
            continue
        results.append(t)
        if t['is_conflict']:
            conflicts += 1

    with open(outfile, 'w', encoding='utf-8') as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    return {'total_samples': len(samples), 'output_samples': len(results), 'conflicts_found': conflicts}
