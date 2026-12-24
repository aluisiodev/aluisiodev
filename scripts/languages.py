"""Draws assets/languages.svg: the languages used most in the repositories below.

The numbers are bytes of code, as counted by GitHub. The "Update languages" workflow runs this every hour.
New project: add the repository to PUBLIC. No dependencies: python scripts/languages.py
"""
import json
import os
import re
import urllib.request
from html import escape

OWNER = 'aluisiodev'
PUBLIC = ['service-desk-assist', 'pocket-npc', 'lume-playtest', 'First-Game-Project']
# The workflow cannot read private repositories, so their numbers are typed in by hand.
# To update: gh api repos/aluisiodev/doce-e-afeto/languages
PRIVATE = {'doce-e-afeto': {'TypeScript': 671934, 'CSS': 4097, 'HTML': 1362, 'JavaScript': 851}}
SHOWN = 5  # the rest becomes "Other"

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')


def languages(repository):
    request = urllib.request.Request(f'https://api.github.com/repos/{OWNER}/{repository}/languages')
    if os.environ.get('GITHUB_TOKEN'):
        request.add_header('Authorization', 'Bearer ' + os.environ['GITHUB_TOKEN'])
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def text(color, x, y, size, content, more=''):
    return f'<text class="{color}" x="{x}" y="{y}" font-size="{size}" {more}>{escape(content, quote=False)}</text>'


def draw(totals):
    everything = sum(totals.values())
    ranking = sorted(totals.items(), key=lambda item: -item[1])
    rows = ranking[:SHOWN]
    if ranking[SHOWN:]:
        rows.append(('Other', sum(size for _, size in ranking[SHOWN:])))

    # The colors come from another image, so every card changes together.
    with open(os.path.join(ASSETS, 'stack.svg'), encoding='utf8') as file:
        style = re.search(r'<style>.*?</style>', file.read(), re.S)[0]

    left, width, top, step = 190, 860, 156, 36
    height = top + step * len(rows) + 34
    body = [
        f'<rect class="c0 c2s" x="0.5" y="0.5" width="1199" height="{height - 1}" rx="6" /><path class="c2s" d="M1 30h1198" />',
        '<circle class="c3" cx="16" cy="15" r="4" /><circle class="c5" cx="30" cy="15" r="4" /><circle class="c5" cx="44" cy="15" r="4" />',
        text('c5', 60, 20, 12, 'languages.json'),
        text('c7', 30, 76, 30, '> Most used languages', 'font-weight="bold"'),
        text('c4', 30, 106, 15, 'share of the code in my own repositories on this page · updated every hour'),
    ]
    for i, (name, size) in enumerate(rows):
        y = top + step * i
        share = round(100 * size / everything, 1)  # rounded first, so the image only changes when a number does
        bar = max(3, width * share / 100)
        body += [
            text('c6', 30, y, 16, name),
            f'<rect class="c2" x="{left}" y="{y - 12}" width="{width}" height="14" rx="4" />',
            f'<rect class="{"c5" if name == "Other" else "c3"}" x="{left}" y="{y - 12}" width="{bar:.1f}" height="14" rx="{min(4, bar / 2):.1f}" />',
            text('c7', 1170, y, 16, f'{share:.1f}%', 'font-weight="bold" text-anchor="end"'),
        ]
    body.append(text('c5', 30, height - 28, 14, 'source: GitHub, bytes of code per language'))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" font-family="'Courier New', Courier, 'Liberation Mono', monospace">
<!-- Made by scripts/languages.py: change it there, not here. -->
<title>Most used languages</title>
{style}
{chr(10).join(body)}
</svg>
'''


def main():
    totals = {}
    for counted in [languages(name) for name in PUBLIC] + list(PRIVATE.values()):
        for name, size in counted.items():
            totals[name] = totals.get(name, 0) + size
    image = draw(totals)
    with open(os.path.join(ASSETS, 'languages.svg'), 'w', encoding='utf8', newline='\n') as file:
        file.write(image)


if __name__ == '__main__':
    main()
