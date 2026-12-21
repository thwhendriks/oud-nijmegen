"""Zet de status van een issue op het projectbord van het gebouw.

Gebruik:
    python3 scripts/issue_status.py <issuenummer> <status>

Status (Nederlands of zoals op het bord):
    todo / te doen        nog niet begonnen, of teruggegeven
    bezig / in progress   je werkt eraan
    review / review nodig het werk is af en de pull request staat open
    klaar / done          alleen de beoordelaar (of GitHub bij het sluiten)

Werkt met `gh`, en de sleutel van `gh` moet het recht `project` hebben
(`gh auth refresh -s project`). Zonder dat recht: zet de status als opmerking in het issue.
Het script zet de status op elk projectbord waar het issue op staat.
"""
import json
import subprocess
import sys

NAMEN = {
    "todo": "Todo", "te doen": "Todo",
    "bezig": "In Progress", "in progress": "In Progress",
    "review": "Review nodig", "review nodig": "Review nodig",
    "klaar": "Done", "done": "Done",
}

VRAAG = """
query($owner: String!, $repo: String!, $n: Int!) {
  repository(owner: $owner, name: $repo) {
    issue(number: $n) {
      title
      projectItems(first: 20) {
        nodes {
          id
          project {
            id
            title
            field(name: "Status") { ... on ProjectV2SingleSelectField { id options { id name } } }
          }
          fieldValueByName(name: "Status") { ... on ProjectV2ItemFieldSingleSelectValue { name } }
        }
      }
    }
  }
}"""

ZET = """
mutation($project: ID!, $item: ID!, $field: ID!, $optie: String!) {
  updateProjectV2ItemFieldValue(input: {projectId: $project, itemId: $item, fieldId: $field,
                                        value: {singleSelectOptionId: $optie}}) { projectV2Item { id } }
}"""


def gh(*args):
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if r.returncode:
        fout = r.stderr.strip()
        if "project" in fout and ("scope" in fout or "permission" in fout.lower()):
            sys.exit("Je gh-sleutel mist het recht 'project' (gh auth refresh -s project). "
                     "Zet de status dan als opmerking in het issue, bijvoorbeeld: Status: Review nodig.")
        sys.exit(f"gh gaf een fout: {fout[:300]}")
    return r.stdout


def main():
    if len(sys.argv) != 3 or not sys.argv[1].lstrip("#").isdigit():
        sys.exit(__doc__)
    n = int(sys.argv[1].lstrip("#"))
    gewenst = NAMEN.get(sys.argv[2].strip().lower())
    if not gewenst:
        sys.exit(f"Onbekende status '{sys.argv[2]}'. Kies uit: todo, bezig, review, klaar.")
    repo = json.loads(gh("repo", "view", "--json", "owner,name"))
    data = json.loads(gh("api", "graphql", "-f", f"query={VRAAG}", "-F", f"owner={repo['owner']['login']}",
                         "-F", f"repo={repo['name']}", "-F", f"n={n}"))
    issue = data["data"]["repository"]["issue"]
    items = issue["projectItems"]["nodes"]
    if not items:
        sys.exit(f"#{n} staat op geen projectbord. Zet de status als opmerking in het issue.")
    for item in items:
        p = item["project"]
        veld = p.get("field")
        optie = next((o for o in (veld or {}).get("options", []) if o["name"] == gewenst), None)
        if not optie:
            print(f"- {p['title']}: geen status '{gewenst}' op dit bord, overgeslagen")
            continue
        oud = (item.get("fieldValueByName") or {}).get("name", "-")
        gh("api", "graphql", "-f", f"query={ZET}", "-F", f"project={p['id']}", "-F", f"item={item['id']}",
           "-F", f"field={veld['id']}", "-F", f"optie={optie['id']}")
        print(f"#{n} {issue['title']}: {oud} -> {gewenst} ({p['title']})")


if __name__ == "__main__":
    main()
