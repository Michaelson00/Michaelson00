"""Draws activity.svg and contributions.svg from GitHub contribution data."""
import json, os, urllib.request

QUERY = """query($u:String!){user(login:$u){contributionsCollection{
 totalCommitContributions totalPullRequestContributions totalIssueContributions
 contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
req = urllib.request.Request("https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"u": "Michaelson00"}}).encode(),
    headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
c = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]

days = [d for w in c["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
best = run = 0
months = {}
for d in days:
    n = d["contributionCount"]
    run = run + 1 if n else 0
    best = max(best, run)
    months[d["date"][:7]] = months.get(d["date"][:7], 0) + n

F = "Inter, 'Segoe UI', Helvetica, Arial, sans-serif"

def text(x, y, s, size, fill="#f2f2f0", weight=400, anchor="middle"):
    return (f'<text x="{x}" y="{y}" font-family="{F}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}">{s}</text>')

def save(name, height, body):
    with open(name, "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{height}" viewBox="0 0 720 {height}">'
                f'<rect width="720" height="{height}" rx="18" fill="#0b0b0c"/>{body}</svg>\n')

# Number tiles, same look as the headline numbers on the portfolio
tiles = [(c["totalCommitContributions"], "Commits"), (c["totalPullRequestContributions"], "Pull requests"),
         (c["totalIssueContributions"], "Issues"), (best, "Best streak in days")]
body = ""
for i, (n, label) in enumerate(tiles):
    x, y = 12 + (i % 2) * 354, 12 + (i // 2) * 122
    body += (f'<rect x="{x}" y="{y}" width="342" height="110" rx="14" fill="#fff" fill-opacity=".055" '
             f'stroke="#fff" stroke-opacity=".14"/>')
    body += text(x + 171, y + 56, n, 42, "#ff8a55", 700) + text(x + 171, y + 88, label, 19, "#b4b4bb")
save("activity.svg", 256, body)

# Monthly bar chart for the last 12 months
last = sorted(months)[-12:]
top = max(months[m] for m in last) or 1
names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
total = c["contributionCalendar"]["totalContributions"]
body = text(32, 46, "Contributions by month", 24, weight=700, anchor="start")
body += text(32, 76, f"{total} in the last year", 19, "#b4b4bb", anchor="start")
for i, m in enumerate(last):
    n = months[m]
    h = max(4, round(210 * n / top))
    x = 30 + i * 56
    body += f'<rect x="{x}" y="{330 - h}" width="40" height="{h}" rx="4" fill="#ff6a2b"/>'
    body += text(x + 20, 320 - h, n, 17) + text(x + 20, 358, names[int(m[5:]) - 1], 17, "#b4b4bb")
save("contributions.svg", 384, body)
