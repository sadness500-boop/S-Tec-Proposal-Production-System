# S-Tec Proposal Production System (에스텍 제안서 제작시스템) — 한 파일 index.html 빌드
# 사용법: python3 source/build.py [출력경로]   (저장소 최상위에서 실행)
# Designed & Developed by Rat Rae Choi
import base64, json, os, sys
_ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]   # --force 같은 옵션은 출력 경로가 아님
S = os.path.dirname(os.path.abspath(__file__)) + '/'
V = S + 'vendor/'
def rd(p): return open(p, encoding='utf-8').read()
def scr(s): return s.replace('</script', '<\\/script')
def uri(p, mime): return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()
asset = json.loads(rd(V + 'assets-base.json'))
asset['icon'] = uri(V + 'icon.png', 'image/png')       # 메인화면 좌측 상단 아이콘 · 앱 아이콘 (사진 2)
asset['voc'] = asset['icon']                            # 표지 로고 = 앱 아이콘
asset['hero'] = uri(V + 'hero.jpg', 'image/jpeg')       # 제안서 출력물(PPT · Word · PDF) 표지용 정지 그림 (디오라마 애니메이션의 한 장면)
asset['heroAnim'] = uri(V + 'hero-anim.gif', 'image/gif')  # 메인화면 히어로 — 제안서 제작 디오라마 애니메이션 (원본 GIF 640×360)
asset['apps'] = {f[:-4]: uri(V + 'apps/' + f, 'image/png') for f in sorted(os.listdir(V + 'apps')) if f.endswith('.png')}
html = rd(S + 'index.html')
APPJS = '\n'.join(rd(S + f) for f in ['link.js', 'rfp.js', 'xlsest.js', 'ui.js', 'app.js', 'engine.js', 'media.js', 'deck.js', 'out.js'])
for ph, val in [('<!--LIBS-->', rd(V + 'libs.html')), ('<!--QR-->', rd(V + 'qr.html')),
                ('/*ASSETS*/', 'const ASSET=' + json.dumps(asset, ensure_ascii=False) + ';'),
                ('/*HF*/', scr(rd(S + 'hf.js'))), ('/*SITES*/', scr(rd(S + 'sites.js'))), ('/*KB*/', scr(rd(S + 'kb.js'))),
                ('/*APP*/', scr(APPJS)), ('<!--AUTHCSS-->', rd(V + 'auth-css.html')),
                ('/*SUPABASE*/', rd(V + 'supabase.js')), ('/*AUTH*/', rd(V + 'auth.js')), ('/*APPACCESS*/', scr(rd(S + 'app-access.js')))]:
    assert html.count(ph) == 1, ph
    html = html.replace(ph, val)
out = _ARGS[0] if len(_ARGS) > 0 else S + '../index.html'
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
# 안전장치: index.html 에만 고친 내용이 있으면(빌드 없이 직접 고친 것) 덮어써서 지우지 않도록 멈춤 — source 로 옮긴 뒤 다시, 또는 --force
if os.path.abspath(out) == os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html')) and os.path.exists(out) and '--force' not in sys.argv:
    _cur = set(l.strip() for l in open(out, encoding='utf-8').read().split('\n') if len(l.strip()) > 20)
    _new = set(l.strip() for l in html.split('\n'))
    _lost = [l for l in _cur if l not in _new and 'version' not in l]
    if _lost:
        print('⛔ index.html 에만 있는 줄', len(_lost), '개 — 빌드하면 사라집니다:'); [print('   ', l[:120]) for l in _lost[:12]]; sys.exit(1)
open(out, 'w', encoding='utf-8').write(html); print(out, len(html) // 1024, 'KB')
