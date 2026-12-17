"""Daily stats for the portfolio: latest public GitHub commit + Sikanderpur campaign total.
Keeps the previous values if a source can't be reached, so the site never shows blanks."""
import json, os, re, html, urllib.request, datetime

OUT = 'data/stats.json'
USER = 'satyam1401-iamsi3r4'
old = json.load(open(OUT)) if os.path.exists(OUT) else {}

def get(url, headers=None):
    req = urllib.request.Request(url, headers={'User-Agent': 'portfolio-stats', **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8', 'replace')

stats = {'updated': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
         'github': old.get('github'), 'campaign': old.get('campaign')}

# latest commit: most recently pushed public repo, skipping the site's own bots
BOTS = {'stats-bot', 'resume-bot'}
try:
    h = {'Accept': 'application/vnd.github+json'}
    if os.environ.get('GITHUB_TOKEN'):
        h['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    repos = json.loads(get(f'https://api.github.com/users/{USER}/repos?sort=pushed&per_page=5', h))
    for r in repos:
        if r.get('fork'):
            continue
        commits = json.loads(get(f"https://api.github.com/repos/{r['full_name']}/commits?per_page=10", h))
        c = next((c for c in commits if c['commit']['author']['name'] not in BOTS), None)
        if c:
            stats['github'] = {'repo': r['name'], 'message': c['commit']['message'].splitlines()[0][:90], 'date': c['commit']['author']['date']}
            break
except Exception as ex:
    print('github: kept old value', ex)

# campaign total from the TCLP donate page
try:
    page = get('https://www.thecommunitylibraryproject.org/donate-to-us/')
    text = html.unescape(re.sub(r'<[^>]+>', ' ', page))
    text = re.sub(r'\s+', ' ', text)
    m = re.search(r'₹\s?([\d,]{5,})\s*raised of\s*₹\s?([\d,]{5,})', text)
    d = re.search(r'([\d,]+)\s*donors', text)
    if m:
        stats['campaign'] = {'raised': m.group(1), 'goal': m.group(2), 'donors': d.group(1) if d else (old.get('campaign') or {}).get('donors', '')}
except Exception as ex:
    print('campaign: kept old value', ex)

os.makedirs('data', exist_ok=True)
json.dump(stats, open(OUT, 'w'), indent=1, ensure_ascii=False)
print(json.dumps(stats, ensure_ascii=False))
