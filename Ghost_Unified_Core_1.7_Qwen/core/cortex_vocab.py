COLORS=[('punainen', 'red'), ('sininen', 'blue'), ('vihreä', 'green'), ('keltainen', 'yellow'), ('valkoinen', 'white'), ('musta', 'black'), ('oranssi', 'orange'), ('harmaa', 'gray'), ('ruskea', 'brown'), ('violetti', 'purple')]
OBJECTS=[('pallo', 'ball'), ('auto', 'car'), ('kirja', 'book'), ('kuppi', 'cup'), ('tuoli', 'chair'), ('pöytä', 'table'), ('ovi', 'door'), ('omena', 'apple'), ('kivi', 'stone'), ('laatikko', 'box')]
VOCAB={(c[0],o[0],lang):f'{c[i]} {o[i]}' for c in COLORS for o in OBJECTS for i,lang in enumerate(('fi','en'))}
def canonical(p):
    if not isinstance(p,dict) or set(p)!={'kind','color','object','lang'} or p['kind']!='describe' or not all(isinstance(v,str) for v in p.values()):return None
    return VOCAB.get((p['color'],p['object'],p['lang']))
