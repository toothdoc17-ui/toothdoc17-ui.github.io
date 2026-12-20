#!/usr/bin/env python3
"""From a read_doc JSON, emit update_doc args: page breaks before main sections, keep-with-next on subheads."""
import json, sys
d = json.load(open(sys.argv[1]))
d = d.get('content', d)
t = d['tabs'][0]['documentTab']; body = t['body']['content']
NOBREAK = {"What's New", "Coming Later"}
def ptext(p): return ''.join(e.get('textRun', {}).get('content', '') for e in p['elements'])
reqs = []
for i, el in enumerate(body):
    if 'table' in el:
        row = el['table']['tableRows'][0]['tableCells']
        if len(row) == 2:
            heads = [x for x in row[1]['content'] if 'paragraph' in x and x['paragraph'].get('paragraphStyle', {}).get('namedStyleType') == 'HEADING_1']
            if heads:
                title = ptext(heads[0]['paragraph']).strip()
                prev = body[i - 1]
                if title not in NOBREAK and 'paragraph' in prev:
                    reqs.append({"updateParagraphStyle": {"range": {"startIndex": prev['startIndex'], "endIndex": prev['endIndex']},
                                 "paragraphStyle": {"pageBreakBefore": True}, "fields": "pageBreakBefore"}})
                    print('break before', title, file=sys.stderr)
    elif 'paragraph' in el:
        st = el['paragraph'].get('paragraphStyle', {}).get('namedStyleType')
        if st in ('HEADING_2', 'HEADING_3'):
            prev = body[i - 1]
            if 'paragraph' in prev and prev['paragraph'].get('paragraphStyle', {}).get('namedStyleType') == 'NORMAL_TEXT' and 0 < len(ptext(prev['paragraph']).strip()) < 80 and ptext(prev['paragraph']).strip().isupper():
                reqs.append({"updateParagraphStyle": {"range": {"startIndex": prev['startIndex'], "endIndex": prev['endIndex']},
                             "paragraphStyle": {"keepWithNext": True}, "fields": "keepWithNext"}})
            reqs.append({"updateParagraphStyle": {"range": {"startIndex": el['startIndex'], "endIndex": el['endIndex']},
                         "paragraphStyle": {"keepWithNext": True}, "fields": "keepWithNext"}})
print(json.dumps({"requests": reqs, "writeControl": {"requiredRevisionId": d['revisionId']}}))
print(len(reqs), 'requests', file=sys.stderr)
