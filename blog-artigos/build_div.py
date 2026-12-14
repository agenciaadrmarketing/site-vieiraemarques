import json,html,re
A=json.load(open('arts.json'))
D={a['n']:a for a in A if a['lote']=='divorcio'}
BLOG='https://blog.vieiraemarquesadvogados.com/'
EXIST={4:'divorcio-em-cartorio-como-funciona-e-quando-e-possivel-optar-por-esse-caminho',6:'divorcio-litigioso-passo-a-passo',7:'divorcio-sem-filhos-como-fazer',8:'divorcio-com-filhos-o-que-voce-precisa-saber',9:'partilha-de-bens-no-divorcio-regimes',12:'divorcio-online-como-funciona',13:'uniao-estavel-o-que-e-diferencas-casamento',14:'quanto-tempo-demora-um-divorcio'}
NEW=[3,1,5,2,10,11,15]
DATES=['2026-12-15T08:30:00','2026-12-16T08:30:00','2026-12-17T08:30:00','2026-12-18T08:30:00','2026-12-21T08:30:00','2026-12-22T08:30:00','2026-12-23T08:30:00']
MEDIA=[2691,2692,2693,2694,2691,2692,2693]
def slug(a): return (a['seo'].get('Slug sugerido') or a['seo'].get('URL sugerida')).strip('/ ')
title2n={a['title'].strip():n for n,a in D.items()}
def url_for(t):
    t=t.strip()
    n=title2n.get(t) or next((k for k,v in title2n.items() if v and k.startswith(t[:60])),None)
    n=title2n.get(t, n if isinstance(n,int) else title2n.get(n))
    if n is None: return None
    if n in EXIST: return BLOG+EXIST[n]+'/'
    return BLOG+slug(D[n])+'/'
def esc(s): return html.escape(s,quote=False)
def para(x): return f'<!-- wp:paragraph -->\n<p>{x}</p>\n<!-- /wp:paragraph -->\n\n'
def build(a):
    out=''; ul=[]
    def flush():
        nonlocal out,ul
        if ul:
            out+='<!-- wp:list -->\n<ul class="wp-block-list">'+''.join(f'<!-- wp:list-item -->\n<li>{esc(i)}</li>\n<!-- /wp:list-item -->' for i in ul)+'</ul>\n<!-- /wp:list -->\n\n'; ul=[]
    for st,t in a['blocks']:
        if st=='List Bullet': ul.append(t); continue
        flush()
        if st=='Heading 2': out+=f'<!-- wp:heading -->\n<h2 class="wp-block-heading">{esc(t)}</h2>\n<!-- /wp:heading -->\n\n'; continue
        if t.startswith('Leia também:'):
            tt=t.split(':',1)[1].strip(); u=url_for(tt)
            assert u, ('sem link',tt)
            out+=para(f'<strong>Leia também:</strong> <a href="{u}">{esc(tt)}</a>'); continue
        if t.startswith('Vieira & Marques Sociedade de Advogados |'): continue
        out+=para(esc(t))
    flush()
    out+=para('<strong>Veja também:</strong> <a href="https://vieiraemarquesadvogados.com/areas/direito-de-familia/divorcio/">Divórcio: como o escritório atua</a> · <a href="https://vieiraemarquesadvogados.com/advogado-divorcio-boituva/">Advogado de Divórcio em Boituva</a>')
    out+=para('<a href="https://vieiraemarquesadvogados.com/advogados/oscar-moreira-vieira/"><strong>Dr. Oscar Moreira Vieira</strong></a> — OAB/SP 442.118<br>Especialista em Direito de Família e Sucessões | Vieira &amp; Marques Sociedade de Advogados')
    return out
P=[]
for n,dt,m in zip(NEW,DATES,MEDIA):
    a=D[n]; c=build(a)
    for bad in ['gratuit','grátis','SEO •','#artigo','inserir URL']:
        assert bad not in c.lower() or bad=='gratuit' and False, (n,bad)
    P.append({'n':n,'title':a['title'],'slug':slug(a),'date':dt,'content':c,'media':m,'yt':(a['seo'].get('Título SEO') or a['title']),'yd':a['seo']['Meta descrição'],'kw':a['seo'].get('Palavra-chave','')})
json.dump(P,open('onda1.json','w'),ensure_ascii=False)
for p in P: print(p['date'][:10],p['slug'],len(p['content']),'|',p['yd'][:70], '| grat' if 'gratuidade' in p['content'] else '')
