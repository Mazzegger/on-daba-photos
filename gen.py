"""Generate the recipe photos of one shard with stable-diffusion.cpp + FLUX.1 schnell (Apache-2.0).
Usage: python gen.py SHARD NSHARDS [ONLY_IDS_COMMA_SEPARATED]"""
import json, os, subprocess, sys, time
from PIL import Image

shard, nshards = int(sys.argv[1]), int(sys.argv[2])
only = set(sys.argv[3].split(',')) if len(sys.argv) > 3 and sys.argv[3] else None
W = os.environ.get('WORK', '/mnt/w')
items = json.load(open('prompts.json'))
if only:
    items = [it for it in items if it['id'] in only]
mine = [it for k, it in enumerate(items) if k % nshards == shard]
os.makedirs('out', exist_ok=True)
BR = f"img-{os.environ.get('SHARD', shard)}"
def git(*a):
    return subprocess.run(['git', '-C', 'out', '-c', 'user.name=photo-bot', '-c', 'user.email=photo-bot@users.noreply.github.com', *a], capture_output=True, text=True)
if not os.path.exists('out/.git'):
    git('init', '-q'); git('checkout', '-q', '-b', BR)
def push():
    git('add', '-A'); git('commit', '-qm', f'photos {BR}')
    r = git('push', '-q', '-f', os.environ['PUSH_URL'], BR)
    print('push', BR, r.returncode, r.stderr[-300:], flush=True)
done = 0
sd = json.load(open(f'{W}/paths.json'))
print(f'shard {shard}/{nshards}: {len(mine)} images', flush=True)
for it in mine:
    dst = f"out/{it['id']}.jpg"
    if os.path.exists(dst):
        continue
    t0 = time.time()
    cmd = [sd['bin'], '-m', sd['model'], '--vae', sd['vae'], '-p', it['prompt'], '--cfg-scale', str(it.get('cfg', 1.0)),
           '--sampling-method', 'euler_a', '--scheduler', 'sgm_uniform', '--steps', str(it.get('steps', 4)),
           '-W', str(it['w']), '-H', str(it['h']), '-s', str(it['seed']), '-t', str(os.cpu_count()), '-o', f"{W}/tmp.png"]
    if it.get('cfg', 1.0) > 1:
        cmd += ['-n', 'text, watermark, cartoon, illustration, painting, blurry, deformed, plastic, oversaturated']
    env = dict(os.environ, LD_LIBRARY_PATH=os.path.dirname(sd['bin']))
    r = subprocess.run(cmd, env=env, timeout=3000)
    if r.returncode != 0 or not os.path.exists(f'{W}/tmp.png'):
        print('FAIL', it['id'], r.returncode, flush=True)
        continue
    Image.open(f'{W}/tmp.png').convert('RGB').save(dst, quality=93)
    os.remove(f'{W}/tmp.png')
    print(f"ok {it['id']} {time.time() - t0:.0f}s", flush=True)
    done += 1
    if done % 3 == 0 and 'PUSH_URL' in os.environ:
        push()
if 'PUSH_URL' in os.environ:
    push()
