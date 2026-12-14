"""Gera página de área por cidade (divórcio / inventário) a partir da página de Boituva.
Regras do Dr. Oscar (14/12/2026): nada de sede em Boituva, nada de atendimento presencial,
foco no atendimento online. Página nasce com noindex até a validação dele.
Uso: python3 gen_city.py <area: divorcio|inventario> <Cidade> <slug-cidade> <Comarca> [index]
"""
import re, sys, urllib.parse

AREA = {
    'divorcio': dict(src='div-boituva.html', slug='advogado-divorcio', nome='Divórcio', wa='Div%C3%B3rcio',
                     comarca='Os divórcios judiciais de moradores de {C} tramitam, em regra, na Comarca de {K}. '
                             'O divórcio em cartório pode ser feito em qualquer tabelionato de notas, quando a lei permite essa via.'),
    'inventario': dict(src='inv-boituva.html', slug='advogado-inventario', nome='Inventário', wa='Invent%C3%A1rio',
                       comarca='Os inventários judiciais de moradores de {C} tramitam, em regra, na Comarca de {K}. '
                               'O inventário em cartório pode ser feito em qualquer tabelionato de notas, quando a lei permite essa via.'),
    'familia': dict(src='fam-boituva.html', slug='advogado-familia', comarca=None),
    'criminal': dict(src='crim-boituva.html', slug='advogado-criminal', comarca=None),
    'imobiliario': dict(src='imob-boituva.html', slug='advogado-imobiliario', comarca=None),
    'previdenciario': dict(src='prev-boituva.html', slug='advogado-previdenciario', comarca=None),
    'bancario': dict(src='banc-boituva.html', slug='advogado-bancario', comarca=None),
    'saude': dict(src='saude-boituva.html', slug='advogado-direito-medico-saude', comarca=None),
}


def sub1(c, old, new, count=1):
    n = c.count(old)
    assert n == count, f'esperado {count}x, achei {n}x: {old[:70]}'
    return c.replace(old, new)


def gen(area, C, cslug, K, index=False):
    a = AREA[area]
    c = open(a['src'], encoding='utf-8').read()
    Cenc = urllib.parse.quote(C)
    page = f"{a['slug']}-{cslug}"

    # 1) Seções que falam da sede / presencial: saem
    for sid in ['onde-atendemos-titulo', 'servicos-titulo', 'mapa-cidade-titulo']:
        c, n = re.subn(r'<section[^>]*aria-labelledby="' + sid + r'"[\s\S]*?</section>\s*', '', c, count=1)
        assert n == 1, sid
    # mapa da cidade (sem sede), igual às páginas de cidade
    mapa = (f'<section class="lp-sec lp-sec--white" id="mapa-cidade" aria-labelledby="mapa-cidade-titulo">\n  <div class="container">\n'
            f'    <header class="lp-head lp-head--center" data-reveal="">\n      <h2 class="lp-h2" id="mapa-cidade-titulo">{C} <span class="grad">no mapa.</span></h2>\n    </header>\n'
            f'    <iframe src="https://www.google.com/maps?q={urllib.parse.quote(C + ", SP")}&amp;z=13&amp;output=embed" title="Mapa de {C}, SP" width="1200" height="440" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen style="display:block;width:100%;height:clamp(280px,42vw,440px);border:0;border-radius:12px;margin-top:28px;background:#EDEDED"></iframe>\n'
            '  </div>\n</section>\n')
    c = sub1(c, '</main>', mapa + '</main>')

    # 2) Textos do topo e da apresentação (foco online)
    c = sub1(c, 'Atendimento Presencial ou Online</p>', 'Atendimento online para todo o Brasil</p>')
    c = re.sub(r'Tenha a segurança de ser atendido pelo <strong>escritório de advocacia mais bem avaliado</strong> de Boituva no Google\.',
               'Tenha a segurança de ser atendido por um escritório com <strong>nota 5,0 no Google</strong> e mais de 180 avaliações de clientes.', c)
    assert 'mais bem avaliado' not in c
    # caixa do hospital -> caixa do atendimento online
    c = sub1(c, '<span>Estamos localizados ao lado do hospital São Luís</span>',
             f'<span>Atendimento online para clientes de {C}: conversa pelo WhatsApp, reunião por vídeo e documentos assinados digitalmente.</span>')
    c = sub1(c, '<span>Agende seu atendimento aqui</span>', '<span>Falar com a equipe pelo WhatsApp</span>')
    # frase da comarca no fim do texto de apresentação
    intro_end = re.search(r'(<div class="prose reg-int[^>]*>[\s\S]*?)(</div>)', c)
    assert intro_end
    if a['comarca']:
      txt = a['comarca'].format(C=C, K=K)
      if K in ('', '-'):
          txt = txt.replace(f'na Comarca de {K}', f'no fórum da comarca que atende {C}')
      frase = '<p>' + txt + '</p>'
      c = c[:intro_end.end(1)] + frase + c[intro_end.end(1):]
    c = sub1(c, ', inclusive presencialmente no escritório.', ', por reunião online.')
    c = sub1(c, '<p class="lp-lead">Sede em Boituva/SP, com recepção e salas de reunião. <a class="text-link" href="/escritorio/">Conheça o escritório</a>. A equipe aparece nas fotos abaixo.</p>',
             '<p class="lp-lead">A equipe que atende você pela internet. <a class="text-link" href="/escritorio/">Conheça o escritório</a>.</p>')
    # legendas das fotos: sem endereço e sem presencial
    c = re.sub(r'<span class="lp-tile__title">Recepção em Boituva/SP</span><span class="lp-tile__text">[^<]*</span>',
               '<span class="lp-tile__title">O escritório</span><span class="lp-tile__text">Estrutura da equipe jurídica</span>', c)
    c = re.sub(r'data-title="Recepção em Boituva/SP" data-caption="[^"]*"', 'data-title="O escritório" data-caption="Estrutura da equipe jurídica"', c)
    c = c.replace('data-caption="Atendimento presencial ou online"', 'data-caption="Reuniões online com horário combinado"')
    c = c.replace('<span class="lp-tile__text">Atendimento presencial ou online</span>', '<span class="lp-tile__text">Reuniões online com horário combinado</span>')
    c = c.replace('alt="Equipe da Vieira &amp; Marques reunida na sede, em Boituva"', 'alt="Equipe da Vieira &amp; Marques reunida"')
    c = c.replace('alt="Mesa de recepção do escritório, na sede em Boituva"', 'alt="Mesa de recepção do escritório"')
    c = c.replace('alt="Poltrona de couro, planta e porta-retrato no escritório, em Boituva"', 'alt="Poltrona de couro, planta e porta-retrato no escritório"')
    c = c.replace('alt="Equipe do escritório Vieira &amp; Marques em Boituva"', 'alt="Equipe do escritório Vieira &amp; Marques"')
    c = re.sub(r'<strong>Atendimento presencial em Boituva</strong>[^<]*',
               '<strong>Atendimento 100% online</strong>do primeiro contato à assinatura dos documentos, sem precisar se deslocar.', c)

    c = c.replace('Sede na cidade', 'Atendimento online')
    assert 'Sede na cidade' not in c

    # 3) Faixa do topo igual às páginas de cidade
    c = c.replace('Presencial em Boituva e Sorocaba · online em São Paulo e todo o Brasil', 'Atendimento em São Paulo e em todo o Brasil')
    c = c.replace('<span class="topbar__note-short">Boituva, Sorocaba e online</span>', '<span class="topbar__note-short">São Paulo e todo o Brasil</span>')

    # 4) WhatsApp
    c = re.sub(r'(Vim%20pela%20p%C3%A1gina%20do%20site%20de%20[^"&]*?)%20em%20Boituva', lambda m: m.group(1) + '%20em%20' + Cenc, c)
    c = c.replace('Vim%20pela%20p%C3%A1gina%20de%20Boituva%20no%20site', f'Vim%20pela%20p%C3%A1gina%20de%20{Cenc}%20no%20site')

    # 5) URLs, breadcrumb e dados do Google
    c = c.replace(f"/{a['slug']}-boituva/", f'/{page}/')
    c = c.replace('<li><a href="/advogado-boituva/">Advogado em Boituva</a></li>', f'<li><a href="/advogado-{cslug}/">Advogado em {C}</a></li>')
    c = c.replace('"name":"Advogado em Boituva","item":"https://vieiraemarquesadvogados.com/advogado-boituva/"',
                  f'"name":"Advogado em {C}","item":"https://vieiraemarquesadvogados.com/advogado-{cslug}/"')
    c = c.replace('data-city-page="Boituva"', f'data-city-page="{C}"')
    c = c.replace('"areaServed":[{"@type":"City","name":"Boituva"', f'"areaServed":[{{"@type":"City","name":"{C}"')
    c = c.replace('"areaServed":["Boituva","Sorocaba","São Paulo","Brasil"]', f'"areaServed":["{C}","São Paulo","Brasil"]')
    c = c.replace('content="Fachada do escritório Vieira &amp; Marques em Boituva"', 'content="Escritório Vieira &amp; Marques Advogados"')

    # 6) Troca do nome da cidade no conteúdo (o que sobrou de "Boituva" fora de
    #    imagens, endereço da organização, menu/rodapé gerais e bio do Dr. Oscar)
    keep = ['addressLocality":"Boituva"', 'OAB de Boituva', 'Sede em Boituva/SP</span>', 'A sede em Boituva por dentro',
            'Presencial em Boituva e Sorocaba, online em SP', '<br>Boituva/SP</span>', '— Boituva/SP</p>']
    ph = {k: f'@@K{i}@@' for i, k in enumerate(keep)}
    for k, v in ph.items():
        c = c.replace(k, v)
    # não mexer em nomes de arquivo (…-boituva-…)
    c = re.sub(r'(?<![-/\w])Boituva(?![-\w])', C, c)
    for k, v in ph.items():
        c = c.replace(v, k)

    # 7) Indexação: nasce fora do Google até a validação
    if not index:
        c = sub1(c, '<meta name="robots" content="index, follow, max-image-preview:large">', '<meta name="robots" content="noindex, follow">')
    return page, c


def audit(c, C):
    head = c[:c.find('<body')]
    assert not __import__('re').search(r'sede na cidade|presencia', head, __import__('re').I), 'cabeçalho com sede/presencial'
    m = c[c.find('<main'):c.find('</main>')]
    m = re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>', '', m)
    vis = re.sub(r'<[^>]+>', ' ', m)
    hits = sorted(set(x.lower() for x in re.findall(r'Boituva|\bsede\b|presencia\w*|deslocamento|hospital|Labronici', vis, re.I)))
    return hits


if __name__ == '__main__':
    area, C, cslug, K = sys.argv[1:5]
    page, c = gen(area, C, cslug, K, index=len(sys.argv) > 5)
    import os
    os.makedirs(f'out/{page}', exist_ok=True)
    open(f'out/{page}/index.html', 'w', encoding='utf-8').write(c)
    print(page, len(c), 'sobras no <main>:', audit(c, C))
