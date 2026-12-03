import json, io, contextlib, warnings, sys
from multiprocessing import Pool
def run(item):
    i, a = item
    out, errs = {}, []
    for kind in ['stats','ml']:
        out[kind] = []
        for ex in a[kind]:
            ns, buf = {}, io.StringIO()
            try:
                with warnings.catch_warnings(record=True) as w, contextlib.redirect_stdout(buf):
                    warnings.simplefilter('always')
                    exec(a['setup'], ns); exec(ex['code'], ns)
                bad = {str(x.category.__name__)+': '+str(x.message)[:100] for x in w if 'Deprecat' not in x.category.__name__}
                if bad: errs.append((i+1, ex['title'], 'warning', list(bad)))
            except Exception as e:
                errs.append((i+1, ex['title'], repr(e)))
            text = buf.getvalue().rstrip()
            if not text or 'nan' in text.split(): errs.append((i+1, ex['title'], 'empty or nan'))
            out[kind].append(text)
    return out, errs
if __name__ == '__main__':
    A = json.load(open('snippets.json'))
    res = Pool(4).map(run, list(enumerate(A)))
    json.dump([r[0] for r in res], open('outputs.json','w'), separators=(',',':'))
    errs = [e for r in res for e in r[1]]
    print('snippets run', sum(len(a['stats'])+len(a['ml']) for a in A), 'problems', len(errs))
    for e in errs[:15]: print(e)
    for k in ['stats','ml']:
        for ex, o in zip(A[0][k], res[0][0][k]): print('=====', ex['title']); print(o)
