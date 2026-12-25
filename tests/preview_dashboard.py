"""Run python3 tests/preview_dashboard.py for isolated mock data at 127.0.0.1:18942/mac or /phone."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re, json
ROOT = Path(__file__).resolve().parents[1]
import rs2a_common
from nt1_common import MY
from lr5_common import idea_doc

# Watch navigation starts on Ideas even when a direct preview opens Momentum.
themes = {}
for i, title in enumerate(("Memory chips stay tight", "Grid power demand"), 1):
    doc = idea_doc(f"en-idea-{i}", title)
    themes[doc["id"]] = {"idea_log": doc.pop("log", []), "idea": doc, "user": {}}

rows = rs2a_common.MOCK

class Server(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path.startswith('/phone') or self.path.startswith('/mac'):
            w, h = (390, 844) if self.path.startswith('/phone') else (1440, 900)
            html = f'<body style="margin:0;background:#ddd"><iframe style="border:0;transform-origin:0 0;transform:scale({(0.83 if w == 390 else 0.74)})" width="{w}" height="{h}" src="/demo"></iframe>'
        elif self.path == '/demo':
            html = re.sub('<script src="https://www.gstatic.com/[^"]+"></script>', '', (ROOT / 'index.html').read_text())
            mock = (ROOT / 'tests/mock-firebase.js').read_text().replace('currentUser: null', "currentUser: {uid:'testuid',email:'demo@example.org'}")
            seed = """
const mockRows=ROWS, series={}, asOf='2026-12-23';
const seed=(sub,key,data)=>firebase.__mockDb.__seedDoc(['users','testuid',sub,key],data);
for(const [id,item] of Object.entries(MY_IDEAS)) seed('ideas_my',id,item);
for(const [id,item] of Object.entries(AI_THEMES)) seed('ideas',id,item);
for(const [idx,r] of mockRows.entries()){
 const dates=[];
 for(let ms=Date.parse(asOf);dates.length<260;ms-=86400000){
    const d=new Date(ms);if(d.getUTCDay()%6)dates.unshift(d.toISOString().slice(0,10));
 }
 const closes=dates.map((_,i)=>+(r.c*(.78+.22*i/259+.035*Math.sin((i-259)/9)+.012*Math.sin((i-259)/2)+.006*Math.sin((i-259)*4))).toFixed(2));
 const volumes=dates.map((_,i)=>Math.floor(100000*(2+Math.cos(i/3))));
 const opens=closes.map((v,i)=>(closes[i-1]||v)*(1+.005*Math.sin(i*3.7)));
 const highs=closes.map((v,i)=>Math.max(v,opens[i])*(1.007+.005*Math.sin(i)));
 const lows=closes.map((v,i)=>Math.min(v,opens[i])*(.993+.004*Math.cos(i)));
 r.cl20=closes.slice(-20);r.chartPart=0;series[r.t]={closes,dates,volumes,opens,highs,lows};
 seed('watchlist',r.t,{ticker:r.t,market:'US',port:'core',industry:r.i,added_at:'2026-10-01T00:00:00Z',ladder_watch_set:true,ladder_watch:idx%2===0,watchResearch:{symbol:r.t,version:1,market:r.t==='ZETA'?{asOf}:{asOf,...series[r.t]},profile:{name:r.n,description:'Example company for chart layout testing.'}}});
}
seed('rs2','latest',{rows:mockRows,n:mockRows.length,asOf});seed('rs2','_meta',{asOf});seed('rs2','charts_0',{series:JSON.stringify(series),asOf});
""".replace('ROWS', json.dumps(rows)).replace("MY_IDEAS", json.dumps(MY)).replace("AI_THEMES", json.dumps(themes))
            html = html.replace('</head>', '<script>' + mock + '\n;(()=>{' + seed + '})();</script></head>')
            html = html.replace('</body>', """<script>window.addEventListener('load',()=>setTimeout(()=>{const rr=RRG_SYMS.slice(0,22).map((x,i)=>{const ratio=100+1.7*Math.sin(i*7.1),mom=100+1.6*Math.cos(i*2.1);return {sym:x.s,model:RRG_MODEL,ratio,mom,quad:ratio>=100?(mom>=100?'lead':'weak'):(mom>=100?'imp':'lag'),dMom:.3,tailF:[0,1,2,3,4].flatMap(k=>[ratio+(4-k)*.11*Math.sin(i),mom+(4-k)*.12*Math.cos(i)])}});ffState().rrg={rowsD:rr,rowsW:rr,lastBar:'2026-12-23',build:8};
switchTab('watch');wlSetView('wl');wl1TrkSet('winner');v491WatchStockOpen('ZETA');},900));</script><div style="position:fixed;right:5px;bottom:0;color:#777;font-size:10px;pointer-events:none;z-index:99999">MOCK DATA</div></body>""")
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Security-Policy', "default-src 'none'; frame-ancestors 'self'; connect-src 'none'; script-src 'unsafe-inline' 'unsafe-eval'; img-src data: blob:; frame-src 'self'; style-src 'unsafe-inline'; font-src data:")
        self.end_headers()
        self.wfile.write(html.encode())
if __name__ == '__main__':
    ThreadingHTTPServer(('127.0.0.1', 18942), Server).serve_forever()
