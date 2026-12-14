# Conversor do HTML de um card do Azure DevOps para Markdown limpo, so' stdlib.
# Entrada: JSON do MCP azure-devops (wit_work_item get, campo System.Description),
# inclusive o arquivo que o harness grava quando a resposta e' grande.
# Uso: python -I azure-html2md.py <json-do-mcp> <saida.md>
# Conferir depois que nenhuma palavra do texto original sumiu (contagem por palavra).
import json, re, sys
from html.parser import HTMLParser

class Conv(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out=[]; self.buf=[]; self.lists=[]; self.table=None; self.cell=None; self.bold=0
    def flush(self, sep='\n\n'):
        txt=re.sub(r'\s+',' ',''.join(self.buf)).strip()
        txt=re.sub(r'\*\*\s*\*\*','',txt).strip()
        self.buf=[]
        if txt:
            if self.cell is not None: self.cell.append(txt); return
            if self.lists:
                kind,n=self.lists[-1]
                if kind=='ol': self.lists[-1]=(kind,n+1); mark=f'{n+1}.'
                else: mark='-'
                self.out.append('  '*(len(self.lists)-1)+f'{mark} {txt}\n')
            else: self.out.append(txt+sep)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag in('p','div','br','h1','h2','h3','h4','h5','h6'):
            if tag=='br' and self.cell is not None: self.buf.append(' '); return
            if tag=='br': self.buf.append('\n'); return
            self.flush()
            if tag.startswith('h') and len(tag)==2: self.buf.append('#'*min(6,int(tag[1])+2)+' ')
        elif tag in('b','strong'): self.buf.append(' **'); self.bold+=1
        elif tag in('i','em'): self.buf.append('_')
        elif tag in('ul','ol'): self.flush(); self.lists.append((tag,0))
        elif tag=='li': self.flush()
        elif tag=='table': self.flush(); self.table=[]
        elif tag=='tr' and self.table is not None: self.table.append([])
        elif tag in('td','th') and self.table is not None: self.flush(); self.cell=[]
        elif tag=='img': self.buf.append(f" ![imagem]({a.get('src','')}) ")
        elif tag=='a': self.href=a.get('href')
    def handle_endtag(self,tag):
        if tag in('b','strong'): self.buf.append('** '); self.bold-=1
        elif tag in('i','em'): self.buf.append('_')
        elif tag in('p','div','h1','h2','h3','h4','h5','h6','li'): self.flush('\n\n' if not self.lists else '\n')
        elif tag in('ul','ol'): self.flush(); self.lists.pop(); 
        elif tag in('td','th') and self.cell is not None:
            self.flush(); self.table[-1].append(' '.join(self.cell).replace('|','\\|')); self.cell=None
        elif tag=='table' and self.table is not None:
            rows=[r for r in self.table if any(c.strip() for c in r)]; self.table=None
            if rows:
                w=max(len(r) for r in rows); rows=[r+['']*(w-len(r)) for r in rows]
                md=['| '+' | '.join(rows[0])+' |','|'+'---|'*w]+['| '+' | '.join(r)+' |' for r in rows[1:]]
                self.out.append('\n'.join(md)+'\n\n')
    def handle_data(self,data): self.buf.append(data)

t=open(sys.argv[1],encoding='utf-8').read()
d,_=json.JSONDecoder().raw_decode(t[t.find('{'):])
c=Conv(); c.feed(d['fields']['System.Description']); c.flush()
md=''.join(c.out)
md=re.sub(r'\*\* +\*\*','',md); md=re.sub(r'\*\*\s+([^*\n]+?)\s+\*\*',r'**\1**',md)
md=re.sub(r'\*\*\s*(!\[imagem\]\([^)]*\))\s*\*\*',r'\1',md)
md=re.sub(r'\*\*\s*(!\[imagem\]\([^)]*\))\s*([^*\n]+)\*\*',r'\1\n\n**\2**',md)
md=re.sub(r'\*\*([^*\n]{2,60})\*\*(?=[^\s*|])',r'**\1**\n\n',md)
md=re.sub(r'(?<=[.;:!?)])\*\*([^*\n]{2,60})\*\*',r'\n\n**\1**',md)
md=re.sub(r'(?m)^((?:\s*[-*]|\s*\d+\.) .*)\n(?![ \t]*(?:[-*]|\d+\.) |\n)',r'\1\n\n',md)
md=re.sub(r'\n{3,}','\n\n',md).strip()+'\n'
open(sys.argv[2],'w',encoding='utf-8').write(md)
