"""Pick and download the FLUX.1 schnell GGUF files from Hugging Face, write paths.json."""
import json, os, re, subprocess, urllib.request

W = os.environ.get('WORK', '/mnt/w')
REPOS = ['second-state/FLUX.1-schnell-GGUF', 'city96/FLUX.1-schnell-gguf']

def files(repo):
    with urllib.request.urlopen(f'https://huggingface.co/api/models/{repo}') as f:
        return [s['rfilename'] for s in json.load(f)['siblings']]

def pick(names, *pats, avoid=()):
    for p in pats:
        for n in names:
            if re.search(p, n, re.I) and not any(re.search(a, n, re.I) for a in avoid):
                return n
    return None

main = files(REPOS[0])
print('files:', main)
choice = {
    'flux': (REPOS[0], pick(main, r'schnell.*q4_0\.gguf$', r'schnell.*q4_k.*\.gguf$', r'schnell.*q5.*\.gguf$')),
    't5': (REPOS[0], pick(main, r't5xxl.*q4_k.*\.gguf$', r't5xxl.*q4_0\.gguf$', r't5xxl.*q5.*\.gguf$', r't5xxl.*q8_0\.gguf$', r't5xxl.*fp16.*safetensors$')),
    'clip': (REPOS[0], pick(main, r'clip_l.*\.safetensors$', r'clip_l.*\.gguf$')),
    'vae': (REPOS[0], pick(main, r'(^|/)ae\.safetensors$', r'vae.*\.safetensors$')),
}
if not choice['flux'][1]:
    alt = files(REPOS[1]); choice['flux'] = (REPOS[1], pick(alt, r'q4_0\.gguf$', r'q4_k_s\.gguf$'))
print('choice:', choice)
paths = {}
for k, (repo, name) in choice.items():
    assert name, f'no file for {k}'
    dst = f'{W}/{os.path.basename(name)}'
    if not os.path.exists(dst):
        subprocess.run(['curl', '-sSfL', '--retry', '5', '-o', dst, f'https://huggingface.co/{repo}/resolve/main/{name}'], check=True)
    paths[k] = dst
    print(k, dst, os.path.getsize(dst) // 2**20, 'MiB', flush=True)
for cand in ['sd-cli', 'sd']:
    p = f'{W}/sdcpp/build/bin/{cand}'
    if os.path.exists(p):
        paths['bin'] = p; break
assert 'bin' in paths, os.listdir(f'{W}/sdcpp/build/bin')
json.dump(paths, open(f'{W}/paths.json', 'w'))
print(paths)
