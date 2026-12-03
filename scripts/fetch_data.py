"""Collect everything the banners need from the GitHub API (stdlib only).

Source of truth = your repositories:
  * languages  -> /repos/{r}/languages (bytes, summed over all non-fork repos)
  * tools      -> detected from repo files (package.json, pom.xml, vercel.json,
                  AndroidManifest.xml, requirements.txt, ...) - nothing is guessed
  * stats      -> repos / stars / followers / contribution calendar

Writes .github/scripts/data.json. PROFILE_TOKEN (a PAT) adds private repos and
the contribution calendar; GITHUB_TOKEN / no token = public repos only.
"""
import json, os, re, sys, urllib.request, urllib.error, datetime

USER = os.environ.get("GH_USER", "giiibbbs")
TOKEN = os.environ.get("PROFILE_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "..", "stack.config.json")))


def _req(url, data=None, raw=False):
    req = urllib.request.Request(url, data=data)
    req.add_header("Accept", "application/vnd.github.raw" if raw else "application/vnd.github+json")
    req.add_header("User-Agent", "profile-readme-bot")
    if TOKEN:
        req.add_header("Authorization", "Bearer " + TOKEN)
    with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read()
    return body.decode("utf-8", "replace") if raw else json.loads(body)


api = _req


def repos():
    out, page = [], 1
    while True:
        base = (f"https://api.github.com/user/repos?affiliation=owner&per_page=100&page={page}" if TOKEN
                else f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}")
        try:
            chunk = api(base)
        except urllib.error.HTTPError:
            if not TOKEN:
                raise
            chunk = api(f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}")
        out += chunk
        if len(chunk) < 100:
            return [r for r in out if r["owner"]["login"].lower() == USER.lower()]
        page += 1


# ---------------------------------------------------------------- tools ----
FILE_RULES = [  # (regex on repo-relative path, tool slug)
    (r"(^|/)vercel\.json$", "vercel"),
    (r"(^|/)(Dockerfile|docker-compose\.ya?ml)$", "docker"),
    (r"(^|/)firebase\.json$", "firebase"),
    (r"(^|/)AndroidManifest\.xml$", "androidstudio"),
    (r"(^|/)tailwind\.config\.\w+$", "tailwindcss"),
    (r"(^|/)vite\.config\.\w+$", "vite"),
    (r"(^|/)next\.config\.\w+$", "nextdotjs"),
    (r"\.ipynb$", "jupyter"),
    (r"(^|/)\.github/workflows/[^/]+\.ya?ml$", "githubactions"),
    (r"(^|/)package\.json$", "nodedotjs"),
    (r"(^|/)pom\.xml$", "apachemaven"),
    (r"(^|/)composer\.json$", "composer"),
]
MANIFESTS = re.compile(r"(^|/)(package\.json|requirements\.txt|pyproject\.toml|pom\.xml|build\.gradle(\.kts)?|composer\.json)$")
JS_DEPS = {"react": "react", "express": "express", "mysql": "mysql", "mysql2": "mysql", "pg": "postgresql",
           "mongodb": "mongodb", "mongoose": "mongodb", "sqlite3": "sqlite", "better-sqlite3": "sqlite",
           "bootstrap": "bootstrap", "tailwindcss": "tailwindcss", "firebase": "firebase",
           "@supabase/supabase-js": "supabase", "vite": "vite", "next": "nextdotjs"}
TEXT_RULES = {  # manifest basename -> {regex: slug}
    "pom.xml": {r"mysql": "mysql", r"spring-boot": "springboot", r"postgresql": "postgresql", r"sqlite": "sqlite", r"mongodb": "mongodb"},
    "build.gradle": {r"com\.android": "androidstudio", r"mysql": "mysql", r"sqlite": "sqlite", r"firebase": "firebase"},
    "build.gradle.kts": {r"com\.android": "androidstudio", r"mysql": "mysql", r"sqlite": "sqlite", r"firebase": "firebase"},
    "requirements.txt": {r"^\s*pandas": "pandas", r"^\s*numpy": "numpy", r"^\s*tensorflow": "tensorflow",
                         r"^\s*scikit-learn": "scikitlearn", r"^\s*flask": "flask", r"^\s*django": "django",
                         r"^\s*torch": "pytorch", r"^\s*opencv": "opencv"},
    "composer.json": {r"laravel/framework": "laravel"},
}
TEXT_RULES["pyproject.toml"] = TEXT_RULES["requirements.txt"]


def detect_tools(repo):
    found = set()
    try:
        tree = api(f"https://api.github.com/repos/{repo['full_name']}/git/trees/{repo['default_branch']}?recursive=1")["tree"]
    except Exception as e:
        print("no tree for", repo["name"], e, file=sys.stderr)
        return found
    paths = [t["path"] for t in tree if t["type"] == "blob"
             and not re.search(r"(^|/)(node_modules|vendor|\.git|build|dist)/", t["path"])]
    for p in paths:
        for rx, slug in FILE_RULES:
            if re.search(rx, p):
                found.add(slug)
    manifests = sorted((p for p in paths if MANIFESTS.search(p)), key=lambda p: p.count("/"))[:6]
    for p in manifests:
        try:
            txt = api(f"https://api.github.com/repos/{repo['full_name']}/contents/{p}", raw=True)
        except Exception:
            continue
        base = p.rsplit("/", 1)[-1]
        if base == "package.json":
            for dep, slug in JS_DEPS.items():
                if re.search(r'"%s"\s*:' % re.escape(dep), txt):
                    found.add(slug)
        for rx, slug in TEXT_RULES.get(base, {}).items():
            if re.search(rx, txt, re.I | re.M):
                found.add(slug)
    return found


# ---------------------------------------------------------------- stats ----
def contributions():
    if not TOKEN:
        return None
    q = """query($u:String!){user(login:$u){contributionsCollection{
      totalCommitContributions totalPullRequestContributions totalIssueContributions
      totalRepositoriesWithContributedCommits
      contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
    try:
        d = api("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"u": USER}}).encode())
        cc = d["data"]["user"]["contributionsCollection"]
        cal = cc["contributionCalendar"]
    except Exception as e:
        print("graphql failed:", e, file=sys.stderr)
        return None
    today = datetime.date.today().isoformat()
    days = sorted((x["date"], x["contributionCount"]) for w in cal["weeks"] for x in w["contributionDays"])
    days = [x for x in days if x[0] <= today]
    best = run = 0
    best_end = None
    for dt, c in days:
        run = run + 1 if c else 0
        if run > best:
            best, best_end = run, dt
    cur = 0
    cur_end = None
    for i, (dt, c) in enumerate(reversed(days)):
        if c:
            cur += 1
            cur_end = cur_end or dt
        elif i:
            break
    def back(end, n):
        return (datetime.date.fromisoformat(end) - datetime.timedelta(days=n - 1)).isoformat() if end and n else None
    return {"contributions": cal["totalContributions"], "active_days": sum(1 for _, c in days if c),
            "streak": f"{cur}d", "best_streak": f"{best}d",
            "streak_days": cur, "best_streak_days": best,
            "streak_range": [back(cur_end, cur), cur_end], "best_streak_range": [back(best_end, best), best_end],
            "since": days[0][0] if days else None,
            "commits": cc["totalCommitContributions"], "prs": cc["totalPullRequestContributions"],
            "issues": cc["totalIssueContributions"], "contributed_to": cc["totalRepositoriesWithContributedCommits"]}


def main():
    rs = repos()
    skip = {s.lower() for s in CFG.get("exclude_repos", [])} | {USER.lower()}
    langs, tools, scanned = {}, {}, 0
    for r in rs:
        if r["fork"] or r["name"].lower() in skip:
            continue
        try:
            l = api(r["languages_url"])
        except Exception as e:
            print("skip", r["name"], e, file=sys.stderr)
            continue
        scanned += 1
        for k, v in l.items():
            langs[k] = langs.get(k, 0) + v
        for t in detect_tools(r) | {"git", "github"}:   # every repo lives in git on GitHub
            tools[t] = tools.get(t, 0) + 1
    u = api(f"https://api.github.com/users/{USER}")
    stats = {"repos": len(rs), "stars": sum(r["stargazers_count"] for r in rs),
             "followers": u["followers"], "following": u["following"]}
    c = contributions()
    if c:
        stats.update(c)
    json.dump({"languages": langs, "tools": tools, "scanned": scanned, "stats": stats,
               "has_token": bool(TOKEN)}, open(os.path.join(HERE, "data.json"), "w"), indent=1)
    print("repos", len(rs), "scanned", scanned, "languages", len(langs), "tools", sorted(tools))


if __name__ == "__main__":
    main()
