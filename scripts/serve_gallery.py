#!/usr/bin/env python3
"""Serve the case gallery locally with explicit UTF-8 text responses."""
import argparse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class GalleryHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def translate_path(self, path):
        target = Path(super().translate_path(path)).resolve()
        if any(target.is_relative_to(ROOT / folder) for folder in ('assets', 'references', 'scripts')):
            return str(target)
        # Only the reusable gallery and documentation are exposed. Live article
        # workspaces, credentials, Git metadata and dependencies stay private.
        return str(ROOT / '.gallery-not-served')

    def guess_type(self, path):
        if Path(path).suffix.lower() == '.md':
            return 'text/plain; charset=utf-8'
        content_type = super().guess_type(path)
        if content_type.startswith('text/') or content_type in (
            'application/json', 'application/javascript', 'image/svg+xml'
        ):
            return content_type + '; charset=utf-8'
        return content_type

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def send_head(self):
        # Always send the current content type, even when the browser cached an
        # earlier response without a charset. A 304 can retain those old headers.
        for header in ('If-Modified-Since', 'If-None-Match'):
            if header in self.headers:
                del self.headers[header]
        return super().send_head()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=0, help='Local port; 0 selects an available port')
    args = parser.parse_args()
    with ThreadingHTTPServer(('127.0.0.1', args.port), GalleryHandler) as server:
        print(f'http://127.0.0.1:{server.server_port}/assets/theme-studies/index.html', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
