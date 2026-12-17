"""p49 (17 Dec 2026, Cam): "add it to .202, no one has played the game since we added the patch notes without it.
make sure to include this in the updated patch notes". The evidence change (p48) joins 0.202: one note added to the
0.202 PATCHES entry (and patch_notes_0.202_draft.md). BUILD stays 0.202."""
P='index.html'
h=open(P,encoding='utf-8').read()
a="  'Clicking somewhere to walk now closes the conversation you are in.',\n  '## Settings',"
b="  'Clicking somewhere to walk now closes the conversation you are in.',\n  '## Nerve',\n  'Getting rid of evidence now carries on by itself until you have none left, instead of one piece at a time.',\n  '## Settings',"
assert h.count(a)==1;h=h.replace(a,b);open(P,'w',encoding='utf-8').write(h)
D='patch_notes_0.202_draft.md'
d=open(D,encoding='utf-8').read()
a="- Clicking somewhere to walk now closes the conversation you are in.\n\n## Settings"
b="- Clicking somewhere to walk now closes the conversation you are in.\n\n## Nerve\n- Getting rid of evidence now carries on by itself until you have none left, instead of one piece at a time.\n\n## Settings"
assert d.count(a)==1;d=d.replace(a,b);open(D,'w',encoding='utf-8').write(d);print('p49 ok')
