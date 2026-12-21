"""Zet beelden voor een review online en geef de Markdown om ze in een pull request te tonen.

Gebruik:
    python3 scripts/review_beelden.py <issuenummer> <beeld>[::<bijschrift>] [<beeld>[::<bijschrift>] ...]

Voorbeeld:
    python3 scripts/review_beelden.py 54 \\
        "uit/voor_na.png::Middenrisaliet vanaf het plein, links voor en rechts na" \\
        "uit/3205_dakhuizen.png::Dakhuizen: tekening HUA 959-3205 en model om en om"

Het script verkleint elk beeld tot een JPEG van hoogstens 1600 px en zet het op de branch
`review-beelden`, in de map met het issuenummer. Die branch staat los van de code: er hoort niets
van in `main` of in je taakbranch. Je werkmap en je eigen branch blijven onaangeroerd.

Het script drukt Markdown af met een beeld per regel en het bijschrift eronder. Zet die in de
beschrijving van je pull request, of plaats hem als opmerking:
    gh pr comment <nummer> --body "$(python3 scripts/review_beelden.py <issue> ...)"

Zonder bijschrift wordt de bestandsnaam het bijschrift. Noem in het bijschrift wat de beoordelaar
ziet, en bij archiefmateriaal de bron (archief en nummer, bijvoorbeeld "HUA 959-3205" of "RAN GN8177").
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

BRANCH = "review-beelden"
MAX_PX = 1600
POGINGEN = 5
LEESMIJ = """# Beelden voor reviews

Deze branch staat los van de code en wordt nooit samengevoegd. Agents zetten hier met
`scripts/review_beelden.py` beelden neer die ze in een pull request tonen: renders van het model
en vergelijkingen met tekeningen en foto's uit het archief, per map met het issuenummer.

Archiefmateriaal staat hier alleen als uitsnede in een vergelijking, met de bron in het bijschrift
van de pull request. Wie bezwaar heeft tegen een beeld: open een issue, dan halen we het weg.
"""


def git(*args, invoer=None, env=None, stil=False):
    r = subprocess.run(["git", *args], input=invoer, capture_output=True, text=True, env=env)
    if r.returncode and not stil:
        sys.exit(f"git {' '.join(args[:2])} mislukte: {r.stderr.strip()[:400]}")
    return r


def naar_jpeg(bron, doel):
    """Verklein tot hoogstens MAX_PX en sla op als JPEG; zonder sips of ffmpeg: kopieer het beeld."""
    if shutil.which("sips"):
        r = subprocess.run(["sips", "-Z", str(MAX_PX), "-s", "format", "jpeg", "-s", "formatOptions", "85",
                            bron, "--out", doel], capture_output=True, text=True)
        if r.returncode == 0:
            return doel
    if shutil.which("ffmpeg"):
        schaal = f"scale='if(gt(iw,ih),min({MAX_PX},iw),-2)':'if(gt(iw,ih),-2,min({MAX_PX},ih))'"
        r = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", bron, "-vf", schaal, "-q:v", "3", doel],
                           capture_output=True, text=True)
        if r.returncode == 0:
            return doel
    kopie = os.path.splitext(doel)[0] + os.path.splitext(bron)[1].lower()
    shutil.copyfile(bron, kopie)
    return kopie


def slug(pad):
    naam = os.path.splitext(os.path.basename(pad))[0].lower()
    return re.sub(r"[^a-z0-9_-]+", "-", naam).strip("-") or "beeld"


def repo_naam():
    url = git("remote", "get-url", "origin").stdout.strip()
    m = re.search(r"github\.com[:/](.+?)(?:\.git)?$", url)
    if not m:
        sys.exit(f"origin is geen GitHub-repository: {url}")
    return m.group(1)


def main():
    if len(sys.argv) < 3 or not sys.argv[1].lstrip("#").isdigit():
        sys.exit(__doc__)
    issue = sys.argv[1].lstrip("#")
    beelden = []
    for arg in sys.argv[2:]:
        pad, _, bijschrift = arg.partition("::")
        if not os.path.isfile(pad):
            sys.exit(f"Beeld niet gevonden: {pad}")
        bijschrift = bijschrift.strip() or os.path.splitext(os.path.basename(pad))[0].replace("_", " ")
        beelden.append((pad, bijschrift))

    os.chdir(git("rev-parse", "--show-toplevel").stdout.strip())
    repo = repo_naam()
    tmp = tempfile.mkdtemp(prefix="review-beelden-")
    try:
        bestanden = []  # (pad op de branch, blob, bijschrift)
        gebruikt = set()
        for pad, bijschrift in beelden:
            naam = slug(pad)
            while naam in gebruikt:
                naam += "-2"
            gebruikt.add(naam)
            klein = naar_jpeg(os.path.abspath(pad), os.path.join(tmp, naam + ".jpg"))
            blob = git("hash-object", "-w", klein).stdout.strip()
            bestanden.append((f"{issue}/{os.path.basename(klein)}", blob, bijschrift))
        leesmij_blob = git("hash-object", "-w", "--stdin", invoer=LEESMIJ).stdout.strip()

        index = os.path.join(tmp, "index")
        env = {**os.environ, "GIT_INDEX_FILE": index}
        # commit-tree volgt commit.gpgsign niet vanzelf: onderteken dan expliciet, net als een gewone commit
        teken = ["-S"] if git("config", "--bool", "commit.gpgsign", stil=True).stdout.strip() == "true" else []
        for poging in range(1, POGINGEN + 1):
            git("fetch", "-q", "origin", f"+refs/heads/{BRANCH}:refs/remotes/origin/{BRANCH}", stil=True)
            ouder = git("rev-parse", "-q", "--verify", f"refs/remotes/origin/{BRANCH}", stil=True).stdout.strip()
            if os.path.exists(index):
                os.remove(index)
            if ouder:
                git("read-tree", ouder, env=env)
            else:
                git("update-index", "--add", "--cacheinfo", f"100644,{leesmij_blob},LEESMIJ.md", env=env)
            for doelpad, blob, _ in bestanden:
                git("update-index", "--add", "--cacheinfo", f"100644,{blob},{doelpad}", env=env)
            boom = git("write-tree", env=env).stdout.strip()
            bericht = f"Beelden voor de review van #{issue}"
            r = git("commit-tree", *teken, boom, *(["-p", ouder] if ouder else []), "-m", bericht, stil=True)
            if r.returncode:
                sys.exit(f"De commit mislukte (ondertekenen?): {r.stderr.strip()[:300]}\n"
                         "Zet ondertekenen niet uit en open geen sleutelbestanden: stop en meld het.")
            commit = r.stdout.strip()
            r = git("push", "-q", "origin", f"{commit}:refs/heads/{BRANCH}", stil=True)
            if r.returncode == 0:
                break
            if poging == POGINGEN or not re.search(r"rejected|fetch first|non-fast-forward", r.stderr):
                sys.exit(f"Pushen naar {BRANCH} mislukte: {r.stderr.strip()[:400]}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    regels = []
    for doelpad, _, bijschrift in bestanden:
        regels.append(f"![{bijschrift}](https://raw.githubusercontent.com/{repo}/{commit}/{doelpad})")
        regels.append(f"*{bijschrift}*")
        regels.append("")
    print("\n".join(regels).rstrip())


if __name__ == "__main__":
    main()
