"""Prepares the film for DaVinci Resolve in resolve/: ungraded ProRes clips, black bars, title, credits, looks (.cube), subtitles (.srt) and two timeline files."""
import subprocess, os, sys, json, math, re
from xml.sax.saxutils import escape, quoteattr
import urllib.parse
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); os.chdir(ROOT); sys.path.insert(0, 'v3'); import grade, numpy as np
M = os.path.join(ROOT, 'resolve', 'media')
S = [('s01', 168, '01-the-door'), ('s02', 96, '02-the-town'), ('s03', 120, '03-the-graves'), ('s04', 96, '04-the-school'), ('s05', 144, '05-the-count'), ('knock', 360, '06-the-knock'), ('s08', 120, '07-all-of-them'), ('s09', 72, '08-the-bolt'), ('s10', 192, '09-the-stairs'), ('s11', 120, '10-the-terrace-door'), ('s12', 144, '11-the-terrace'), ('s13', 168, '12-the-tank-room'), ('s14', 120, '13-the-key')]
TAG = ['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv']
YUV = 'scale=out_color_matrix=bt709:out_range=tv,format=yuv422p10le,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv'
def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
def frames(p): return int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().strip(','))
def clip(name, n, src, vf, prof='2'):
    p = os.path.join(M, name + '.mov')
    if not (os.path.exists(p) and frames(p) == n): ff(*src, '-vf', vf, '-frames:v', str(n), '-c:v', 'prores_ks', '-profile:v', prof, '-vendor', 'apl0', *TAG, '-r', '24', p)
    assert frames(p) == n, p
if 'clips' in sys.argv:
    for s, n, name in S:
        d = 'render/knock-v3' if s == 'knock' else f'render/final-v3/{s}'; sh = grade.LOOK[s][0]
        fade = ',fade=in:10:34' if s == 's01' else ',fade=in:0:8' if s == 's12' else ',fade=out:st=4.55:d=0.1' if s == 's14' else ''
        # the wide window sits sh pixels off the middle in the film, so the picture is moved by the same amount; the bars hide the empty edge
        mv = f"crop=1920:{1080 - abs(sh)}:0:{max(sh, 0)},pad=1920:1080:0:{max(-sh, 0)}:black," if sh else ''
        clip(name, n, ['-framerate', '24', '-pattern_type', 'glob', '-i', f'{d}/*.png'], f'format=gbrp{fade},{mv}{YUV}'); print(name, flush=True)
    clip('14-title', 120, ['-loop', '1', '-framerate', '24', '-t', '5', '-i', 'render/cards-v3/title.png'], f'scale=1920:1080,fade=in:st=0.3:d=1.2,fade=out:st=4.3:d=0.6,{YUV}')
    clip('15-credits', 360, ['-i', 'render/credits-resolve/credits.mp4'], YUV)
    clip('16-black-bars', 1920, ['-f', 'lavfi', '-i', 'color=black@0:s=1920x1080:r=24:d=80,format=rgba,drawbox=0:0:1920:138:black@1:fill:replace=1,drawbox=0:942:1920:138:black@1:fill:replace=1'], 'format=yuva444p10le', '4444'); print('bars')
# looks: the film's own light and colour, one per scene (glow, mist, grain and dark corners are separate effects in Resolve)
if 'looks' in sys.argv:
    N = 33; g = np.linspace(0, 1, N); b, gr, r = np.meshgrid(g, g, g, indexing='ij'); rgb = np.stack([r, gr, b], -1).reshape(-1, 3)
    raw = (rgb[None] * 65535).round().astype('<u2')[..., [1, 2, 0]]                       # gbrp16 planes: g b r
    for s, n, name in S:
        gain = grade.LOOK[s][1]; im = b''.join(raw[0, :, c].tobytes() for c in range(3)); w, h = N * N, N
        out = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'gbrp16le', '-s', f'{w}x{h}', '-i', '-', '-vf', f'format=gbrp,eq=gamma={gain},format=gbrp,{grade.CURVE},eq=saturation=1.06,format=gbrp', '-f', 'rawvideo', '-pix_fmt', 'gbrp', '-'], input=im, capture_output=True, check=True).stdout
        o = np.frombuffer(out, np.uint8).reshape(3, -1)[[2, 0, 1]].T / 255
        with open(f'resolve/looks/{name}.cube', 'w') as f: f.write(f'TITLE "Head Count {name}"\nLUT_3D_SIZE {N}\n' + ''.join('%.5f %.5f %.5f\n' % tuple(x) for x in o))
    print('looks')
if 'timeline' in sys.argv:
    subs = json.load(open('shots/subs.json')); tc = lambda t: '%02d:%02d:%02d,%03d' % (t // 3600, t // 60 % 60, t % 60, round(t * 1000) % 1000)
    open('resolve/subtitles-english.srt', 'w').write('\n'.join(f'{i + 1}\n{tc(a)} --> {tc(b)}\n{t}\n' for i, (a, b, t) in enumerate(subs)))
    V = []; t = 0
    for s, n, name in S: V.append((name, t, n)); t += n
    assert t == 1920; V += [('14-title', 1992, 120), ('15-credits', 2112, 360)]; END = 2472; A = ['A1-voices', 'A2-effects', 'A3-atmosphere-music']
    url = lambda f: 'file://' + urllib.parse.quote(os.path.join(M, f)); fr = lambda n: f'{n}/24s' if n else '0s'
    x = ['<?xml version="1.0" encoding="UTF-8"?>', '<!DOCTYPE fcpxml>', '<fcpxml version="1.9">', '<resources>', '<format id="r1" name="FFVideoFormat1080p24" frameDuration="1/24s" width="1920" height="1080" colorSpace="1-1-1 (Rec. 709)"/>']
    ids = {}
    for i, (nm, _, n) in enumerate(V + [('16-black-bars', 0, 1920)]): ids[nm] = f'v{i}'; x.append(f'<asset id="v{i}" name="{nm}" start="0s" duration="{fr(n)}" hasVideo="1" format="r1"><media-rep kind="original-media" src="{url(nm + ".mov")}"/></asset>')
    for i, nm in enumerate(A): ids[nm] = f'a{i}'; x.append(f'<asset id="a{i}" name="{nm}" start="0s" duration="{fr(END)}" hasAudio="1" audioSources="1" audioChannels="2" audioRate="48000"><media-rep kind="original-media" src="{url(nm + ".wav")}"/></asset>')
    x += ['</resources>', '<library><event name="The Last Head Count"><project name="The Last Head Count v3">', f'<sequence format="r1" duration="{fr(END)}" tcStart="0s" tcFormat="NDF" audioLayout="stereo" audioRate="48k"><spine>']
    for i, (nm, st, n) in enumerate(V):
        if nm == '14-title': x.append('<gap name="Black" offset="%s" start="0s" duration="%s"/>' % (fr(1920), fr(72)))
        x.append(f'<asset-clip ref="{ids[nm]}" name="{nm}" offset="{fr(st)}" start="0s" duration="{fr(n)}" format="r1" tcFormat="NDF"' + ('>' if i == 0 else '/>'))
        if i == 0:
            x.append(f'<asset-clip ref="{ids["16-black-bars"]}" lane="1" name="16-black-bars" offset="0s" start="0s" duration="{fr(1920)}" format="r1" tcFormat="NDF"/>')
            for j, a in enumerate(A): x.append(f'<asset-clip ref="{ids[a]}" lane="-{j + 1}" name="{a}" offset="0s" start="0s" duration="{fr(END)}" audioRole="{["dialogue", "effects", "music"][j]}"/>')
            x.append('</asset-clip>')
    x += ['</spine></sequence></project></event></library>', '</fcpxml>']; open('resolve/TIMELINE.fcpxml', 'w').write('\n'.join(x))
    rate = '<rate><timebase>24</timebase><ntsc>FALSE</ntsc></rate>'; vf = f'<samplecharacteristics>{rate}<width>1920</width><height>1080</height><pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance></samplecharacteristics>'
    def item(nm, st, n, ext, kind, ch=0):
        med = f'<video><duration>{n}</duration>{vf}</video>' if kind == 'v' else '<audio><samplecharacteristics><depth>24</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>2</channelcount></audio>'
        full = f'<file id="f-{nm}"><name>{nm}{ext}</name><pathurl>{url(nm + ext).replace("file://", "file://localhost")}</pathurl>{rate}<duration>{n}</duration><media>{med}</media></file>' if ch < 2 else f'<file id="f-{nm}"/>'
        src = f'<sourcetrack><mediatype>audio</mediatype><trackindex>{ch}</trackindex></sourcetrack>' if ch else ''
        return f'<clipitem id="c-{nm}-{ch}"><name>{nm}</name><duration>{n}</duration>{rate}<start>{st}</start><end>{st + n}</end><in>0</in><out>{n}</out>{full}{src}</clipitem>'
    y = f'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="5"><sequence id="s1"><name>The Last Head Count v3 (backup)</name><duration>{END}</duration>{rate}<timecode>{rate}<string>00:00:00:00</string><frame>0</frame><displayformat>NDF</displayformat></timecode><media><video><format>{vf}</format><track>' + '\n'.join(item(nm, st, n, '.mov', 'v') for nm, st, n in V) + '</track>\n<track>' + item('16-black-bars', 0, 1920, '.mov', 'v') + '</track></video>\n<audio>' + '\n'.join('<track>' + item(a, 0, END, '.wav', 'a', c) + '</track>' for a in A for c in (1, 2)) + '</audio></media></sequence></xmeml>'
    open('resolve/TIMELINE-backup.xml', 'w').write(y)
    import xml.dom.minidom as d; [d.parse(f'resolve/{f}') for f in ('TIMELINE.fcpxml', 'TIMELINE-backup.xml')]; print('timeline ok')
