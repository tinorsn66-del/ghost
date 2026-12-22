"""Bounded L1 communication: verified registry/quotes, or independently checked school exercise."""
import hashlib,json

def practice(text):
    # Only explicit exercises; never converted into real observations or autobiographical memories.
    from school5 import Q,CTX,COLORS,OBJECTS,LOC,make
    if not text.casefold().startswith('harjoitus:'):return None
    text=text.split(':',1)[1].strip().replace(' | ','\n')
    norm=lambda s:' '.join(s.casefold().split()).rstrip('?.!')
    for l in range(2):
      for k in range(6):
       for q in range(4):
        if '\n' not in text or norm(text.rsplit('\n',1)[1])!=norm(Q[k][q][l]):continue
        for c in range(10):
         for o in range(10):
          for x in range(4):
           for z in range(4):
            v,inp,expected=make((c,o,x),k,l,q,z)
            # Uncertainty must be explicit, not inferred or asserted by the assistant.
            if norm(text.rsplit('\n',1)[0])!=norm(inp.rsplit('\n',1)[0]):continue
            group=int.from_bytes(hashlib.sha256(inp.encode()).digest()[:4],'little')%(2000000//8192)
            return dict(kind='practice',text=inp,concepts=v,expected=expected,group=group,lang=('fi','en')[l])
    return None

def native(packet):
    k=packet['kind'];fi=packet.get('lang')=='fi'
    def t(a,b):return a if fi else b
    if k in ('identity','interlocutor_identity'):
        from l1_identity import render
        return render(packet)
    if k=='visual_observation':
        from sensory_dialogue import render
        return render(packet)
    if k=='lexical06':
        v=packet['lexical']
        return ('[Opetettu sanasto] '+v['word']+' = '+v['translation']+'; luokka: '+v['category']) if v else 'Sanaa ei tunnistettu varmasti opetetusta sanastosta.'
    if k=='recall':
        return t('Muistissani on seuraavia käyttäjän aiempia viestejä:\n','My memory contains these earlier user messages:\n')+'\n'.join(f'#{i}: «{s}»' for i,s in zip(packet['evidence'],packet['items']))+ (t('\nLisää osumia on muistissa; tarkenna hakua.','\nMore matches exist; refine the query.') if packet.get('more') else '')
    if k=='knowledge':
        return t('Muistiin tallennettuja väitteitä ja päätelmiä (ei itsenäisesti varmennettuja):\n','Recorded claims and deductions (not independently verified):\n')+'\n'.join(' | '.join(v) for v in packet['claims']+packet['deductions'])
    if k=='no_memory':return t('En löytänyt tähän sopivaa muistoa.','I found no matching memory.')
    if k=='no_knowledge':return t('Muististani ei löytynyt tähän tuettua tietoa.','I found no supported information in my memory.')
    if k=='greeting':return t('Hei!','Hello!')
    if k=='thanks':return t('Ole hyvä.','You are welcome.')
    if k=='farewell':return t('Näkemiin.','Goodbye.')
    if k=='no_self_report':return t('En vielä osaa ilmaista sisäistä tilaani luotettavasti sanoin.','I cannot yet reliably express my internal state in words.')
    if k=='capabilities':return t('Voin hakea rajattuja muistoja ja kertoa rekisteröidystä identiteetistäni. Kielialueeni harjoittelee vielä vapaata keskustelua.','I can retrieve bounded memories and report my registered identity. My language area is not yet trained for open conversation.')
    return t('Tallensin viestisi. En vielä osaa muodostaa siihen luotettavaa vastausta.','I recorded your message. I cannot yet form a reliable answer.')

def reported_context(text):
    """Recognize a bounded explicitly user-reported context; never camera evidence."""
    if not text.casefold().startswith(('havainto:', 'observation:')):return None
    for question in ('Kerro havainnosta.','Describe the observation.'):
        p=practice('Harjoitus: '+text+' | '+question)
        if p:return text
    return None

def reported_answer(context,question):
    if not context:return None
    p=practice('Harjoitus: '+context+' | '+question)
    if p and p['concepts'][0] in (0,1,2,3):return p
    return None
