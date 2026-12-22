"""Current camera evidence only; never reinterpret an old frame as a live observation."""
import re
from unicode_text import safe_text

def visual_query(text):
    # Route explicit requests for current visual evidence, not general camera discussion.
    return bool(re.search(r'\b(?:mitä (?:sinä )?näet|näetkö|mitä (?:kamerassa|kuvassa) näkyy|mitä (?:kamerassa|kuvassa) on|kuvaile (?:kuvaa|kamerakuvaa)|what (?:do|can) you see|can you see|what is (?:in the (?:image|picture)|visible)|describe the (?:image|picture))\b', text.casefold()))

def render(packet):
    p=packet['vision']; fi=packet.get('lang')=='fi'
    status=p.get('status')
    if status=='estimate':
        data=p['perception']; description=safe_text(data.get('description','')).strip()
        labels=', '.join(safe_text(x['label']) for x in data.get('labels',[]) if x.get('category')=='object')
        out=('Viimeisin kamerakuvan tulkinta (arvio): ' if fi else 'Latest camera interpretation (estimate): ')+ (description or labels or ('Ei tunnistettuja kohteita.' if fi else 'No recognized objects.'))
        if labels and description:out+= ('\nTunnistusehdotukset: ' if fi else '\nObject estimates: ')+labels
        return out+ ('\nHavainnon ikä: ' if fi else '\nObservation age: ')+str(p['age_seconds'])+' s.'
    messages={
        'no_model':('Kamerakuvaa vastaanotetaan, mutta paikallista kuvatulkintamallia ei ole asetettu. En pysty tunnistamaan esineitä.','Camera frames arrive, but no local image interpreter is configured. I cannot identify objects.'),
        'pending':('Kamerakuva on vastaanotettu, mutta tuoretta kuvatulkintaa ei vielä ole.','A camera frame arrived, but no fresh interpretation is available yet.'),
        'error':('Kameran kuvatulkinta epäonnistui. Esinettä ei ole tunnistettu.','Camera interpretation failed. No object was identified.'),
        'no_result':('Kameran tulkinta ei tuottanut havaintoa.','Camera interpretation returned no observation.'),
        'stale':('Viimeisin kamerahavainto on vanhentunut. En tiedä mitä kamerassa näkyy nyt.','The last camera observation is stale. I do not know what is visible now.'),
        'stopped':('Kameravirta on pysäytetty.','The camera stream is stopped.'),
        'unavailable':('Tuoretta kamerakuvaa ei ole saatavilla.','No fresh camera frame is available.')}
    out=messages.get(status,messages['unavailable'])[0 if fi else 1]
    features=p.get('features',{})
    if features:
        names={'brightness':'kirkkaus','frame_change':'kuvan muutos'}; values={'dark':'tumma','bright':'kirkas','medium':'keskitaso','high':'suuri','low':'pieni','minimal':'vähäinen'}
        out+= ('\nMitatut kuvan ominaisuudet: ' if fi else '\nMeasured image features: ')+', '.join(f'{names.get(k,k) if fi else k}: {values.get(v,v) if fi else v}' for k,v in features.items())
    return out
