"""Benchmark one config: python bench.py NAME W H STEPS SAMPLER SCHED CFG"""
import json, os, subprocess, sys, time, urllib.request
W = '/mnt/w'
name, w, h, steps, sampler, sched, cfg = sys.argv[1:8]
def files(repo):
    with urllib.request.urlopen(f'https://huggingface.co/api/models/{repo}') as f:
        return [s['rfilename'] for s in json.load(f)['siblings']]
repo = 'SG161222/RealVisXL_V5.0_Lightning'
fs = files(repo); print(fs, flush=True)
ck = [f for f in fs if f.endswith('.safetensors') and 'fp16' in f.lower() and '/' not in f] or [f for f in fs if f.endswith('.safetensors') and '/' not in f]
ck = ck[0]
vae_repo, vae_name = 'madebyollin/sdxl-vae-fp16-fix', 'sdxl.vae.safetensors'
for repo_, f, dst in [(repo, ck, f'{W}/model.safetensors'), (vae_repo, vae_name, f'{W}/vae.safetensors')]:
    if not os.path.exists(dst):
        subprocess.run(['curl', '-sSfL', '--retry', '5', '-o', dst, f'https://huggingface.co/{repo_}/resolve/main/{f}'], check=True)
    print(dst, os.path.getsize(dst) >> 20, 'MiB', flush=True)
items = json.load(open('prompts.json'))
P = {it['id']: it for it in items}
os.makedirs('out', exist_ok=True)
binp = f'{W}/bin/sd-cli' if os.path.exists(f'{W}/bin/sd-cli') else f'{W}/bin/sd'
for pid in ['004_0', '027_0', '257_0']:
    t0 = time.time()
    cmd = [binp, '-m', f'{W}/model.safetensors', '--vae', f'{W}/vae.safetensors', '-p', P[pid]['prompt'],
           '-n', 'text, watermark, cartoon, illustration, blurry, deformed, plastic, oversaturated',
           '--cfg-scale', cfg, '--sampling-method', sampler, '--steps', steps, '-W', w, '-H', h, '-s', str(P[pid]['seed']),
           '-t', str(os.cpu_count()), '-o', f'out/{name}_{pid}.png']
    if sched != '-': cmd += ['--scheduler', sched]
    r = subprocess.run(cmd, env=dict(os.environ, LD_LIBRARY_PATH=os.path.dirname(binp)))
    print(f'BENCH {name} {pid} rc={r.returncode} {time.time()-t0:.0f}s', flush=True)
