"""Pull the last year of contributions + the latest push into ../data/contrib.json.

Needs GH_TOKEN (the Action passes its GITHUB_TOKEN, or a PAT for private counts).
Stdlib only, so it runs before any pip install.
"""
import datetime as dt, json, os, sys, urllib.request

USER = os.environ.get('GH_USER', '1unarzDev')
TOKEN = os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
OUT = '../data/contrib.json'
STATSFM = os.environ.get('STATSFM_USER', 'liambray')
MUSIC = '../data/music.json'

Q = '''query($u:String!){ user(login:$u){ contributionsCollection{ contributionCalendar{
  weeks{ firstDay contributionDays{ weekday contributionCount } } } } } }'''


def api(url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers={
        'Authorization': 'bearer ' + TOKEN, 'User-Agent': 'profile-readme', 'Accept': 'application/vnd.github+json'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def ago(ts):
    days = (dt.datetime.now(dt.timezone.utc).date() - dt.datetime.fromisoformat(ts.replace('Z', '+00:00')).date()).days
    return 'today' if days <= 0 else 'yesterday' if days == 1 else '%d days ago' % days


def music():
    """stats.fm, past four weeks: the most-played track (with its cover) and top artists. Keeps the last good copy on failure."""
    base = 'https://api.stats.fm/api/v1/users/%s/' % STATSFM
    get = lambda p: json.load(urllib.request.urlopen(urllib.request.Request(
        base + p, headers={'User-Agent': 'profile-readme', 'Accept': 'application/json'}), timeout=30))
    try:
        tracks = get('top/tracks?range=weeks&limit=1')['items']
        artists = get('top/artists?range=weeks&limit=5')['items']
        stats = get('streams/stats?range=weeks')['items']
        t = tracks[0]
        out = {'track': t['track']['name'], 'artist': ', '.join(a['name'] for a in t['track']['artists']),
               'plays': t['streams'], 'artists': [a['artist']['name'] for a in artists],
               'hours': round((stats.get('durationMs') or 0) / 3.6e6), 'streams': stats.get('count') or 0}
        img = (t['track'].get('albums') or [{}])[0].get('image')
        if img:
            img = img.replace('768x768bb', '96x96bb')
            with urllib.request.urlopen(urllib.request.Request(img, headers={'User-Agent': 'profile-readme'}), timeout=30) as r:
                open('../data/cover.jpg', 'wb').write(r.read())
        json.dump(out, open(MUSIC, 'w'), ensure_ascii=False, separators=(',', ':'))
        print('music:', out)
    except Exception as e:
        print('music: kept last copy (%s)' % e)


def main():
    if not TOKEN:
        sys.exit('GH_TOKEN not set')
    r = api('https://api.github.com/graphql', {'query': Q, 'variables': {'u': USER}})
    if 'errors' in r:
        sys.exit(r['errors'])
    weeks = []
    for w in r['data']['user']['contributionsCollection']['contributionCalendar']['weeks']:
        days = [0] * 7  # partial first/last weeks padded by weekday (0 = Sunday)
        for d in w['contributionDays']:
            days[d['weekday']] = d['contributionCount']
        weeks.append({'start': w['firstDay'], 'days': days})
    weeks = weeks[-53:]

    last_push = {}
    for ev in api('https://api.github.com/users/%s/events/public?per_page=100' % USER):
        if ev['type'] == 'PushEvent' and ev['repo']['name'] != '%s/%s' % (USER, USER):
            last_push = {'repo': ev['repo']['name'], 'when': ago(ev['created_at'])}
            break

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({'weeks': weeks, 'last_push': last_push}, open(OUT, 'w'), separators=(',', ':'))
    music()
    print('weeks:', len(weeks), 'total:', sum(sum(w['days']) for w in weeks), 'last push:', last_push)


if __name__ == '__main__':
    main()
