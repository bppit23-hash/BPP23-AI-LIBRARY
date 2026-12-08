from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parent.parent
PREFIX='/BPP23-AI-LIBRARY/'
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=str(ROOT),**kwargs)
    def do_GET(self):
        if not urlsplit(self.path).path.startswith(PREFIX):
            self.send_error(404)
            return
        self.path=self.path[len(PREFIX)-1:]
        super().do_GET()
    def list_directory(self,path):
        self.send_error(404)
        return None
ThreadingHTTPServer(('127.0.0.1',8765),Handler).serve_forever()
