#!/usr/bin/env python3
"""Local HTTP bridge for the browser room viewer; Photon traffic uses source ENet client."""
from __future__ import annotations
import asyncio, json, os, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from photon.protocol.constants import EventCode, GamePropertyKey, ParameterCode
from photon.realtime.client import LoadBalancingClient

APP_ID = os.getenv('PHOTON_APP_ID', '630fd411-f641-452d-acd4-656f03d101d7')
APP_VERSION = os.getenv('PHOTON_APP_VERSION', '116')
REGION = os.getenv('PHOTON_REGION', 'eu')
FETCH_TIMEOUT = float(os.getenv('PHOTON_FETCH_TIMEOUT', '12'))
LOCK = threading.Lock()

def _serializable(value):
    if isinstance(value, dict): return {str(k): _serializable(v) for k,v in value.items()}
    if isinstance(value, (list,tuple)): return [_serializable(x) for x in value]
    if isinstance(value, (str,int,float,bool)) or value is None: return value
    try: return int(value)
    except (TypeError, ValueError): return str(value)

def fetch_rooms(timeout: float = FETCH_TIMEOUT) -> dict:
    rooms = {}
    async def run():
        got_list = asyncio.Event()
        def on_event(event):
            code=int(event.code); params=event.parameters or {}
            if code == int(EventCode.GAME_LIST):
                payload=params.get(ParameterCode.GAME_LIST) or {}
                if isinstance(payload,dict):
                    rooms.clear(); rooms.update({str(n): dict(p) if isinstance(p,dict) else {} for n,p in payload.items()})
                got_list.set()
            elif code == int(EventCode.GAME_LIST_UPDATE):
                changed=params.get(ParameterCode.GAME_LIST) or {}
                if isinstance(changed,dict): rooms.update({str(n): dict(p) if isinstance(p,dict) else {} for n,p in changed.items()})
                for key,value in params.items():
                    if key != ParameterCode.GAME_LIST and isinstance(value,(list,tuple)):
                        for name in value:
                            if isinstance(name,str): rooms.pop(name,None)
        client=LoadBalancingClient(APP_ID,APP_VERSION,region=REGION,nick_name='ROOMSCAN',protocol_version=(1,8))
        client.event_handlers.append(on_event)
        try:
            await asyncio.wait_for(client.connect_to_master(),timeout=timeout)
            await asyncio.wait_for(client.join_lobby(),timeout=timeout)
            try: await asyncio.wait_for(got_list.wait(),timeout=timeout)
            except asyncio.TimeoutError: pass
            await asyncio.sleep(.4)
        finally:
            try: await client.disconnect()
            except Exception: pass
    with LOCK: asyncio.run(run())
    return rooms

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ('/api/health', '/health'): return self.respond(200, {'ok':True,'appVersion':APP_VERSION,'region':REGION})
        if self.path == '/api/rooms':
            try: return self.respond(200, {'rooms':fetch_rooms()})
            except Exception as exc: return self.respond(502, {'error':f'{type(exc).__name__}: {exc}'})
        allowed = {'/':'index.html','/index.html':'index.html','/styles.css':'styles.css','/src/main.js':'src/main.js','/src/protocol.js':'src/protocol.js','/src/rooms.js':'src/rooms.js'}
        if self.path in allowed:
            path=Path(allowed[self.path]).resolve()
            if Path.cwd() not in path.parents or not path.is_file(): return self.respond(404,{'error':'Not found'})
            data=path.read_bytes(); self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8' if path.suffix=='.html' else 'text/css; charset=utf-8' if path.suffix=='.css' else 'text/javascript; charset=utf-8'); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data); return
        self.respond(404,{'error':'Not found'})
    def respond(self,status,data):
        raw=json.dumps(data,ensure_ascii=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Access-Control-Allow-Origin','*'); self.send_header('Content-Length',str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def log_message(self,fmt,*args): print('%s - %s' %(self.log_date_time_string(),fmt%args))

if __name__=='__main__':
    host=os.getenv('HOST','0.0.0.0'); port=int(os.getenv('PORT','8000'))
    print(f'Photon room browser at http://{host}:{port} · App {APP_VERSION} / {REGION}')
    ThreadingHTTPServer((host,port),Handler).serve_forever()
