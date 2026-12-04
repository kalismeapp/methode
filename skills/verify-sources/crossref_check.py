"""Independent check: each DOI in the results is resolved on Crossref, and its
first author and year are compared to the citation. MIT license.

Input: a JSON list of objects {"unit": ..., "references": [{"doi": ..., "citation": ...}]}.
Output: a detailed JSON file, and on the console only the mismatches and the total."""
import json, sys, re, urllib.request, urllib.parse, time

res = json.load(open(sys.argv[1]))
out = []
for u in res:
    for r in u.get('references', []):
        doi = (r.get('doi') or '').strip()
        if not doi:
            continue
        doi = re.sub(r'^(https?://(dx\.)?doi\.org/|doi:)', '', doi, flags=re.I)
        url = 'https://api.crossref.org/works/' + urllib.parse.quote(doi)
        m = None
        for attempt in range(5):  # Crossref returns 500 errors and transient delays: retry
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'method-crossref-check/1.0'})
                with urllib.request.urlopen(req, timeout=30) as h:
                    m = json.load(h)['message']
                break
            except Exception:
                time.sleep(3 + 3 * attempt)
        try:
            if m is None:
                raise RuntimeError('Crossref silent after 5 attempts')
            title = (m.get('title') or [''])[0]
            authors = [a.get('family', '') for a in m.get('author', [])]
            years = {x for x in ((m.get(k, {}).get('date-parts') or [[None]])[0][0]
                                 for k in ('issued', 'published-print', 'published-online')) if x}
            year = min(years) if years else None
            cit = r['citation']
            family = authors[0].lower().split() if authors else []
            ok_author = bool(family) and family[-1] in cit.lower()
            ok_year = any(str(x) in cit for x in years)
            state = 'OK' if ok_author and ok_year else 'MISMATCH'
        except Exception as e:
            title, authors, year, state = str(e), [], None, 'NOT_FOUND'
        out.append({'unit': u['unit'], 'doi': doi, 'state': state,
                    'crossref': f"{', '.join(authors[:3])} {year} · {title[:90]}",
                    'citation': r['citation'][:140]})
        time.sleep(0.2)
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)
for o in out:
    if o['state'] != 'OK':
        print(o['unit'], o['state'], o['doi'], '|', o['crossref'], '| cit:', o['citation'])
print('DOIs checked:', len(out), '· OK:', sum(o['state'] == 'OK' for o in out))
sys.exit(1 if any(o['state'] != 'OK' for o in out) else 0)
