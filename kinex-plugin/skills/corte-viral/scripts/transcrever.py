"""Uso: python transcrever.py video.mp4 [saida.json]
Transcreve (pt e outros) com tempo de cada palavra e lista os picos de volume."""
import json,os,subprocess,sys,tarfile,urllib.request
import numpy as np, sherpa_onnx
N='sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8'
URL=f'https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/{N}.tar.bz2'
base=os.path.expanduser('~/.cache/corteviral'); d=f'{base}/{N}'
if not os.path.exists(f'{d}/tokens.txt'):
    os.makedirs(base,exist_ok=True); tmp=f'{base}/m.tar.bz2'
    urllib.request.urlretrieve(URL,tmp)
    with tarfile.open(tmp) as t: t.extractall(base,filter='data')
    os.remove(tmp)
raw=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout
x=np.frombuffer(raw,np.float32)
rec=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f'{d}/encoder.int8.onnx',decoder=f'{d}/decoder.int8.onnx',joiner=f'{d}/joiner.int8.onnx',tokens=f'{d}/tokens.txt',model_type='nemo_transducer',num_threads=os.cpu_count())
# blocos de ate 30 s, cortando no ponto mais silencioso
words=[];i=0;sr=16000
while i<len(x):
    j=min(len(x),i+30*sr)
    if j<len(x):
        a=j-5*sr; e=[np.abs(x[k:k+1600]).mean() for k in range(a,j,1600)]; j=a+int(np.argmin(e))*1600+800
    s=rec.create_stream(); s.accept_waveform(sr,x[i:j]); rec.decode_stream(s); r=s.result
    for tok,t in zip(r.tokens,r.timestamps):
        t=round(i/sr+t,2); new=tok.startswith((' ','▁')); tok=tok.lstrip(' ▁')
        if new or not words: words.append({'ini':t,'fim':round(t+.2,2),'palavra':tok})
        else: words[-1]['palavra']+=tok; words[-1]['fim']=round(t+.2,2)
    i=j
words=[w for w in words if w['palavra']]
rms=np.array([np.sqrt(np.mean(x[k:k+8000]**2)) for k in range(0,len(x),8000)])
picos=[round(k*.5,1) for k in np.argsort(rms)[::-1][:10] if rms[k]>2*np.median(rms)]
out={'texto':' '.join(w['palavra'] for w in words),'palavras':words,'picos_de_volume_s':sorted(picos)}
if len(sys.argv)>2: json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
print(json.dumps(out,ensure_ascii=False))
