const fs=require('fs');const parser=require(require('path').resolve(__dirname,'../../../dl-explorer/node_modules/@babel/parser'));
const H=require('path').resolve(__dirname,'../..')+'/';
const F={R1:['00_ruta-aprendizaje-modulo-1.html','glossary'],R2:['020_ruta-aprendizaje-modulo-2.html','glossary'],R3:['030_ruta-aprendizaje-modulo-3.html','glossary'],M1:['01_Modulo_1_Fundamentos_Deep_Learning.html','GLOSARIO'],M2:['02_Modulo_2_Arquitecturas_Deep_Learning.html','GLOSARIO_M2'],M3:['03_Modulo_3_Implementacion_Deep_Learning.html','GLOSARIO_M3']};
function txt(n){ // nodo → texto markdown (cursiva con *)
  if(!n) return '';
  switch(n.type){
    case 'StringLiteral': return n.value;
    case 'TemplateLiteral': return n.quasis.map(q=>q.value.cooked).join('');
    case 'JSXText': return n.value.replace(/\s*\n\s*/g,' ');
    case 'JSXExpressionContainer': return txt(n.expression);
    case 'JSXFragment': return n.children.map(txt).join('');
    case 'JSXElement': {const nm=n.openingElement.name.name; const inner=n.children.map(txt).join(''); return (nm==='em'||nm==='i')?'*'+inner+'*':(nm==='strong'?'**'+inner+'**':inner);}
    case 'CallExpression': return n.arguments.map(txt).join(''); // conCursivas('…') u otros
    case 'TaggedTemplateExpression': return txt(n.quasi);
    default: return '['+n.type+']';
  }
}
const out={};
for(const [m,[f,name]] of Object.entries(F)){
  const src=fs.readFileSync(H+f,'utf8');
  const blocks=[...src.matchAll(/<script type="text\/babel"[^>]*>([\s\S]*?)<\/script>/g)];
  for(const b of blocks){ if(!b[1].includes('const '+name+' = [')) continue;
    const ast=parser.parse(b[1],{sourceType:'script',plugins:['jsx'],errorRecovery:true});
    const walk=(node)=>{ if(!node||typeof node!=='object') return; if(node.type==='VariableDeclarator'&&node.id.name===name){ out[m]=node.init.elements.map(e=>e.type==='ArrayExpression'?e.elements.map(txt):['t','d'].map(k=>txt((e.properties.find(p=>(p.key.name||p.key.value)===k)||{}).value))); return;} for(const k in node){ if(k==='loc'||k==='start'||k==='end') continue; const v=node[k]; if(Array.isArray(v)) v.forEach(walk); else if(v&&typeof v.type==='string') walk(v);} };
    walk(ast.program);
  }
}
fs.writeFileSync(process.argv[2],JSON.stringify(out,null,1));
for(const m in out) console.log(m,out[m].length, out[m].filter(x=>x.join('').includes('[')).length);
