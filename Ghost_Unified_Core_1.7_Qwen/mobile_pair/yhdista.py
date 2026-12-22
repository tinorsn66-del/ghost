#!/usr/bin/env python3
"""Local QR configuration. Never prints the token as text or sends it anywhere."""
import argparse, json, pathlib, subprocess, sys, re, ipaddress
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent/'vendor'))
import qrcode

def make_payload(status, token):
    own=status.get('Self') or {}
    host=(own.get('DNSName') or '').rstrip('.').lower()
    if status.get('BackendState')!='Running' or not own.get('Online'):
        raise ValueError('Tailscale ei ole verkossa.')
    if not re.fullmatch(r'[a-z0-9][a-z0-9.-]*\.ts\.net',host):
        raise ValueError('Tailscalen DNS-nimeä ei löytynyt.')
    if len(token)<32 or not re.fullmatch(r'[A-Za-z0-9_\-]+',token):
        raise ValueError('Yhteysavain puuttuu tai on virheellinen.')
    ip=''
    for value in own.get('TailscaleIPs',[]):
        address=ipaddress.ip_address(value)
        if address.version==4 and address in ipaddress.ip_network('100.64.0.0/10'):
            ip=str(address);break
    return {'version':1,'type':'ghost-mobile-config','url':'https://'+host,'ip':ip,'token':token}

def main():
    try:
        status=json.loads(subprocess.check_output(['tailscale','status','--json'],timeout=10))
        token=(pathlib.Path.home()/'.ghost_mobile_token').read_text().strip()
        p=make_payload(status,token)
        qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,border=4)
        qr.add_data(json.dumps(p,separators=(',',':')));qr.make(fit=True)
        print('Skannaa alla oleva QR-koodi Ghost Mobilessa. Älä jaa kuvaa tai koodia muille.')
        print('Osoite: '+p['url'])
        qr.print_ascii(tty=False,invert=True)
        print('Koodi sisältää nykyisen yhteisen avaimen. Sulje terminaali parituksen jälkeen.')
    except (OSError,ValueError,subprocess.SubprocessError) as e:
        print('QR-koodia ei voitu tehdä: '+str(e),file=sys.stderr);return 1
    return 0
if __name__=='__main__':raise SystemExit(main())
