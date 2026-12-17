"""Walking closes the dialogue box (17 Dec 2026, Cam: "if a dialogue box is open and a player clicks to move, close the
dialogue box. Not in the tutorial, players are not able to move on their own until the tutorial is complete").
Page (3d-test/template.html): a ground click and the menu's Walk here post marlowe3dWalked.
Game (index.html): marlowe3dWalked and a minimap walk close the dialogue (dlgClose) unless the tutorial or a cutscene is on
(k3dWalked). Run from the repo root, then python3 3d-test/build.py."""
def rep(path, pairs):
    s = open(path, encoding='utf-8').read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:80], s.count(a)); s = s.replace(a, b)
    open(path, 'w', encoding='utf-8').write(s)
rep('3d-test/template.html', [
 ("  if(ground){player.target=null;const tx=Math.floor(ground.x/S),ty=Math.floor(ground.z/S);walkTo(tx,ty,CAL2&&tx===22&&ty===34?1:gfl);}}",
  "  if(ground){player.target=null;const tx=Math.floor(ground.x/S),ty=Math.floor(ground.z/S);walkTo(tx,ty,CAL2&&tx===22&&ty===34?1:gfl);skPost({marlowe3dWalked:1});}}   /* p39: the game closes an open dialogue */"),
 ("opts.push(['Walk here','','',()=>{player.target=null;",
  "opts.push(['Walk here','','',()=>{player.target=null;skPost({marlowe3dWalked:1});"),
])
rep('index.html', [
 ("if(d.marlowe3dStop)k3dStop();", "if(d.marlowe3dStop)k3dStop();if(d.marlowe3dWalked)k3dWalked();"),
 ("function dlgClose(){if(dlg){dlg=null;dlgEl.classList.remove('open','opt');}}",
  "function dlgClose(){if(dlg){dlg=null;dlgEl.classList.remove('open','opt');}}\n"
  "/* p39 (Cam, 17 Dec 2026): a walk you click closes an open dialogue, except in the tutorial (Ray's tour moves you itself) and cutscenes */\n"
  "function k3dWalked(){if(dlg&&!tutActive&&!cine)dlgClose();}"),
 ("const f3=document.querySelector('#k3dw iframe');if(f3&&f3.contentWindow){try{f3.contentWindow.postMessage({marlowe3dWalk:",
  "k3dWalked();const f3=document.querySelector('#k3dw iframe');if(f3&&f3.contentWindow){try{f3.contentWindow.postMessage({marlowe3dWalk:"),
])
print('p39 ok')
