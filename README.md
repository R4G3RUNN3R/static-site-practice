# Static site practice

A dependency-free Python Markdown-to-HTML learning project, developed and tested with AI assistance. It implements a deliberately limited Markdown subset, not a full CommonMark parser.

## Run
- python3 -m unittest discover -s src
- sh main.sh: build and serve on loopback port 8888
- sh build.sh: build into docs/ for the configured GitHub Pages project prefix
- python3 src/main.py /: build local-root version without starting the server

Source content, templates and static assets are separate from generated output. All artwork is original geometric vector illustration. Page text is synthetic educational content; the short J.R.R. Tolkien quotation is attributed on the page. Required course fixture labels are retained to exercise the official checks. The contact page's fictional 555 example is not a real contact.

The renderer escapes text and generated attribute values, restricts tag names, rejects unsafe URL schemes and symlink traversal, checks output collision, and stages builds before replacing previous output. It does not accept arbitrary user HTML. No secrets or private account information are included. This is a teaching project, not a security-certified production service.
