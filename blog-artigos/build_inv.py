import json,html
A=json.load(open('arts.json'))
D={a['n']:a for a in A if a['lote']=='inventario'}
BLOG='https://blog.vieiraemarquesadvogados.com/'
EXIST={2:'quem-paga-itcmd-inventario-sp',4:'nova-regra-cnj-inventario-extrajudicial',6:'quanto-tempo-demora-um-inventario-em-cartorio-e-quem-pode-fazer',11:'prazo-para-abrir-inventario-sp-multa',12:'herdeiros-nao-fizerem-inventario'}
ORDER=[1,13,3,5,10,15,9,7,14]
SLOTS=['2026-12-21T08:30:00','2026-12-21T14:30:00','2026-12-22T08:30:00','2026-12-22T14:30:00','2026-12-23T08:30:00','2026-12-23T14:30:00','2026-12-24T08:30:00','2026-12-24T14:30:00','2026-12-28T08:30:00','2026-12-28T14:30:00']
MEDIA=[2691,2692,2693,2694]*3
def slug(a): return (a['seo'].get('Slug sugerido') or a['seo'].get('URL sugerida')).strip('/ ')
t2n={a['title'].strip():n for n,a in D.items()}
def esc(s): return html.escape(s,quote=False)
def para(x): return f'<!-- wp:paragraph -->\n<p>{x}</p>\n<!-- /wp:paragraph -->\n\n'
def build(a,published):
    out=''; ul=[]; dropped=[]
    def flush():
        nonlocal out,ul
        if ul:
            out+='<!-- wp:list -->\n<ul class="wp-block-list">'+''.join(f'<!-- wp:list-item -->\n<li>{esc(i)}</li>\n<!-- /wp:list-item -->' for i in ul)+'</ul>\n<!-- /wp:list -->\n\n'; ul=[]
    for st,t in a['blocks']:
        if st=='List Bullet': ul.append(t); continue
        flush()
        if st=='Heading 2': out+=f'<!-- wp:heading -->\n<h2 class="wp-block-heading">{esc(t)}</h2>\n<!-- /wp:heading -->\n\n'; continue
        if t.startswith('Leia também:'):
            tt=t.split(':',1)[1].strip()
            n=t2n.get(tt) or next((v for k,v in t2n.items() if k.startswith(tt[:50])),None)
            u=None
            if n in EXIST: u=BLOG+EXIST[n]+'/'
            elif n in published: u=BLOG+slug(D[n])+'/'
            if u: out+=para(f'<strong>Leia também:</strong> <a href="{u}">{esc(tt)}</a>')
            else: dropped.append(tt)
            continue
        if t.startswith('Vieira & Marques Sociedade de Advogados |'): continue
        out+=para(esc(t))
    flush()
    out+=para('<a href="https://vieiraemarquesadvogados.com/advogados/oscar-moreira-vieira/"><strong>Dr. Oscar Moreira Vieira</strong></a> — OAB/SP 442.118<br>Especialista em Direito de Família e Sucessões | Vieira &amp; Marques Sociedade de Advogados')
    return out,dropped
P=[];pub=set()
for n,dt,m in zip(ORDER,SLOTS,MEDIA):
    a=D[n]; c,dr=build(a,pub)
    low=c.lower()
    for bad in ['gratuit','grátis','seo •','#artigo','inserir url','gratuid','r$','%']:
        assert bad not in low,(n,bad)
    P.append({'n':n,'title':a['title'],'slug':slug(a),'date':dt,'content':c,'media':m,'yt':(a['seo'].get('Título SEO') or a['title']),'yd':a['seo']['Meta descrição'],'kw':a['seo'].get('Palavra-chave','')})
    pub.add(n)
    print(dt,n,P[-1]['slug'],len(c),'| sem link:',dr, '| yt',len(P[-1]['yt']),'yd',len(P[-1]['yd']))
json.dump(P,open('onda2_inv.json','w'),ensure_ascii=False)
