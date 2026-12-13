"""Preview this checkout on loopback with MP4 seeking. Python 3.9+."""
import http.server, os, re, shutil
from pathlib import Path
from urllib.parse import urlsplit
root=Path(__file__).resolve().parent.parent
class Preview(http.server.SimpleHTTPRequestHandler):
    def send_head(self):
        self.remaining=None
        header=self.headers.get('Range','')
        match=re.fullmatch(r'bytes=(\d+)-(\d*)',header)
        if urlsplit(self.path).path!='/Mizhou-web.mp4' or not match:
            return super().send_head()
        movie=root/'Mizhou-web.mp4'
        if not movie.is_file():return super().send_head()
        total=movie.stat().st_size
        start=int(match[1])
        end=min(total-1,int(match[2]) if match[2] else total-1)
        if start>end:
            self.send_response(416)
            self.send_header('Content-Range',f'bytes */{total}')
            self.end_headers()
            return None
        stream=movie.open('rb')
        stream.seek(start)
        self.remaining=end-start+1
        self.send_response(206)
        self.send_header('Content-Type','video/mp4')
        self.send_header('Accept-Ranges','bytes')
        self.send_header('Content-Range',f'bytes {start}-{end}/{total}')
        self.send_header('Content-Length',str(self.remaining))
        self.end_headers()
        return stream
    def copyfile(self,source,dest):
        try:
            if self.remaining is None:
                return shutil.copyfileobj(source,dest)
            while self.remaining:
                b=source.read(min(self.remaining,65536))
                if not b:break
                dest.write(b)
                self.remaining-=len(b)
        except (BrokenPipeError,ConnectionResetError):pass
if __name__=='__main__':
    os.chdir(root)
    print('http://127.0.0.1:8075/',flush=True)
    http.server.ThreadingHTTPServer(('127.0.0.1',8075),Preview).serve_forever()
