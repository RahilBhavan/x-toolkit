#!/usr/bin/env python3
"""Check the T3 content connector from the Mac. Standard library only; never prints the token.

    python3 probe_connector.py [path/to/connector-private.json]
Without a path it searches ~/Downloads for connector-private.json.
"""
import base64, json, sys, urllib.error, urllib.request
from pathlib import Path


def find_credential():
    if len(sys.argv) > 1:
        return Path(sys.argv[1]).expanduser()
    hits = sorted(Path.home().joinpath('Downloads').rglob('connector-private.json'))
    if not hits:
        raise SystemExit('connector-private.json not found under ~/Downloads. Pass its path.')
    return hits[-1]


def main():
    cred = json.loads(find_credential().read_text())
    url, token = cred['endpoint'], cred['token']

    def rpc(method, params=None, auth=True):
        headers = {'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream'}
        if auth:
            headers['Authorization'] = 'Bearer ' + token
        body = {'jsonrpc': '2.0', 'id': 1, 'method': method, **({'params': params} if params is not None else {})}
        with urllib.request.urlopen(urllib.request.Request(url, json.dumps(body).encode(), headers), timeout=30) as r:
            return json.load(r)

    result = {'endpoint': url}
    try:
        rpc('tools/list', auth=False)
        result['anonymous'] = 'accepted (unexpected)'
    except urllib.error.HTTPError as e:
        result['anonymous'] = e.code
    rpc('initialize', {'protocolVersion': '2025-11-25', 'capabilities': {},
                       'clientInfo': {'name': 'mac-probe', 'version': '1'}})
    call = lambda name, args: rpc('tools/call', {'name': name, 'arguments': args})['result']
    plan = call('get_content_plan', {})['structuredContent']
    result.update(plan_revision=plan['revision'], episodes=len(plan['episodes']))
    served = clean = 0
    image_ok = None
    for e in plan['episodes']:
        res = call('get_content_package', {'episode_id': e['episode_id']})
        if res.get('isError'):
            continue
        pkg = res['structuredContent']
        served += 1
        clean += not pkg['evidence_gaps']
        if image_ok is None and pkg['assets']:
            img = call('get_content_image', {'episode_id': e['episode_id'], 'asset_sha256': pkg['assets'][0]['sha256']})
            image_ok = base64.b64decode(img['content'][0]['data'])[:4] == b'\x89PNG'
    if image_ok is None:
        print('note: no served package has an asset (text-only notes); image probe skipped', file=sys.stderr)
    result.update(packages_served=served, packages_without_gaps=clean, image_png=image_ok)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
