"""python3 build.py <glb> <out.html> [names json] [start]: bundles main.js with three 0.170 from /tmp/bld, glb inline (base64)."""
import base64, os, subprocess, sys, json
here = os.path.dirname(os.path.abspath(__file__)); TD = '/tmp/bld'
open(TD + '/ch_main.js', 'w').write(open(here + '/main.js').read())
subprocess.check_call(['npx', 'esbuild', 'ch_main.js', '--bundle', '--minify', '--format=iife', '--outfile=ch_bundle.js'], cwd=TD)
names = sys.argv[3] if len(sys.argv) > 3 else '{}'; start = sys.argv[4] if len(sys.argv) > 4 else ''
g = base64.b64encode(open(sys.argv[1], 'rb').read()).decode()
open(sys.argv[2], 'w').write(open(here + '/head.html').read() + '<script>window.GLB="%s";window.CHAIN_NAMES=%s;window.START=%s;</script>\n<script>%s</script></body></html>\n'
                             % (g, names, json.dumps(start), open(TD + '/ch_bundle.js').read()))
print('ok', sys.argv[2], os.path.getsize(sys.argv[2]) // 1024, 'KB')
