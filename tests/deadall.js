// like deadfn.js, but the graph also has variables declared outside functions (const/let/var), so tables and images
// that only the 2D drawing read are found too. A declaration is one node; the code in its initializer belongs to it.
const fs=require('fs'),acorn=require('acorn'),walk=require('acorn-walk');
const html=fs.readFileSync(process.argv[2],'utf8');
const open=html.indexOf('<script>')+8, close=html.indexOf('</script>',open);
const src=html.slice(open,close);
const cut=JSON.parse(process.argv[3]||'[]');const keep=new Set(JSON.parse(process.argv[4]||'[]'));
const ast=acorn.parse(src,{ecmaVersion:'latest',sourceType:'script'});
const nodes=[];   // {name,s,e,kind,declS,declE,nDecl}
walk.ancestor(ast,{
 FunctionDeclaration(n,st){if(n.id)nodes.push({name:n.id.name,s:n.start,e:n.end,kind:'fn',inFn:st.slice(0,-1).some(a=>/Function/.test(a.type))});},
 VariableDeclarator(n,st){const fn=st.slice(0,-1).some(a=>/Function/.test(a.type));if(fn||n.id.type!=='Identifier')return;const d=st[st.length-2];
  nodes.push({name:n.id.name,s:n.start,e:n.end,kind:'var',init:n.init?n.init.type:null,declS:d.start,declE:d.end,nDecl:d.declarations.length,inFn:false});}
});
const byName={};for(const x of nodes)(byName[x.name]=byName[x.name]||[]).push(x);
const names=new Set(Object.keys(byName));
const sorted=nodes.slice().sort((a,b)=>a.s-b.s);
const inCut=p=>cut.some(([a,b])=>p>=a&&p<b);
function owner(p){let best=null;for(const f of sorted){if(f.s>p)break;if(p<f.e&&(!best||f.e-f.s<best.e-best.s))best=f;}return best?best.name:'ROOT';}
const edges={};const add=(o,w)=>(edges[o]=edges[o]||new Set()).add(w);
const declIds=new Set();walk.full(ast,n=>{if(n.type==='FunctionDeclaration'&&n.id)declIds.add(n.id.start);if(n.type==='VariableDeclarator'&&n.id.type==='Identifier')declIds.add(n.id.start);});
walk.full(ast,n=>{
 if(n.type==='Identifier'&&names.has(n.name)&&!declIds.has(n.start)&&!inCut(n.start))add(owner(n.start),n.name);
 if(((n.type==='Literal'&&typeof n.value==='string')||n.type==='TemplateElement')&&!inCut(n.start)){const v=n.type==='Literal'?n.value:n.value.raw;for(const m of v.matchAll(/[A-Za-z_$][\w$]*/g))if(names.has(m[0]))add('ROOT',m[0]);}
});
// property-name uses (obj.NAME) are parsed as Identifier too in acorn's MemberExpression.property: drop those
// (they don't refer to the variable). acorn-walk full visits them; recompute without non-computed member props:
for(const k in edges)edges[k]=new Set();
walk.fullAncestor(ast,(n,_s,st)=>{
 if(n.type==='Identifier'&&names.has(n.name)&&!declIds.has(n.start)&&!inCut(n.start)){const p=st[st.length-2];
  if(p&&p.type==='MemberExpression'&&p.property===n&&!p.computed)return;
  if(p&&p.type==='Property'&&p.key===n&&!p.computed&&!p.shorthand)return;
  add(owner(n.start),n.name);}
 if(((n.type==='Literal'&&typeof n.value==='string')||n.type==='TemplateElement')&&!inCut(n.start)){const v=n.type==='Literal'?n.value:n.value.raw;for(const m of v.matchAll(/[A-Za-z_$][\w$]*/g))if(names.has(m[0]))add('ROOT',m[0]);}
});
const outside=html.slice(0,open)+html.slice(close);for(const m of outside.matchAll(/[A-Za-z_$][\w$]*/g))if(names.has(m[0]))add('ROOT',m[0]);
for(const k of keep)add('ROOT',k);
const live=new Set(),q=['ROOT'];while(q.length){const o=q.pop();for(const w of edges[o]||[])if(!live.has(w)){live.add(w);q.push(w);}}
const dead=nodes.filter(x=>!live.has(x.name)&&!x.inFn);
console.log(JSON.stringify({open,dead}));
