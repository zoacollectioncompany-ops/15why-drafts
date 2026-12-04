import sys, json, os, numpy as np, soundfile as sf
from fractions import Fraction
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro
D=os.path.expanduser('~/tts_models')
k=Kokoro(D+'/kokoro-v1.0.onnx', D+'/voices-v1.0.bin')
ep=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
for i,l in enumerate(ep['lines']):
    # optional "pitch" (e.g. 0.84 = deeper voice): synthesize faster, then stretch, so the final pace still equals "speed"
    p=float(l.get('pitch',1.0))
    s,sr=k.create(l['text'], voice=l['voice'], speed=l.get('speed',1.0)/p, lang='es')
    if p!=1.0:
        f=Fraction(1/p).limit_denominator(100); s=resample_poly(s, f.numerator, f.denominator).astype(np.float32)
    sf.write(f"{out}/l{i:02d}.wav", s, sr)
    print(i, l['voice'], round(len(s)/sr,2), l['text'])
