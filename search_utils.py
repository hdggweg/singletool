"""Shared offline fuzzy search for tools and shortcut records."""
import re
import unicodedata
from difflib import SequenceMatcher
from functools import lru_cache
from pypinyin import lazy_pinyin, Style

def normalize(text):
    text = unicodedata.normalize('NFKC', text).casefold()
    for old, new in [('windows', 'win'), ('control', 'ctrl'), ('escape', 'esc'), ('delete', 'del'), ('空格键','space'), ('空格','space'), ('徽标键','win')]:
        text = text.replace(old, new)
    return ''.join(c for c in text if c.isalnum())

@lru_cache(maxsize=4096)
def variants(text):
    return tuple(set([normalize(text), normalize(''.join(lazy_pinyin(text))), normalize(''.join(lazy_pinyin(text, style=Style.FIRST_LETTER)))]))

def field_score(term, text):
    query = normalize(term)
    if not query: return 0
    best = 0
    for value in variants(text):
        if query == value: best = max(best, 120)
        elif query in value: best = max(best, 95 + 15 * len(query) / max(len(value),1))
        elif len(query) >= 2:
            # Match nearby characters inside a long description, e.g. 域映 -> 域名映射.
            for start, char in enumerate(value):
                if char != query[0]: continue
                end = start
                for following in query[1:]:
                    end = value.find(following, end + 1)
                    if end < 0: break
                if end >= 0:
                    ratio = len(query) / (end - start + 1)
                    if ratio >= .5: best = max(best, 55 + ratio * 20)
            # Tolerate a minor typo in words/short names, without flooding results.
            if len(query) >= 3:
                candidates = [value] + [normalize(word) for word in re.findall(r'[a-zA-Z]+|[\u4e00-\u9fff]+', text)]
                ratio = max(SequenceMatcher(None, query, candidate).ratio() for candidate in candidates)
                if ratio >= .72: best = max(best, ratio * 70)
    return best

def rank_records(records, query):
    terms = [term for term in re.split(r'\s+', query.strip()) if normalize(term)]
    if not terms: return list(records)
    ranked = []
    for index, record in enumerate(records):
        fields = [record.get('name',''), record.get('description',''), record.get('category',''), *record.get('aliases',[])]
        scores = [max((field_score(term, field) for field in fields), default=0) for term in terms]
        if all(scores):
            score = sum(scores) + field_score(query, record.get('name','')) * .5
            ranked.append((-score, index, record))
    return [item[2] for item in sorted(ranked, key=lambda item: item[:2])]
