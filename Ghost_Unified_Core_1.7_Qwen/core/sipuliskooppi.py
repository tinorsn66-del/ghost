"""Read-only RC3 onion monitor. Pulses are actual feature events, not consciousness."""
import argparse,json,math,time,tkinter as tk
from pathlib import Path
from red_core import FEATURES

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=Path('runs/rc3'));a=p.parse_args()
    root=tk.Tk();root.title('Ghost RC3 – Sipuliskooppi');root.geometry('1100x720'); c=tk.Canvas(root,bg='#111827',highlightthickness=0);c.pack(side='left',fill='both',expand=True)
    text=tk.Label(root,justify='left',anchor='nw',width=46,bg='#111827',fg='white',font=('Sans',10));text.pack(side='right',fill='y')
    colors=['#b91c1c','#7e22ce','#2563eb','#15803d','#64748b']; labels=['L1 Ghost','L2 Memory / GNB','L3 Development','L4 Processing','L5 Environment']
    def draw():
        try: d=json.loads((a.output/'report.json').read_text());r=d.get('runtime',{});age=time.time()-(a.output/'report.json').stat().st_mtime
        except (OSError,ValueError):d={};r={};age=0
        x=c.winfo_width()/2;y=c.winfo_height()/2;R=min(x,y)*.92;c.delete('all')
        for i in range(4,-1,-1):
            radius=R*(.44+i*.14);c.create_oval(x-radius,y-radius,x+radius,y+radius,fill=colors[i],outline='#cbd5e1');c.create_text(x,y-radius+12,text=labels[i],fill='white',font=('Sans',9))
        act=r.get('activity',{});now=time.time()
        for i,name in enumerate(FEATURES):
            theta=i*math.tau/12-math.pi/2;xx=x+.30*R*math.cos(theta);yy=y+.30*R*math.sin(theta); recent=now-act.get(name,{}).get('last',0)<2 and d.get('status')=='running' and age<3
            c.create_line(x,y,xx,yy,fill='#fca5a5');c.create_oval(xx-12,yy-12,xx+12,yy+12,fill='#fca5a5' if recent else '#7f1d1d',outline='white');c.create_text(xx,yy,text=str(i+1),fill='black' if recent else 'white')
        c.create_text(x,y,text='GHOST',fill='white',font=('Sans',12,'bold'))
        text.configure(text='Status: '+str(d.get('status','No report'))+f' | report age {age:.1f}s\n\n'+ '\n'.join(f'{i+1:2}. {n}: {act.get(n,{}).get("count",0)}' for i,n in enumerate(FEATURES))+'\n\nNeural network: '+str(r.get('network',{}))+'\n\nAgenda: '+str(r.get('agenda',{}))+'\nGNB pending: '+str(r.get('pending_gnb'))+'\nErrors: '+str(r.get('failures'))+'\n\nOnly L1 events are pulsed.\nLanguage backend: FinGPT XL (experimental).');root.after(400,draw)
    draw();root.mainloop()
if __name__=='__main__':main()
