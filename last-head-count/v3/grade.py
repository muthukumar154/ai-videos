"""The film finish: one place for the camera look. filters(W, H, shift) returns an ffmpeg chain: [in] -> graded, 2.39:1 wide picture on black, [out].
Gentle film contrast with soft highlights, cool shadows and warm lights, glow around lights (halation), slight lens softness at the edges, vignette, live grain."""
CURVE = "curves=master='0/0.012 0.10/0.078 0.25/0.235 0.5/0.54 0.75/0.79 0.92/0.925 1/0.965':red='0/0 0.25/0.238 0.6/0.612 1/1':blue='0/0.016 0.25/0.262 0.6/0.588 1/0.96'"
def filters(i, o, shift=0, bars=True, w=1920, h=1080, gain=1.0):
    ph = 804 if bars else h; y = (h - ph) // 2 + shift
    c = f"[{i}]format=gbrp,eq=gamma={gain},format=gbrp,{CURVE},eq=saturation=1.06,format=gbrp,split=3[{o}a][{o}b][{o}c];"
    c += f"[{o}b]lutrgb=r='clip((val-150)*2.1,0,255)':g='clip((val-165)*1.5,0,255)':b='clip((val-175)*1.2,0,255)',scale=iw/4:ih/4,gblur=sigma=9,scale={w}:{h}:flags=bilinear,format=gbrp[{o}g];"      # light bleeding inside the film, reddest
    c += f"[{o}c]scale=iw/4:ih/4,gblur=sigma=14,scale={w}:{h}:flags=bilinear,format=gbrp[{o}m];[{o}a][{o}m]blend=all_mode=screen:all_opacity=0.055,format=gbrp[{o}s];"                                          # a touch of mist in the lens
    c += f"[{o}s][{o}g]blend=all_mode=screen:all_opacity=0.34,vignette=angle=PI/5.4,crop={w}:{ph}:0:{y},noise=c0s=5:c0f=t+u:c1s=4:c1f=t+u:c2s=6:c2f=t+u,pad={w}:{h}:0:{(h - ph) // 2}:black,format=yuv420p[{o}]"
    return c
# scene: (how far the wide window moves down, brightness)
LOOK = dict(s01=(118, 1.14), s02=(-62, 1.05), s03=(20, 1.05), s04=(-60, 1.26), s05=(10, 1.2), knock=(-45, 1.22), s08=(20, 1.2), s09=(0, 1.15), s10=(30, 1.3), s11=(-20, 1.15), s12=(75, 1.2), s13=(-60, 1.14), s14=(0, 1.15))
