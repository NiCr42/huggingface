"""Measure what quantization changes: ask 120 public questions one by one, and compare with the answers of the BF16 model.

    python compare.py URL REFERENCE.json --save      (server running the BF16 model: writes its answers)
    python compare.py URL REFERENCE.json             (server running a quantized model: prints the differences)

Run the server with --parallel 1. It tells how far a file is from BF16, not whether the answers are right.
"""
import json,sys,time
from check import ask,probabilities   # check.py takes the URL from the same first argument

TEXTS=[
    "The washing machine leaks every time it spins. It is eleven months old, so it should still be covered.",
    "Pourriez-vous décaler mon rendez-vous de mardi à jeudi ? Le matin m'arrangerait davantage.",
    "I was told the repair would be free, and then found 80 euros taken from my account.",
    "Le colis indique « livré » mais je n'ai rien reçu, et le voisin non plus.",
    "The film looks gorgeous, yet I checked my watch four times. Fine for a rainy evening, not more.",
    "Application très pratique, dommage que la dernière version plante à l'ouverture des photos.",
    "Two firefighters were lightly injured while putting out a warehouse fire on the outskirts of the city.",
    "Je voudrais savoir si la garantie couvre aussi la batterie, et combien coûterait un remplacement.",
    "Please delete my account and every personal detail you hold about me. I do not want to be contacted again.",
    "Votre formateur était passionnant, mais la salle était glaciale et le support comportait des erreurs.",
    "The parcel came two days early and everything was well packed. I will order again.",
    "Le site affiche une page blanche au moment de payer, j'ai essayé avec deux cartes différentes.",
    "We would like a quote for forty office chairs, delivered before the end of the month if possible.",
    "C'est inadmissible. Trois semaines d'attente, deux rendez-vous annulés et aucune excuse.",
    "The update renamed the settings menu. Not a big deal, it just took me a while to find it.",
    "Ma commande est arrivée incomplète : il manque le câble. Vous pouvez l'envoyer ou me rembourser, peu importe.",
    "I think someone logged into my account from another country last night. I have changed my password.",
    "Le rapport est globalement bon, il reste à vérifier les chiffres de la page 12 avant l'envoi.",
    "My order was cancelled without explanation, but the money has not come back yet.",
    "Serait-il possible d'ajouter un mode sombre ? Je travaille souvent la nuit et l'écran est éblouissant.",
    "The shop assistant was kind, although she could not find the model I had reserved online.",
    "La facture est juste, mais elle est adressée à mon ancienne adresse.",
    "If the heating is not repaired by tonight we will have to take the children to a hotel.",
    "Merci pour votre retour. Je vais y réfléchir et je reviens vers vous la semaine prochaine."]
QUESTIONS={
    'desk':{'type':'choice','instructions':'Who should take care of this?','criteria':{'accounts':'invoices, payments, refunds',
        'delivery':'parcels and stock','support':'defects, bugs, access','sales':'quotes and new requests','nobody':'no action needed'}},
    'mood':{'type':'choice','instructions':"Dans quel état d'esprit est l'auteur ?",'criteria':{'satisfait':None,'mitigé':None,'mécontent':None,'neutre':None}},
    'money':{'type':'noul','instructions':'Is money owed to the author?'},
    'act':{'type':'noul','instructions':'Faut-il agir dans la journée ?'},
    'prio':{'type':'score','instructions':'What priority should this get?','criteria':['none','low','normal','high','immediate']}}

def ranked(p):
    """Options by probability, the most likely first. A yes/no answer holds only the probability of yes."""
    if 'yes' in p: p={'yes':p['yes'],'no':1-p['yes']}
    return sorted(p.items(),key=lambda o:-o[1])

if __name__=='__main__':
    path=sys.argv[2]; ask(TEXTS[0],QUESTIONS); start=time.time()   # the first request warms the server up
    answers=[[text,k,probabilities(ask(text,{k:q})[k])] for text in TEXTS for k,q in QUESTIONS.items()]
    duration=time.time()-start
    if '--save' in sys.argv:
        json.dump(answers,open(path,'w')); sys.exit()
    deltas=[]; changed=[]
    for (text,k,p),(ref_text,ref_k,ref) in zip(answers,json.load(open(path)),strict=True):
        assert (text,k)==(ref_text,ref_k),'the reference was made with other questions'
        deltas.append(max(abs(p[o]-ref[o]) for o in ref))
        (first,a),(_,b)=ranked(ref)[:2]
        if ranked(p)[0][0]!=first: changed.append(f'  {k:5} {first} -> {ranked(p)[0][0]} (BF16 margin {a-b:.2f}): {text}')
    deltas.sort(); n=len(deltas)
    print(f'difference with BF16: mean {sum(deltas)/n:.3f}, 95th percentile {deltas[int(.95*n)]:.3f}, max {deltas[-1]:.3f}')
    print(f'{1000*duration/n:.1f} ms per question')
    print(f'same answer: {n-len(changed)} of {n}',*changed,sep='\n')
