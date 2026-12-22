import numpy as np, moderngl, math

W, H = 1080, 1920

# ---------------- math ----------------
def persp(fovy, aspect, n, f):
    t = 1 / math.tan(math.radians(fovy) / 2)
    m = np.zeros((4, 4), 'f4')
    m[0, 0] = t / aspect; m[1, 1] = t
    m[2, 2] = (f + n) / (n - f); m[2, 3] = 2 * f * n / (n - f); m[3, 2] = -1
    return m

def ortho(l, r, b, t, n, f):
    m = np.eye(4, dtype='f4')
    m[0, 0] = 2 / (r - l); m[1, 1] = 2 / (t - b); m[2, 2] = -2 / (f - n)
    m[0, 3] = -(r + l) / (r - l); m[1, 3] = -(t + b) / (t - b); m[2, 3] = -(f + n) / (f - n)
    return m

def lookat(eye, tgt, up=(0, 1, 0)):
    eye = np.array(eye, 'f4'); tgt = np.array(tgt, 'f4'); up = np.array(up, 'f4')
    f = tgt - eye; f /= np.linalg.norm(f)
    s = np.cross(f, up); s /= np.linalg.norm(s)
    u = np.cross(s, f)
    m = np.eye(4, dtype='f4')
    m[0, :3] = s; m[1, :3] = u; m[2, :3] = -f
    m[:3, 3] = -m[:3, :3] @ eye
    return m

def T(x=0, y=0, z=0):
    m = np.eye(4, dtype='f4'); m[:3, 3] = (x, y, z); return m

def S(x, y=None, z=None):
    if y is None: y = z = x
    return np.diag([x, y, z, 1]).astype('f4')

def RX(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]], 'f4')

def RY(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]], 'f4')

def RZ(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], 'f4')

def hexc(h, k=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x ** 2.2) * k for x in c)  # linear

# ---------------- meshes ----------------
def rbox_data(hx, hy, hz, r, n=7):
    r = min(r, hx, hy, hz)
    verts = []; idx = []
    faces = [((0, 1, 2), 1), ((0, 1, 2), -1), ((1, 2, 0), 1), ((1, 2, 0), -1), ((2, 0, 1), 1), ((2, 0, 1), -1)]
    h = np.array([hx, hy, hz])
    for (a, b, c), sgn in faces:
        base = len(verts)
        for i in range(n + 1):
            for j in range(n + 1):
                u = -1 + 2 * i / n; v = -1 + 2 * j / n
                # bias grid toward edges for nicer corners
                u = math.copysign(abs(u) ** 0.7, u); v = math.copysign(abs(v) ** 0.7, v)
                p = np.zeros(3); p[a] = u; p[b] = v; p[c] = sgn
                q = p * h
                core = np.clip(q, -(h - r), h - r)
                d = q - core; L = np.linalg.norm(d)
                nn = d / L if L > 1e-9 else p / np.linalg.norm(p)
                pos = core + nn * r
                uv = (pos[0] / hx * 0.5 + 0.5, pos[1] / hy * 0.5 + 0.5)
                verts.append((*pos, *nn, *uv))
        for i in range(n):
            for j in range(n):
                k = base + i * (n + 1) + j
                q4 = (k, k + n + 1, k + n + 2, k + 1)
                tri = [(q4[0], q4[1], q4[2]), (q4[0], q4[2], q4[3])]
                for t in tri:
                    # fix winding so normal points out
                    idx.append(t)
    v = np.array(verts, 'f4'); i = np.array(idx, 'i4').reshape(-1)
    return v, i

def sphere_data(nu=24, nv=16):
    verts = []; idx = []
    for i in range(nv + 1):
        th = math.pi * i / nv
        for j in range(nu + 1):
            ph = 2 * math.pi * j / nu
            p = (math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph))
            verts.append((*p, *p, j / nu, i / nv))
    for i in range(nv):
        for j in range(nu):
            k = i * (nu + 1) + j
            idx += [k, k + nu + 1, k + 1, k + 1, k + nu + 1, k + nu + 2]
    return np.array(verts, 'f4'), np.array(idx, 'i4')

def cyl_data(n=24):
    verts = []; idx = []
    for j in range(n + 1):
        ph = 2 * math.pi * j / n; c, s = math.cos(ph), math.sin(ph)
        verts.append((c, -1, s, c, 0, s, j / n, 0)); verts.append((c, 1, s, c, 0, s, j / n, 1))
    for j in range(n):
        k = 2 * j; idx += [k, k + 1, k + 2, k + 1, k + 3, k + 2]
    for y in (-1, 1):
        cb = len(verts); verts.append((0, y, 0, 0, y, 0, .5, .5))
        for j in range(n + 1):
            ph = 2 * math.pi * j / n
            verts.append((math.cos(ph), y, math.sin(ph), 0, y, 0, .5, .5))
        for j in range(n):
            idx += [cb, cb + 1 + j, cb + 2 + j]
    return np.array(verts, 'f4'), np.array(idx, 'i4')

def cone_data(n=24):
    verts = []; idx = []
    for j in range(n + 1):
        ph = 2 * math.pi * j / n; c, s = math.cos(ph), math.sin(ph)
        nn = np.array([c, 0.5, s]); nn /= np.linalg.norm(nn)
        verts.append((c, 0, s, *nn, 0, 0)); verts.append((0, 1, 0, *nn, 0, 1))
    for j in range(n):
        k = 2 * j; idx += [k, k + 1, k + 2]
    return np.array(verts, 'f4'), np.array(idx, 'i4')

def torus_data(R=1, r=0.3, nu=32, nv=12):
    verts = []; idx = []
    for i in range(nu + 1):
        a = 2 * math.pi * i / nu
        for j in range(nv + 1):
            b = 2 * math.pi * j / nv
            n = (math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b))
            p = ((R + r * math.cos(b)) * math.cos(a), r * math.sin(b), (R + r * math.cos(b)) * math.sin(a))
            verts.append((*p, *n, 0, 0))
    for i in range(nu):
        for j in range(nv):
            k = i * (nv + 1) + j
            idx += [k, k + nv + 1, k + 1, k + 1, k + nv + 1, k + nv + 2]
    return np.array(verts, 'f4'), np.array(idx, 'i4')

VS = """#version 330
uniform mat4 M; uniform mat4 VP; uniform mat4 LVP; uniform mat3 NM;
in vec3 in_pos; in vec3 in_norm; in vec2 in_uv;
out vec3 wp; out vec3 wn; out vec2 uv; out vec4 lp; out vec3 ln; out float ly;
void main(){
  ly = in_pos.y;
  vec4 w = M*vec4(in_pos,1.0);
  wp = w.xyz; wn = normalize(NM*in_norm);
  ln = in_norm; uv = in_uv; lp = LVP*w;
  gl_Position = VP*w;
}"""

FS = """#version 330
uniform vec3 col; uniform float gloss; uniform float emis; uniform float face; uniform vec2 faceOff;
uniform vec3 sunDir; uniform vec3 sunCol; uniform vec3 skyCol; uniform vec3 gndCol; uniform vec3 fogCol;
uniform float fogNear; uniform float fogFar; uniform vec3 camPos; uniform float shadowOn; uniform float aoOn;
uniform float checker; uniform float hy;
uniform sampler2D shadowMap; uniform sampler2D faceTex;
in vec3 wp; in vec3 wn; in vec2 uv; in vec4 lp; in vec3 ln; in float ly;
out vec4 fc;
const vec2 pd[12] = vec2[](vec2(-.326,-.406),vec2(-.840,-.074),vec2(-.696,.457),vec2(-.203,.621),vec2(.962,-.195),
 vec2(.473,-.480),vec2(.519,.767),vec2(.185,-.893),vec2(.507,.064),vec2(.896,.412),vec2(-.322,-.933),vec2(-.792,-.598));
void main(){
  vec3 N = normalize(wn); vec3 V = normalize(camPos-wp); vec3 L = normalize(sunDir);
  vec3 base = col;
  if(checker>0.0){ float c = mod(floor(wp.x/checker)+floor(wp.z/checker),2.0); base *= mix(0.93,1.04,c); }
  if(face>0.5 && ln.z>0.55){
    vec4 f = texture(faceTex, faceOff + clamp(uv,0.01,0.99)*0.125);
    base = mix(base, f.rgb, f.a);
  }
  // look upgrade 2026-12-21, adapted from the MIT-licensed "roblox" style kit in
  // github.com/artemnovitckii/claude-animation-skills (c) 2026 Artem Novitckii:
  // baked bottom-darker gradient on every part, matte plastic, wide soft shadows, bright sky fill.
  if(hy>0.0){ float v = clamp(ly/hy*0.5+0.5,0.0,1.0); base *= 1.0 - 0.17*pow(1.0-v,1.5); }
  float nl = dot(N,L);
  float sh = 1.0;
  if(shadowOn>0.5){
    vec3 p = lp.xyz/lp.w*0.5+0.5; float bias = 0.0007 + 0.0016*(1.0-max(nl,0.0));
    float ang = 6.2832*fract(52.9829*fract(dot(gl_FragCoord.xy, vec2(0.06711,0.00584))));
    mat2 rot = mat2(cos(ang),sin(ang),-sin(ang),cos(ang));
    float s=0.0; vec2 ts = 1.0/vec2(textureSize(shadowMap,0));
    for(int i=0;i<12;i++){ float d = texture(shadowMap, p.xy + rot*pd[i]*ts*6.0).r; s += (p.z-bias>d)?0.0:1.0; }
    sh = s/12.0;
    if(p.x<0.0||p.x>1.0||p.y<0.0||p.y>1.0||p.z>1.0) sh=1.0;
  }
  float diff = clamp((nl+0.12)/1.12,0.0,1.0);
  vec3 amb = mix(gndCol, skyCol, N.y*0.5+0.5);
  amb = mix(amb, vec3(dot(amb,vec3(.3333))), 0.35);              // cleaner colours in the shade
  float ao = 1.0; if(aoOn>0.5) ao = mix(0.78,1.0,smoothstep(0.0,0.7,wp.y));
  vec3 H = normalize(L+V);
  float spec = pow(max(dot(N,H),0.0), mix(12.0,70.0,gloss)) * gloss * gloss * 0.9;
  float fres = pow(1.0-max(dot(N,V),0.0), 4.0);
  vec3 c = base*(amb*ao*1.0 + sunCol*diff*sh*0.86);
  c += sunCol*spec*sh*0.5 + skyCol*fres*(0.06+0.16*gloss);
  c += base*emis;
  float fd = length(camPos-wp);
  c = mix(c, fogCol*2.1, smoothstep(fogNear, fogFar, fd));
  fc = vec4(c,1.0);
}"""

SVS = """#version 330
uniform mat4 M; uniform mat4 LVP; in vec3 in_pos; in vec3 in_norm; in vec2 in_uv;
void main(){ gl_Position = LVP*M*vec4(in_pos,1.0); }"""
SFS = """#version 330
void main(){}"""

QVS = """#version 330
in vec2 in_p; out vec2 uv; uniform vec4 rect;
void main(){ uv = in_p*0.5+0.5; vec2 p = rect.xy + (in_p*0.5+0.5)*rect.zw; gl_Position = vec4(p*2.0-1.0,0,1); }"""
POST = """#version 330
uniform sampler2D img; uniform sampler2D bloom; uniform float vig; uniform float expo; uniform float flash; uniform float sat;
in vec2 uv; out vec4 fc;
vec3 enc(vec3 x){ return mix(x*12.92, 1.055*pow(max(x,vec3(1e-5)),vec3(1.0/2.4))-0.055, step(0.0031308,x)); }
void main(){
  vec3 x = texture(img,uv).rgb*0.56*expo;
  x += texture(bloom,uv).rgb;
  x = mix(x, 0.8+0.2*(1.0-exp(-(x-0.8)/0.2*0.55)), step(0.8,x));   // soft shoulder instead of ACES: colours stay clean
  vec2 d = uv-0.5; x *= 1.0 - 0.3*vig*dot(d,d);
  vec3 c = enc(clamp(x,0.0,1.0));
  float l = dot(c,vec3(.299,.587,.114)); c = mix(vec3(l), c, sat);
  c = mix(clamp(c,0.0,1.0), vec3(1.0), flash);
  fc = vec4(c,1.0);
}"""
BLOOM = """#version 330
uniform sampler2D img; in vec2 uv; out vec4 fc;
vec3 glow(float lod, float r){            // smooth wide blur of the mip chain, only what is brighter than white
  vec3 s = vec3(0.0); float w = 0.0;
  for(int i=-2;i<=2;i++) for(int j=-2;j<=2;j++){
    float g = exp(-float(i*i+j*j)/3.0);
    vec3 x = textureLod(img, uv+vec2(float(i),float(j)*0.5625)*r, lod).rgb*0.56;
    float m = max(x.r,max(x.g,x.b));
    s += min(x,vec3(3.0))*smoothstep(0.95,1.7,m)*g; w += g; }
  return s/w; }
void main(){ fc = vec4(glow(4.0,0.009)*0.35 + glow(6.0,0.034)*0.45, 1.0); }"""
BG = """#version 330
uniform vec3 top; uniform vec3 bot; in vec2 uv; out vec4 fc;
void main(){ float k = smoothstep(0.35,1.0,uv.y); fc = vec4(mix(bot,top,k)*2.1,1.0); }"""
OVL = """#version 330
uniform sampler2D img; uniform float alpha; in vec2 uv; out vec4 fc;
void main(){ vec4 t = texture(img, vec2(uv.x,1.0-uv.y)); fc = vec4(t.rgb, t.a*alpha); }"""


class Obj:
    __slots__ = ('mesh', 'M', 'col', 'gloss', 'emis', 'face', 'shadow', 'checker')
    def __init__(self, mesh, M, col, gloss=0.5, emis=0.0, face=-1, shadow=True, checker=0.0):
        self.mesh = mesh; self.M = M; self.col = col; self.gloss = gloss; self.emis = emis
        self.face = face; self.shadow = shadow; self.checker = checker


class Engine:
    def __init__(self, samples=4):
        self.ctx = moderngl.create_context(standalone=True, backend='egl')
        ctx = self.ctx
        self.prog = ctx.program(vertex_shader=VS, fragment_shader=FS)
        self.sprog = ctx.program(vertex_shader=SVS, fragment_shader=SFS)
        self.post = ctx.program(vertex_shader=QVS, fragment_shader=POST)
        self.blm = ctx.program(vertex_shader=QVS, fragment_shader=BLOOM)
        self.blm_tex = ctx.texture((W // 6, H // 6), 4, dtype='f2'); self.blm_tex.repeat_x = self.blm_tex.repeat_y = False
        self.blm_fbo = ctx.framebuffer([self.blm_tex])       # glow at 1/6 size: same look, much faster
        self.ovl = ctx.program(vertex_shader=QVS, fragment_shader=OVL)
        self.bg = ctx.program(vertex_shader=QVS, fragment_shader=BG)
        self.meshes = {}
        self.ms_col = ctx.renderbuffer((W, H), 4, samples=samples, dtype='f2')
        self.ms_dep = ctx.depth_renderbuffer((W, H), samples=samples)
        self.ms_fbo = ctx.framebuffer([self.ms_col], self.ms_dep)
        self.res_tex = ctx.texture((W, H), 4, dtype='f2')
        self.res_fbo = ctx.framebuffer([self.res_tex])
        self.out_tex = ctx.texture((W, H), 3)
        self.out_fbo = ctx.framebuffer([self.out_tex])
        self.SM = 4096
        self.sh_tex = ctx.depth_texture((self.SM, self.SM))
        self.sh_tex.compare_func = ''
        self.sh_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.sh_fbo = ctx.framebuffer(depth_attachment=self.sh_tex)
        q = np.array([-1, -1, 1, -1, -1, 1, 1, 1], 'f4')
        qb = ctx.buffer(q)
        self.qpost = ctx.vertex_array(self.post, [(qb, '2f', 'in_p')])
        self.qblm = ctx.vertex_array(self.blm, [(qb, '2f', 'in_p')])
        self.qovl = ctx.vertex_array(self.ovl, [(qb, '2f', 'in_p')])
        self.qbg = ctx.vertex_array(self.bg, [(qb, '2f', 'in_p')])
        self.face_tex = None
        self.tex_cache = {}
        # primitives
        self.add_mesh('sphere', *sphere_data())
        self.add_mesh('cyl', *cyl_data())
        self.add_mesh('cone', *cone_data())
        self.add_mesh('torus', *torus_data())
        self.add_mesh('ground', *rbox_data(1, 1, 1, 0.01, n=2))

    def add_mesh(self, key, v, i):
        vb = self.ctx.buffer(v.tobytes()); ib = self.ctx.buffer(i.tobytes())
        va = self.ctx.vertex_array(self.prog, [(vb, '3f 3f 2f', 'in_pos', 'in_norm', 'in_uv')], ib)
        sa = self.ctx.vertex_array(self.sprog, [(vb, '3f 20x', 'in_pos')], ib)
        self.meshes[key] = (va, sa)
        return key

    def rbox(self, hx, hy, hz, r):
        key = ('rb', round(hx, 3), round(hy, 3), round(hz, 3), round(r, 3))
        if key not in self.meshes:
            self.add_mesh(key, *rbox_data(hx, hy, hz, r))
        return key

    def rbox_low(self, key):
        k = ('rl',) + key[1:]
        if k not in self.meshes: self.add_mesh(k, *rbox_data(*key[1:], n=3))
        return k

    def set_faces(self, rgba):  # rgba uint8 HxWx4 atlas 8x8 (slots 0-15 faces, 16+ prints)
        self.face_tex = self.ctx.texture((rgba.shape[1], rgba.shape[0]), 4, np.ascontiguousarray(rgba[::-1]).tobytes())
        self.face_tex.build_mipmaps(); self.face_tex.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); self.face_tex.anisotropy = 8.0

    def texture(self, key, rgba):
        if key not in self.tex_cache:
            t = self.ctx.texture((rgba.shape[1], rgba.shape[0]), 4, np.ascontiguousarray(rgba).tobytes())
            t.filter = (moderngl.LINEAR, moderngl.LINEAR)
            self.tex_cache[key] = t
        return self.tex_cache[key]

    def render(self, objs, cam, env, overlays=(), post=None):
        ctx = self.ctx
        eye, tgt, fov = cam['eye'], cam['tgt'], cam.get('fov', 45)
        roll = cam.get('roll', 0.0)
        V = lookat(eye, tgt)
        if roll: V = RZ(roll) @ V
        P = persp(fov, W / H, 0.2, 400)
        VPm = P @ V
        # shadow
        sd = np.array(env['sun'], 'f4'); sd /= np.linalg.norm(sd)
        c = np.array(env.get('shc', tgt), 'f4'); ext = env.get('shext', 18)
        LV = lookat(c + sd * 60, c, (0, 1, 0) if abs(sd[1]) < .99 else (0, 0, 1))
        LP = ortho(-ext, ext, -ext, ext, 1, 140)
        LVP = LP @ LV
        self.sh_fbo.use(); self.sh_fbo.clear(depth=1.0)
        ctx.viewport = (0, 0, self.SM, self.SM)
        ctx.enable(moderngl.DEPTH_TEST); ctx.disable(moderngl.CULL_FACE)
        self.sprog['LVP'].write(LVP.T.tobytes())
        # speed-up 2026-12-22 (big crowds): normal matrix once per object, skip what is off screen, coarse mesh for small parts
        n = len(objs); Ms = np.stack([o.M for o in objs]).astype('f4'); A3 = Ms[:, :3, :3]
        NMs = np.linalg.inv(A3).astype('f4')            # inverse; written untransposed below = inverse transpose in GL column order
        ctr = Ms[:, :3, 3]; sc_ = np.sqrt((A3 ** 2).sum(1)).max(1)
        rad = np.array([math.sqrt(o.mesh[1] ** 2 + o.mesh[2] ** 2 + o.mesh[3] ** 2) if o.mesh[0] == 'rb' else 1.75 for o in objs], 'f4') * sc_
        fw = np.array(tgt, 'f4') - np.array(eye, 'f4'); fw /= np.linalg.norm(fw)
        rel = ctr - np.array(eye, 'f4'); dep = rel @ fw; ty = math.tan(math.radians(fov) / 2); tx = ty * W / H
        vc = ctr @ V[:3, :3].T + V[:3, 3]
        ky = math.sqrt(1 + ty * ty); kx = math.sqrt(1 + tx * tx)
        vis = (dep > -rad) & (np.abs(vc[:, 0]) - tx * np.maximum(dep, 0) < rad * kx + 0.01) & (np.abs(vc[:, 1]) - ty * np.maximum(dep, 0) < rad * ky + 0.01)
        px = rad / np.maximum(dep, 0.3) / ty * H / 2
        lc = ctr @ LV[:3, :3].T + LV[:3, 3]; svis = (np.abs(lc[:, 0]) < ext + rad) & (np.abs(lc[:, 1]) < ext + rad)
        def mk_(i, small):
            m = objs[i].mesh
            return self.rbox_low(m) if (m[0] == 'rb' and small) else m
        spx = rad / ext * self.SM / 2
        for i, o in enumerate(objs):
            if o.shadow and svis[i]:
                self.sprog['M'].write(Ms[i].T.tobytes()); self.meshes[mk_(i, spx[i] < 160)][1].render()
        # main
        self.ms_fbo.use(); ctx.viewport = (0, 0, W, H)
        sky = env['fog']
        self.ms_fbo.clear(*sky, 1.0, depth=1.0)
        ctx.disable(moderngl.DEPTH_TEST)
        self.bg['top'].value = env.get('top', env['sky']); self.bg['bot'].value = env['fog']; self.bg['rect'].value = (0, 0, 1, 1)
        self.qbg.render(moderngl.TRIANGLE_STRIP)
        ctx.enable(moderngl.DEPTH_TEST)
        p = self.prog
        p['VP'].write(VPm.T.tobytes()); p['LVP'].write(LVP.T.tobytes())
        p['sunDir'].value = tuple(sd); p['sunCol'].value = env['sunc']; p['skyCol'].value = env['sky']
        p['gndCol'].value = env['gnd']; p['fogCol'].value = env['fog']
        p['fogNear'].value = env.get('fogn', 40.0); p['fogFar'].value = env.get('fogf', 160.0)
        p['camPos'].value = tuple(float(x) for x in eye); p['shadowOn'].value = 1.0
        self.sh_tex.use(0); p['shadowMap'].value = 0
        if self.face_tex: self.face_tex.use(1); p['faceTex'].value = 1
        for i, o in enumerate(objs):
            if not vis[i]: continue
            p['M'].write(Ms[i].T.tobytes()); p['NM'].write(NMs[i].tobytes()); p['col'].value = o.col; p['gloss'].value = o.gloss
            p['emis'].value = o.emis; p['checker'].value = o.checker
            p['aoOn'].value = 1.0 if o.mesh != 'ground' else 0.0
            mk = o.mesh; p['hy'].value = mk[2] if mk[0] == 'rb' else (0.0 if mk == 'ground' else 1.0)
            if o.face >= 0:
                p['face'].value = 1.0; p['faceOff'].value = ((o.face % 8) * 0.125, 0.875 - (o.face // 8) * 0.125)
            else:
                p['face'].value = 0.0
            self.meshes[mk_(i, px[i] < 110)][0].render()
        ctx.copy_framebuffer(self.res_fbo, self.ms_fbo)
        self.res_tex.build_mipmaps(); self.res_tex.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        # post
        ctx.disable(moderngl.DEPTH_TEST)
        self.blm_fbo.use(); ctx.viewport = (0, 0, W // 6, H // 6)
        self.res_tex.use(0); self.blm['img'].value = 0; self.blm['rect'].value = (0, 0, 1, 1); self.qblm.render(moderngl.TRIANGLE_STRIP)
        self.out_fbo.use(); ctx.viewport = (0, 0, W, H)
        pp = post or {}
        self.blm_tex.use(1); self.post['bloom'].value = 1
        self.res_tex.use(0); self.post['img'].value = 0
        self.post['vig'].value = pp.get('vig', 0.9); self.post['expo'].value = pp.get('expo', 1.0)
        self.post['flash'].value = pp.get('flash', 0.0); self.post['sat'].value = pp.get('sat', 1.14)
        self.post['rect'].value = (0, 0, 1, 1)
        self.qpost.render(moderngl.TRIANGLE_STRIP)
        ctx.enable(moderngl.BLEND); ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
        for tex, rect, a in overlays:  # rect in 0..1 coords (x,y from bottom,w,h)
            tex.use(0); self.ovl['img'].value = 0; self.ovl['alpha'].value = a; self.ovl['rect'].value = rect
            self.qovl.render(moderngl.TRIANGLE_STRIP)
        ctx.disable(moderngl.BLEND)
        return self.out_fbo.read(components=3)  # bottom-up rows
