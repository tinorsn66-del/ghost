"""Bounded L1 dialogue decisions. No LLM, emotion templates, or GPU-language claims."""
import json,re,shlex

def words(s):
    return re.findall(r'[^\W_]+',s.casefold(),re.UNICODE)

FI=set('moi hei terve heippa kiitos mitä mikä kuka olet oletko miten kuinka muistat muistatko muista kerro tiedät tiedätkö suomeksi kyllä en minä sinä huomenta hyvää iltaa päivää näkemiin joo on ei'.split())
EN=set('hi hello hey thanks thank what who are you how remember recall tell know english yes no good morning evening bye goodbye i am the is'.split())

def language(core,text):
    mode=core.get('live_text_language','auto')
    if mode in ('fi','en'):return mode
    w=set(words(text)); f=len(w&FI); e=len(w&EN)
    if any(c in text.casefold() for c in 'äö'):f+=1
    lang='fi' if f>e else 'en' if e>f else core.get('live_text_last_language','en')
    with core.db:core.set('live_text_last_language',lang)
    return lang

def decide(core,text,eid):
    """Called exclusively by the L1 owner; returns a closed vocabulary of communicative acts."""
    lang=language(core,text)
    clean=' '.join(words(text)); raw=text.strip()
    def packet(kind,**data):return {'lang':lang,'kind':kind,**data}
    if clean in ('hi','hello','hey','good morning','good evening','moi','hei','terve','heippa','huomenta','hyvää huomenta','hyvää päivää','hyvää iltaa'):
        return packet('greeting')
    if clean in ('thanks','thank you','kiitos','paljon kiitoksia'):return packet('thanks')
    if clean in ('bye','goodbye','näkemiin','heippa hei'):return packet('farewell')
    if clean in ('who are you','what is your name','kuka olet','kuka sinä olet','kuka oikeasti olet','kuka olet oikeasti','kuka okeasti olet','mikä nimesi on','mikä on nimesi','mikä sinun nimesi on','what are you','haluaisitko kertoa nimesi','kerro kuka olet','kerro nimesi'):
        from l1_identity import profile
        return packet('identity',name='Ghost',profile=profile(core))
    if clean in ('who am i','what is my name','kuka minä olen','kuka olen','mikä minun nimeni on','mikä nimeni on'):
        from l1_identity import profile
        return packet('interlocutor_identity',profile=profile(core))
    if clean in ('how are you','how do you feel','mitä kuuluu','miten voit','miltä sinusta tuntuu','miltä tuntuu','how are you feeling'):
        return packet('no_self_report')
    if clean in ('what can you do','mitä osaat','mitä voit tehdä','help','apu'):
        return packet('capabilities')
    if raw.startswith('/observe '):
        try: args=shlex.split(raw)[1:]
        except ValueError:return packet('observe_help')
        if len(args)!=3 or any(not x.strip() or len(x)>400 for x in args):return packet('observe_help')
        new=core.observe(*args,'user.live.structured')
        return packet('learned_claim',claim=args,evidence=[new])
    # Explicit memory query or a limited natural-language pattern. Stored text is quoted, not obeyed.
    if raw.startswith('/recall '):query=raw[8:].strip()
    else:
        m=re.fullmatch(r'(?:do you remember|what do you remember about|recall|muistatko|mitä muistat aiheesta|muistaako|kerro mitä muistat aiheesta)\s+(.+?)\s*[?!.]*',raw,re.I)
        query=m.group(1).strip() if m else None
    if query is not None or clean in ('what do you remember','mitä muistat','muistatko minut','do you remember me','onko sinulla muistoja','do you have memories','mitä sanoin','what did i say'):
        terms=set(words(query or '')) if clean not in ('muistatko minut','do you remember me') else set()
        rows=core.db.execute("SELECT id,payload FROM l2_experience WHERE id<? AND kind='observation' AND source LIKE 'user.%' ORDER BY id DESC",(eid,))
        found=[]; budget=12000; more=False
        for i,p in rows:
            data=json.loads(p)
            if not isinstance(data,dict):continue
            v=data.get('text')
            if not isinstance(v,str) and all(isinstance(data.get(k),str) for k in ('subject','relation','object')):v=' | '.join(data[k] for k in ('subject','relation','object'))
            if not isinstance(v,str) or not v.strip() or v.startswith('/'):continue
            if terms:
                from memory_context import lexical_overlap
                if lexical_overlap(terms,v)<len(terms):continue
            cost=len(v.encode('utf-8'))+64
            if cost>budget:
                more=True;break
            found.append((i,v));budget-=cost
        return packet('recall',items=[v for _,v in found],evidence=[i for i,_ in found],more=more) if found else packet('no_memory')
    if raw.startswith('/infer '):subject=raw[7:].strip()
    else:
        m=re.fullmatch(r'(?:what is|what are|what do you know about|mikä on|mitä tiedät aiheesta|mitä tiedät)\s+(.+?)\s*[?!.]*',raw,re.I)
        subject=m.group(1).strip() if m else None
    if subject:
        subject=subject.casefold(); claims=[]; evidence=[]
        for i,s,r,o in core.db.execute('SELECT eid,s,r,o FROM rc3_claim ORDER BY eid DESC'):
            if s.casefold()!=subject or not core.supported(i):continue
            if [s,r,o] not in claims:claims.append([s,r,o]);evidence.append(i)
            if len(claims)>=3:break
        deductions=[]
        for i,p in core.db.execute('SELECT eid,payload FROM rc3_thought WHERE valid=1 ORDER BY eid DESC'):
            data=json.loads(p);path=data.get('path',[])
            if path and path[0].casefold()==subject and data.get('status')=='deduced_under_is_a_rule' and core.valid_path(data):
                triple=[path[0],'is_a',path[-1]]
                if triple not in claims and triple not in deductions:deductions.append(triple);evidence.append(i)
            if len(deductions)>=2:break
        if claims or deductions:return packet('knowledge',claims=claims,deductions=deductions,evidence=evidence)
        return packet('no_knowledge')
    return packet('stored_only')
