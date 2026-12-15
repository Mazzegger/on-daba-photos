"""Download RealVisXL V5.0 Lightning (openrail++) + SDXL fp16-fix VAE (MIT), write paths.json."""
import json, os, subprocess
W = os.environ.get('WORK', '/mnt/w')
F = [('SG161222/RealVisXL_V5.0_Lightning', 'RealVisXL_V5.0_Lightning_fp16.safetensors', 'model.safetensors'),
     ('madebyollin/sdxl-vae-fp16-fix', 'sdxl.vae.safetensors', 'vae.safetensors')]
paths = {}
for repo, name, dst in F:
    p = f'{W}/{dst}'
    if not os.path.exists(p):
        subprocess.run(['curl', '-sSfL', '--retry', '5', '-o', p, f'https://huggingface.co/{repo}/resolve/main/{name}'], check=True)
    print(dst, os.path.getsize(p) >> 20, 'MiB', flush=True)
    paths[dst.split('.')[0]] = p
for cand in ['sd-cli', 'sd']:
    if os.path.exists(f'{W}/bin/{cand}'):
        paths['bin'] = f'{W}/bin/{cand}'; break
json.dump(paths, open(f'{W}/paths.json', 'w')); print(paths)
