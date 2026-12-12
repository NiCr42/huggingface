"""Ask a running llama-server the same public questions one by one, then grouped in one request, and compare.

    python check.py [URL]      (default: http://127.0.0.1:8080)

The two can differ: llama.cpp evaluates the state apart for the first question of a group only (see "Known limitations" in the cards).
Fails on a wrong answer or a changed option limit, not on that difference.
"""
import json,sys,urllib.error,urllib.request
URL=(sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8080')+'/v1/systemone'

TEAMS={'billing':'payments and refunds','shipping':None,'technical':None}
URGENCY=['can wait','this week','today','right now']
def ticket(state,team,refund):
    return state,{
        'team':({'type':'choice','instructions':'Which team should handle this?','criteria':TEAMS},team),
        'refund':({'type':'noul','instructions':'Is the customer asking for a refund?'},refund),
        'urgency':({'type':'score','instructions':'How urgent is this?','criteria':URGENCY},None)}  # no obvious answer, only compared
CASES=[
    ticket('I was charged twice this month, please refund one of them.','billing',True),
    ticket('My parcel was due on Monday and the tracking page has not moved since.','shipping',False),
    ticket('The app crashes every time I open the settings page.','technical',False),
    ticket('Le colis est arrivé cassé, je veux être remboursé.',None,True)]

def ask(state,questions):
    body=json.dumps({'state':state,'questions':questions}).encode()
    request=urllib.request.Request(URL,body,{'Content-Type':'application/json'})
    return json.load(urllib.request.urlopen(request))['answers']

def probabilities(answer):
    if 'noul' in answer: return {'yes':answer['noul']}
    return answer['probabilities']

def right(answer,expected):
    return expected is None or (answer['noul']>=0.5 if isinstance(expected,bool) else answer['choice'])==expected

def n_options(n):
    """HTTP status for a choice between n options."""
    try: ask('The number is 1.',{'q':{'type':'choice','instructions':'Which number?','criteria':{str(i):None for i in range(n)}}})
    except urllib.error.HTTPError as e: return e.code
    return 200

if __name__=='__main__':
    wrong=0; deltas=[]
    for state,questions in CASES:
        grouped=ask(state,{k:q for k,(q,_) in questions.items()})
        print(state)
        for k,(q,expected) in questions.items():
            alone=ask(state,{k:q})[k]; a,g=probabilities(alone),probabilities(grouped[k])
            deltas.append(max(abs(a[o]-g[o]) for o in a))
            ok=right(grouped[k],expected) and right(alone,expected); wrong+=not ok
            show=lambda p:' '.join(f'{o}={v:.3f}' for o,v in p.items())
            print(f'  {"ok   " if ok else "WRONG"} {k:8} alone: {show(a)} | grouped: {show(g)}')
    print(f'alone vs grouped: mean difference {sum(deltas)/len(deltas):.3f}, max {max(deltas):.3f}')
    limit=(n_options(52),n_options(53))
    print(f'52 options: HTTP {limit[0]}, 53 options: HTTP {limit[1]}')
    sys.exit(bool(wrong) or limit!=(200,400))
