"""Write the calibration prompts of the importance matrix: 40 texts in French and English x 5 questions, rendered with systemone.jinja.

    python calibration.py OUT.txt

The texts and the questions differ from those of compare.py, which measures the result.
"""
import random,sys
import jinja2

TEXTS=[
    """The invoice from March lists five licences but we only ever activated three. Could someone correct it before our accountant closes the quarter?""",
    """Bonjour, je n'arrive plus à me connecter depuis la mise à jour d'hier soir. Le code reçu par SMS est toujours refusé.""",
    """Great hotel, quiet rooms and a lovely breakfast. The only downside was the parking, which is tiny and expensive.""",
    """Le restaurant était bruyant, le service interminable et les plats froids. Nous ne reviendrons pas.""",
    """The central bank kept interest rates unchanged on Thursday, saying inflation was slowing but remained above its target.""",
    """L'équipe locale s'est imposée 3 à 1 après une seconde période maîtrisée, et prend la tête du championnat.""",
    """def mean(xs):\n    return sum(xs) / len(xs)\n\nCalling mean([]) raises ZeroDivisionError in production twice a day.""",
    """Meeting moved to Wednesday at 10. Please bring the updated budget and the list of suppliers we still have to call.""",
    """Je souhaite résilier mon abonnement à la fin du mois. Merci de me confirmer la date exacte de fin de contrat.""",
    """Patient reports mild headaches for two weeks, mostly in the evening. No fever, no visual symptoms, sleeping poorly.""",
    """The tenant must give two months' written notice before leaving. The deposit is returned within thirty days, minus repairs.""",
    """Votre vidange est prévue vendredi à 8 h 30. Pensez à apporter la carte grise et le carnet d'entretien.""",
    """CONGRATULATIONS!!! You have been selected to receive a $1000 gift card. Click the link within 24 hours to claim it.""",
    """Researchers found that the bees returned to the same flowers even after the nectar had been removed for several days.""",
    """Le conseil municipal a voté la rénovation de la piscine pour un montant de 2,4 millions d'euros, malgré l'opposition.""",
    """I love how light this laptop is, but the fan is loud and the battery barely lasts four hours.""",
    """Our API returns 502 errors for about one request in ten since the deployment at 14:05. Customers are starting to complain.""",
    """Salut ! On se retrouve samedi chez Paul pour son anniversaire ? J'apporte le gâteau, tu t'occupes des boissons ?""",
    """Simmer the onions for twenty minutes, add the stock, then leave it on low heat until the lentils are soft.""",
    """The candidate has eight years of experience in logistics, speaks Spanish and German, and is available from September.""",
    """Le train de 7 h 42 est supprimé en raison d'un incident de signalisation. Le prochain départ est à 8 h 12.""",
    """Can you tell me whether the blue jacket is available in size M, and how long delivery to Belgium takes?""",
    """SELECT o.id, SUM(l.price) FROM orders o JOIN lines l ON l.order_id = o.id GROUP BY o.id; -- takes 40 seconds on 2M rows""",
    """The novel starts slowly, but the last hundred pages are superb and the ending stayed with me for days.""",
    """Suite à notre appel, je vous confirme que le devis est accepté. Vous pouvez commencer les travaux lundi prochain.""",
    """Your colleague shared a password in the public channel. It was removed after six minutes, but several people saw it.""",
    """Heavy rain and strong winds are expected along the coast tonight. Residents should avoid the seafront until morning.""",
    """J'ai reçu une taille 42 au lieu de 40. Puis-je échanger les chaussures en magasin sans le ticket de caisse ?""",
    """The museum is closed on Mondays. Entry is free for visitors under eighteen and on the first Sunday of each month.""",
    """Nothing works and nobody answers. This is the third message I send. I will cancel everything if this is not fixed today.""",
    """Le capteur de température indique 91 °C depuis dix minutes, alors que le seuil d'alerte est fixé à 85 °C.""",
    """Thanks a lot for your quick help yesterday, the printer has been working perfectly since then.""",
    """A startup raised twelve million euros to build batteries from recycled materials, and plans to hire forty people.""",
    """Le médecin recommande de prendre un comprimé matin et soir pendant cinq jours, de préférence au cours du repas.""",
    """The bicycle was stolen between 6 and 8 pm in front of the station. It is green, with a black basket and a broken bell.""",
    """Je ne suis pas certain que cette solution soit la bonne. Elle règle le problème à court terme, mais coûte cher à maintenir.""",
    """The new employee handbook allows two days of remote work per week, subject to the approval of the line manager.""",
    """Attention, travaux sur l'A7 entre Valence et Montélimar jusqu'à vendredi : prévoyez trente minutes de plus.""",
    """My daughter has been learning the piano for a year and would like to join a small group lesson on Saturday mornings.""",
    """Error: permission denied while trying to connect to the database socket. It worked this morning, I changed nothing."""]
QUESTIONS=[
    ('choice','What is the subject of this text?',[('business','money, companies, contracts'),('technology','software, devices, data'),
        ('daily life','home, leisure, family'),('public affairs','politics, city, safety'),('health',None)]),
    ('choice','Quel est le ton du message ?',[('neutre',None),('positif',None),('négatif',None)]),
    ('noul','Does the author expect a reply?',[('true',None),('false',None)]),
    ('noul','Le texte décrit-il un problème à résoudre ?',[('true',None),('false',None)]),
    ('score','How serious is the situation?',[('0','trivial'),('1','minor'),('2','serious'),('3','critical')])]

if __name__=='__main__':
    template=jinja2.Environment().from_string(open('systemone.jinja').read())
    prompts=[template.render(images=[],state=text,type=kind,instructions=instructions,options=[{'key':k,'description':d} for k,d in options])
             for text in TEXTS for kind,instructions,options in QUESTIONS]
    random.Random(0).shuffle(prompts)   # each 512-token chunk mixes texts and questions, and the order is always the same
    open(sys.argv[1],'w').write('\n'.join(prompts))
