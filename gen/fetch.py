"""Pull the last year of contributions + the latest push into ../data/contrib.json.

Needs GH_TOKEN (the Action passes its GITHUB_TOKEN, or a PAT for private counts).
Stdlib only, so it runs before any pip install.
"""
import datetime as dt, json, os, sys, urllib.request

USER = os.environ.get('GH_USER', '1unarzDev')
TOKEN = os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
OUT = '../data/contrib.json'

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
    print('weeks:', len(weeks), 'total:', sum(sum(w['days']) for w in weeks), 'last push:', last_push)


if __name__ == '__main__':
    main()
