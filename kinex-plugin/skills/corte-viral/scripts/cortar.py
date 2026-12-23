import re,subprocess,sys
src,out=sys.argv[1],sys.argv[2]
def run(*a): return subprocess.run(a,capture_output=True,text=True,check=True)
dur=float(run('ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src).stdout)
log=run('ffmpeg','-i',src,'-vn','-af','silencedetect=noise=-32dB:d=0.4','-f','null','-').stderr
ini=[float(x) for x in re.findall(r'silence_start: (-?[\d.]+)',log)]
fim=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
fim+= [dur]*(len(ini)-len(fim))
keep,t=[],0.0
for a,b in zip(ini,fim):
    if a+0.08-t>0.1: keep.append((t,a+0.08))
    t=max(t,b-0.08)
if dur-t>0.1: keep.append((t,dur))
f=''.join(f'[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-0.02}:d=0.02[a{i}];' for i,(a,b) in enumerate(keep))
f+=''.join(f'[v{i}][a{i}]' for i in range(len(keep)))+f'concat=n={len(keep)}:v=1:a=1[v][a]'
run('ffmpeg','-y','-i',src,'-filter_complex',f,'-map','[v]','-map','[a]','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac',out)
print(f'{dur:.1f}s -> {sum(b-a for a,b in keep):.1f}s, {len(keep)} trechos')
