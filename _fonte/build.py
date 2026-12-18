#!/usr/bin/env python3
"""
Gerador do site meusprojetos.biblioverse.org

Edite os dados em DATA (categorias, projetos e textos) e rode:
    python3 build.py

Saídas:
  Dentro do repositório (este arquivo em _fonte/): o site é gerado na raiz do repositório.
  Fora do repositório: o site é gerado em dist/.
  preview/  -> versão para a pré-visualização no Claude (não vai para o GitHub)
"""
import html, json, os, shutil
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE_URL = "https://meusprojetos.biblioverse.org"
LAST_UPDATED = date(2026, 12, 12)

# ------------------------------------------------------------------
# TEXTOS DA INTERFACE
# ------------------------------------------------------------------
UI = {
  "pt": {
    "html_lang": "pt-BR", "og_locale": "pt_BR",
    "seo_title": "Julio Cesar Prava · Projetos de design, IA e intercâmbio",
    "seo_desc": "Portfólio de Julio Cesar Prava, designer gráfico brasileiro em Brisbane: projetos de design, IA, intercâmbio, pensamento crítico, ética, livros, curadoria, guias e esportes.",
    "skip": "Pular para os projetos",
    "lang_label": "Idioma",
    "hello": "G'day, eu sou",
    "bio": "Designer gráfico, criador de conteúdo, curador e ativista. Brasileiro em Brisbane, com mais de 14 anos de design e um monte de projetos sobre ética, IA, intercâmbio e boas listas.",
    "socials": "Redes sociais",
    "stats": [("14+", "anos de design"), ("60+", "projetos"), ("24", "bibliotecas")],
    "avatar_alt": "Ilustração de Julio: cabelo preto, bigode, barba castanha e moletom azul",
    "shortcuts": "Atalhos para categorias",
    "filter_label": "Filtrar por categoria",
    "kinds_label": "Filtrar por tipo",
    "empty": "Nenhum projeto encontrado com esses filtros.",
    "search_label": "Buscar projetos",
    "search_ph": "Buscar por nome, assunto ou habilidade",
    "skills_label": "Habilidades usadas",
    "skill_title": "Ver projetos com esta habilidade",
    "kinds": [("all", "Tudo"), ("site", "Sites"), ("blog", "Blogs e redes"), ("livro", "Livros")],
    "all": "Todos",
    "project_one": "projeto", "project_many": "projetos",
    "wip": "Em construção", "writing": "Em escrita",
    "invite_title": "Quer fazer parte?",
    "invite_text": "Muitos desses projetos são colaborativos e estão sempre crescendo. Se você quer sugerir um link, ajudar na curadoria de uma biblioteca, traduzir, revisar ou criar algo junto, me chama.",
    "invite_ig": "Chamar no Instagram",
    "invite_li": "Conectar no LinkedIn",
    "place": "Brisbane, Austrália",
    "updated": "Última atualização",
    "rights": "Todos os direitos reservados.",
    "privacy": "Privacidade",
    "privacy_title": "Política de privacidade",
    "privacy_seo": "Política de privacidade · Julio Cesar Prava",
    "privacy_desc": "Como o site meusprojetos.biblioverse.org trata os seus dados: sem cadastro, sem cookies de rastreamento e sem anúncios.",
    "back": "Voltar para os projetos",
    "months": ["janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"],
    "job": "Designer gráfico",
  },
  "en": {
    "html_lang": "en-AU", "og_locale": "en_AU",
    "seo_title": "Julio Cesar Prava · Design, AI and study abroad projects",
    "seo_desc": "Portfolio of Julio Cesar Prava, a Brazilian graphic designer in Brisbane: design, AI, study abroad, critical thinking, ethics, books, curation, guides and sport.",
    "skip": "Skip to projects",
    "lang_label": "Language",
    "hello": "G'day, I'm",
    "bio": "Graphic designer, content creator, curator and activist. A Brazilian in Brisbane with 14+ years in design and a whole bunch of projects on ethics, AI, study abroad and good lists.",
    "socials": "Social media",
    "stats": [("14+", "years in design"), ("60+", "projects"), ("24", "libraries")],
    "avatar_alt": "Illustration of Julio: black hair, moustache, brown beard and a blue hoodie",
    "shortcuts": "Category shortcuts",
    "filter_label": "Filter by category",
    "kinds_label": "Filter by type",
    "empty": "No projects match these filters.",
    "search_label": "Search projects",
    "search_ph": "Search by name, topic or skill",
    "skills_label": "Skills used",
    "skill_title": "See projects with this skill",
    "kinds": [("all", "Everything"), ("site", "Websites"), ("blog", "Blogs & socials"), ("livro", "Books")],
    "all": "All",
    "project_one": "project", "project_many": "projects",
    "wip": "Under construction", "writing": "Still writing",
    "invite_title": "Want to get involved?",
    "invite_text": "Lots of these projects are collaborative and always growing. If you'd like to suggest a link, help curate a library, translate, proofread or build something together, flick me a message.",
    "invite_ig": "Message me on Instagram",
    "invite_li": "Connect on LinkedIn",
    "place": "Brisbane, Australia",
    "updated": "Last updated",
    "rights": "All rights reserved.",
    "privacy": "Privacy",
    "privacy_title": "Privacy policy",
    "privacy_seo": "Privacy policy · Julio Cesar Prava",
    "privacy_desc": "How meusprojetos.biblioverse.org handles your data: no sign-up, no tracking cookies and no ads.",
    "back": "Back to the projects",
    "months": ["January","February","March","April","May","June","July","August","September","October","November","December"],
    "job": "Graphic designer",
  },
}

SOCIALS = [
  ("Instagram", "https://instagram.com/sencientista"),
  ("LinkedIn", "https://linkedin.com/in/juliocesarprava"),
  ("Behance", "https://behance.net/juliocesarprava"),
]
SAME_AS = [
  "https://instagram.com/sencientista", "https://instagram.com/gdayjulio", "https://www.tiktok.com/@gdayjulio",
  "https://www.youtube.com/@gdayjulio", "https://linkedin.com/in/juliocesarprava",
  "https://behance.net/juliocesarprava", "https://biblioverse.org",
]

# ------------------------------------------------------------------
# CATEGORIAS  (dark=True: texto escuro sobre a cor)
# ------------------------------------------------------------------
CATEGORIES = [
  dict(id="design", color="--c-design",
       pt=("Design", None, "Bibliotecas, blogs e inspiração para quem trabalha com design e arte."),
       en=("Design", None, "Libraries, blogs and inspo for anyone who works in design and art.")),
  dict(id="inter", color="--c-inter",
       pt=("Intercâmbio e Idiomas", "Intercâmbio", "Tudo para quem quer estudar, morar e trabalhar na Austrália, aproveitar Brisbane e entender as duas culturas."),
       en=("Study Abroad & Languages", "Study Abroad", "Everything you need to study, live and work in Australia, make the most of Brisbane and understand both cultures.")),
  dict(id="ia", color="--c-ia",
       pt=("Inteligência Artificial", "IA", "Ferramentas e a história da inteligência artificial."),
       en=("Artificial Intelligence", "AI", "AI tools and the history behind them.")),
  dict(id="pens", color="--c-pens",
       pt=("Pensamento Crítico", None, "Testes, guias, publicações e bibliotecas para pensar melhor, com ética e coerência."),
       en=("Critical Thinking", None, "Quizzes, guides, publications and libraries to help you think more clearly, ethically and consistently.")),
  dict(id="livro", color="--c-livro",
       pt=("Livros", None, "Dois livros publicados e dois a caminho."),
       en=("Books", None, "Two books out, two on the way.")),
  dict(id="cur", color="--c-cur",
       pt=("Curadoria", None, "Hubs e coleções com curadoria humana."),
       en=("Curation", None, "Hand-picked hubs and collections, curated by real people.")),
  dict(id="guia", color="--c-guia",
       pt=("Guias e Diretórios", None, "Diretórios e guias práticos para comer com ética e se proteger no dia a dia."),
       en=("Guides & Directories", None, "Practical directories and guides for eating ethically and staying safe every day.")),
  dict(id="hom", color="--c-hom",
       pt=("Homenagens", None, "Memória e afeto em forma de site."),
       en=("Tributes", None, "Memory and love, in website form.")),
  dict(id="esp", color="--c-esp",
       pt=("Esportes", None, "Rankings, seleções de todos os tempos e o mundo dos esports."),
       en=("Sport", None, "Rankings, all-time line-ups and the world of esports.")),
  dict(id="out", color="--c-out",
       pt=("Outros", None, "Bibliotecas temáticas, música, blogs de estética e projetos que estão nascendo."),
       en=("Other", None, "Themed libraries, music, aesthetics blogs and a few projects still taking shape.")),
  dict(id="dev", color="--c-dev", menu=False,
       pt=("Em desenvolvimento", None, "Projetos prontos ou quase prontos que ainda não foram lançados."),
       en=("In development", None, "Projects that are ready or nearly ready but haven't launched yet.")),
]

# ------------------------------------------------------------------
# PROJETOS
#   status: None (ativo) | "wip" (em construção) | "writing" (em escrita)
#   url: None quando ainda não há link
#   tags: lista de (pt, en)
# ------------------------------------------------------------------
def P(cat, name, url, desc, status=None, tags=()):
    return dict(cat=cat, name=name, url=url, desc=desc, status=status, tags=list(tags))

T = {
  "pub": ("Publicado", "Published"), "altaes": ("Estética alternativa", "Alternative aesthetics"),
  "aes": ("Estética", "Aesthetics"), "code": ("Programação", "Coding"), "music": ("Música", "Music"),
  "data": ("Dados", "Data"), "web3": ("Web3", "Web3"), "games": ("Games", "Gaming"),
  "prod": ("Produtividade", "Productivity"), "career": ("Carreira", "Careers"),
  "esports": ("Esports", "Esports"), "football": ("Futebol", "Football"), "pdf": ("PDF grátis", "Free PDF"),
  "ethics": ("Ética", "Ethics"), "science": ("Ciência", "Science"), "rel": ("Relacionamentos", "Relationships"), "safety": ("Segurança", "Safety"),
}

PROJECTS = [
  # Design
  P("design", ("Biblioteca de Design", "Design Library"), "https://biblioverse.org/design/",
    ("Diretório de sites e ferramentas úteis para designers.", "A directory of handy sites and tools for designers.")),
  P("design", ("Brazuca Design", "Brazuca Design"), "https://brazuca.design.blog",
    ("Blog sobre design gráfico feito por um brasileiro.", "A graphic design blog by a Brazilian designer.")),
  P("design", ("Pôsteres", "Posters"), "https://posteres.tumblr.com",
    ("Inspiração para pôsteres de eventos.", "Inspiration for event posters.")),
  P("design", ("Biblioteca de Fotografia", "Photography Library"), "https://biblioverse.org/photography/",
    ("Recursos, apps e referências para fotografia.", "Resources, apps and references for photography.")),
  P("design", ("Biblioteca de Mídia Impressa", "Print Media Library"), "https://biblioverse.org/print/",
    ("Revistas, jornais, gráficas e o universo do impresso.", "Magazines, newspapers, printers and the world of print.")),
  P("design", ("Biblioteca de Arte", "Art Library"), "https://biblioverse.org/art/",
    ("Conceitos, técnicas, materiais, movimentos, artistas e museus.", "Concepts, techniques, materials, movements, artists and museums.")),

  # IA
  P("ia", ("Biblioteca de IAs", "AI Library"), "https://biblioverse.org/ai/",
    ("As principais ferramentas de inteligência artificial, organizadas por uso.", "The top AI tools, sorted by what they do.")),
  P("ia", ("Timeline da IA", "AI Timeline"), "https://aihistory.biblioverse.org",
    ("Linha do tempo interativa com os marcos da história da IA.", "An interactive timeline of the big milestones in AI history.")),
  P("ia", ("Curated AI", "Curated AI"), "https://curatedai.biblioverse.org",
    ("Catálogo dos melhores projetos feitos com IA e curados por humanos.", "A catalogue of the best AI-assisted projects, curated by humans.")),
  P("ia", ("Website Checkup", "Website Checkup"), "https://github.com/jvlioczar/website-checkup",
    ("Agente para o Claude Code que audita sites antes e depois do lançamento, com um checklist de 97 itens e um relatório priorizado.", "A Claude Code agent that audits websites before and after launch, with a 97-item checklist and a prioritised report.")),

  # Intercâmbio e Idiomas
  P("inter", ("Brasileiros na Austrália", "Brazilians in Australia"), "https://brasileirosnaaustralia.biblioverse.org",
    ("Criadores, agências, apps e guia de chegada para quem vem para a Austrália.", "Creators, agencies, apps and an arrival guide for anyone moving to Australia.")),
  P("inter", ("Austrália Para Todos", "Australia For Everyone"), "https://australiaparatodos.wordpress.com",
    ("Conteúdo sobre a Austrália para o público brasileiro.", "Content about Australia for a Brazilian audience.")),
  P("inter", ("Austrália vs Brasil", "Australia vs Brazil"), None,
    ("Infográfico interativo comparando os dois países com índices oficiais.", "An interactive infographic comparing both countries using official data."), "wip"),
  P("inter", ("G'day Julio", "G'day Julio"), "https://instagram.com/gdayjulio",
    ("Dicas, reflexões e humor sobre estudar, trabalhar e viver na Austrália.", "Tips, reflections and a laugh or two about studying, working and living in Australia.")),
  P("inter", ("Biblioteca de Idiomas", "Language Library"), "https://biblioverse.org/language/",
    ("Apps, canais e métodos para aprender idiomas.", "Apps, channels and methods for learning languages.")),
  P("inter", ("Biblioteca de Viagem", "Travel Library"), "https://biblioverse.org/travel/",
    ("Ferramentas para planejar viagens e intercâmbio.", "Tools for planning trips and study abroad.")),
  P("inter", ("Cultura Australiana", "Australian Culture"), "https://australianculture.biblioverse.org",
    ("Uma jornada para entender a Austrália e os australianos.", "A journey to understand Australia and Australians.")),
  P("inter", ("Cultura Brasileira", "Brazilian Culture"), "https://brazilianculture.biblioverse.org",
    ("Uma jornada para entender o Brasil e os brasileiros.", "A journey to understand Brazil and Brazilians.")),

  # Pensamento crítico
  P("pens", ("Teste de Visão Moral", "Moral Outlook Test"), "https://ethicstest.biblioverse.org",
    ("Teste bilíngue que mapeia sua visão ética e moral.", "A bilingual quiz that maps your ethical and moral outlook.")),
  P("pens", ("Teste de Coerência", "Coherence Test"), "https://coherencetest.biblioverse.org",
    ("Teste sobre coerência lógica e contradições entre crenças e ações.", "A quiz on logical consistency and the gaps between beliefs and actions.")),
  P("pens", ("Novo Iluminismo", "Novo Iluminismo"), "https://medium.com/novo-iluminismo",
    ("Publicação no Medium sobre pensamento crítico e racionalidade moral.", "A Medium publication on critical thinking and moral reasoning (in Portuguese).")),
  P("pens", ("Veganismo-S", "Veganismo-S"), "https://medium.com/veganismo-s",
    ("Publicação no Medium sobre veganismo com base em evidências.", "A Medium publication on evidence-based veganism (in Portuguese).")),
  P("pens", ("Biblioteca de Racionalidade", "Rationality Library"), "https://biblioverse.org/thinking/",
    ("Livros e recursos sobre pensamento crítico e vieses.", "Books and resources on critical thinking and cognitive biases.")),
  P("pens", ("Biblioteca de Filosofia", "Philosophy Library"), "https://biblioverse.org/philosophy/",
    ("Correntes, autores e referências da filosofia.", "Schools of thought, thinkers and key references in philosophy.")),
  P("pens", ("Política Para Iniciantes", "Politics for Beginners"), "https://politicaparainiciantes.biblioverse.org",
    ("Conceitos e ideias políticas explicados para quem está começando.", "Political ideas and concepts explained for people just starting out.")),
  P("pens", ("Ética Para Iniciantes", "Ethics for Beginners"), "https://eticaparainiciantes.biblioverse.org",
    ("Guia de ética em três níveis: teorias, círculo moral, metaética, ética animal, dilemas e filósofos.", "A three-level ethics guide: theories, the moral circle, metaethics, animal ethics, dilemmas and philosophers (in Portuguese).")),
  P("pens", ("Biblioteca de Conspirações", "Conspiracy Library"), "https://biblioverse.org/conspiracy/",
    ("Teorias da conspiração, pseudociências e crenças falsas, e como desmenti-las.", "Conspiracy theories, pseudoscience and false beliefs, and how to debunk them.")),
  P("pens", ("Guia de Argumentação Pelos Animais", "For the Animals: An Argument Guide"), ("https://pelosanimais.biblioverse.org", "https://fortheanimals.biblioverse.org"),
    ("Toda objeção merece uma boa resposta: mais de 300 argumentos contra o veganismo, na versão mais forte, com o que acertam, onde falham e como responder.", "Every objection deserves a good answer: more than 300 arguments against veganism, in their strongest form, with what they get right, where they fail and how to answer.")),
  P("pens", ("Guia de Argumentação Pelos Humanos", "Guia de Argumentação Pelos Humanos"), None,
    ("Toda objeção à emancipação humana merece ser levada a sério: +210 argumentos contra a igual consideração entre as pessoas, na versão mais forte, com o que acertam e onde falham.", "Every objection to human emancipation deserves to be taken seriously: 210+ arguments against equal consideration between people, in their strongest form, with what they get right and where they fail (in Portuguese)."), "wip"),
  P("pens", ("Sentience and Ethics (Senciência e Ética)", "Sentience and Ethics (Senciência e Ética)"), "https://sentienceandethics.org",
    ("Site-livro da coleção Uma Jornada pela Ética Animal, em 12 volumes, com o texto completo, lições, testes e ferramentas.", "A website-book of the 12-volume collection on animal ethics, with the full text, lessons, quizzes and tools.")),
  P("pens", ("Ciência Para Iniciantes", "Science for Beginners"), "https://cienciaparainiciantes.biblioverse.org",
    ("Guia de ciência em três níveis: método científico, evidências, pseudociências e filosofia da ciência.", "A three-level science guide: the scientific method, evidence, pseudoscience and the philosophy of science (in Portuguese).")),

  # Livros
  P("livro", ("Meu Mundo em Listas", "Meu Mundo em Listas"), None,
    ("Meu livro publicado, organizado em listas.", "My published book, told through lists (in Portuguese)."), tags=[T["pub"]]),
  P("livro", ("Guia de Argumentação Pelos Animais", "Guia de Argumentação Pelos Animais"), "https://pelosanimais.biblioverse.org/livro/guia-de-argumentacao-pelos-animais.pdf",
    ("O livro do guia: mais de 290 objeções ao veganismo, na versão mais forte, com o que acertam, onde falham e como responder.", "The book of the guide: more than 290 objections to veganism, in their strongest form, with what they get right, where they fail and how to answer (in Portuguese)."), tags=[T["pub"], T["pdf"]]),
  P("livro", ("Veganismo Baseado em Evidências", "Veganismo Baseado em Evidências"), None,
    ("Racionalidade, especismo e vieses no movimento vegano.", "Evidence-based veganism: rationality, speciesism and biases in the vegan movement."), "writing"),
  P("livro", ("10 Anos Sem Matar Animais", "10 Anos Sem Matar Animais"), None,
    ("Memórias de uma década de veganismo.", "Ten years without killing animals: a memoir of a decade of veganism."), "writing"),

  # Curadoria
  P("cur", ("BiblioVerse", "BiblioVerse"), "https://biblioverse.org",
    ("A biblioteca de tudo: hub de bibliotecas temáticas com curadoria humana.", "The library of everything: a hub of themed libraries curated by real people.")),
  P("cur", ("Biblioteca de Redes Sociais", "Social Media Library"), "https://biblioverse.org/social/",
    ("Plataformas, ferramentas e recursos para criadores.", "Platforms, tools and resources for creators.")),
  P("cur", ("Biblioteca de Listas", "Lists Library"), "https://biblioverse.org/list/",
    ("As melhores listas e rankings, reunidos em um só lugar.", "The best lists and rankings, all in one place.")),

  # Guias e Diretórios
  P("inter", ("Brisbane Vegan Guide", "Brisbane Vegan Guide"), "https://brisbaneveganguide.com",
    ("Restaurantes e grupos veganos em Brisbane.", "Vegan restaurants and groups around Brisbane.")),
  P("inter", ("Brisbanised", "Brisbanised"), "https://brisbanised.com",
    ("Enciclopédia e guia de Brisbane: o que saber, fazer e viver na cidade.", "The encyclopedia and guide to Brisbane: what to know, do and live in the city.")),
  P("inter", ("Brasileiros em Brisbane", "Brazilians in Brisbane"), None,
    ("Diretório para estudantes de intercâmbio e imigrantes em Brisbane.", "A directory for international students and migrants in Brisbane."), "wip"),
  P("inter", ("Brissy Op Shops", "Brissy Op Shops"), None,
    ("Guia dos brechós (op shops) de Brisbane, com mapa, horários e dicas.", "Your guide to Brisbane's op shops, with a map, opening hours and tips."), "wip"),
  P("guia", ("Guia de Alimentos Éticos", "Ethical Food Guide"), "https://ethicalfood.biblioverse.org",
    ("Diretório e mapa de mais de 2.300 empresas de proteína alternativa em 71 países.", "A directory and map of 2,300+ alternative protein companies in 71 countries.")),
  P("guia", ("Biblioteca Antigolpe", "Anti-Scam Library"), "https://biblioverse.org/antiscam/",
    ("Como identificar, verificar, denunciar e se proteger de golpes e fraudes.", "How to spot, check, report and protect yourself from scams and fraud."), tags=[T["safety"]]),

  # Homenagens
  P("hom", ("Arli Prado", "Arli Prado"), "https://arliprado.com.br",
    ("Memorial em homenagem à minha mãe.", "A memorial for my mum.")),

  # Outros
  P("out", ("IV", "IV"), "https://inkvillains.tumblr.com",
    ("Tumblr de estética alternativa.", "A Tumblr of alternative aesthetics."), tags=[T["altaes"]]),
  P("out", ("BBIE", "BBIE"), "https://blackbeautyiseverywhere.tumblr.com",
    ("Tumblr que celebra a beleza negra em todo lugar.", "A Tumblr celebrating Black beauty everywhere."), tags=[T["aes"]]),
  P("esp", ("GOATs", "GOATs"), "https://goat.biblioverse.org",
    ("Quem é o maior atleta de todos os tempos em mais de 300 modalidades, com fontes.", "Who's the greatest athlete of all time in 300+ sports, with sources (in Portuguese).")),
  P("esp", ("Lendas do Futebol Brasileiro", "Lendas do Futebol Brasileiro"), "https://lendasdofutebolbrasileiro.biblioverse.org",
    ("As seleções de todos os tempos da Seleção Brasileira e de 74 clubes do Brasil.", "All-time line-ups for Brazil's national team and 74 Brazilian clubs (in Portuguese)."), tags=[T["football"]]),
  P("esp", ("Os Maiores Clubes do Futebol Mundial", "The World's Biggest Football Clubs"), "https://biggestclubs.biblioverse.org",
    ("383 clubes de 16 países ranqueados por títulos mundiais, continentais e nacionais.", "383 clubs from 16 countries ranked by world, continental and national titles."), tags=[T["football"]]),
  P("esp", ("Brasil no Topo do Mundo", "Brazil on Top of the World"), "https://brasilnotopodomundo.biblioverse.org",
    ("Mais de 1.200 títulos mundiais do Brasil, das Copas do Mundo aos grandes prêmios, com fonte para cada um.", "More than 1,200 world titles won by Brazil, from World Cups to major awards, each with a source (in Portuguese).")),
  P("esp", ("Biblioteca de eSports", "Esports Library"), "https://biblioverse.org/esports/",
    ("Jogos competitivos, campeonatos, equipes, lendas, notícias e transmissões.", "Competitive games, tournaments, teams, legends, news and streams."), tags=[T["esports"]]),
  P("esp", ("Valorant Spikers", "Valorant Spikers"), "https://www.facebook.com/groups/spikers.org",
    ("Grupo de comunidade brasileira dedicada ao FPS da Riot Games.", "A Brazilian community group for Riot Games' FPS, Valorant."), tags=[T["esports"]]),
  P("out", ("Biblioteca de Programação", "Coding Library"), "https://biblioverse.org/code/",
    ("Linguagens, cursos e ferramentas para aprender a programar.", "Languages, courses and tools for learning to code."), tags=[T["code"]]),
  P("out", ("Biblioteca de Games", "Gaming Library"), "https://biblioverse.org/games/",
    ("Plataformas, jogos e o universo dos games.", "Platforms, games and all things gaming."), tags=[T["games"]]),
  P("out", ("Biblioteca de Música", "Music Library"), "https://biblioverse.org/music/",
    ("Apps, gêneros, gravadoras e conceitos fundamentais da música.", "Apps, genres, record labels and music fundamentals."), None, [T["music"]]),
  P("out", ("Tipos de Rock", "Types of Rock"), "https://typesofrock.biblioverse.org",
    ("A teoria da evolução aplicada ao rock: 97 gêneros numa árvore interativa.", "The theory of evolution applied to rock: 97 genres on an interactive tree."), tags=[T["music"]]),
  P("out", ("Música Brasileira", "Brazilian Music"), "https://brazilianmusic.biblioverse.org",
    ("O catálogo da música brasileira: +160 gêneros, +2.500 artistas, +1.700 músicas e +350 álbuns.", "The catalogue of Brazilian music: 160+ genres, 2,500+ artists, 1,700+ songs and 350+ albums."), tags=[T["music"]]),
  P("out", ("The Love Theory", "The Love Theory"), ("https://lovetheory.biblioverse.org/pt/", "https://lovetheory.biblioverse.org"),
    ("Um mapa de como amamos: 18 propriedades do amor, testes a dois e sozinho e um glossário.", "A map of how we love: 18 properties of love, tests for couples and for yourself, and a glossary."), tags=[T["rel"]]),
  P("out", ("Biblioteca de História", "History Library"), "https://biblioverse.org/history/",
    ("Períodos, civilizações, eventos, história do Brasil, historiadores e museus.", "Periods, civilisations, events, Brazilian history, historians and museums.")),
  P("out", ("Biblioteca de True Crime", "True Crime Library"), "https://biblioverse.org/truecrime/",
    ("Crimes reais, acidentes e desastres, e como preveni-los e denunciá-los.", "Real crimes, accidents and disasters, and how to prevent and report them.")),
  P("out", ("Biblioteca de Premiações", "Awards Library"), "https://biblioverse.org/awards/",
    ("Os maiores prêmios do mundo e do Brasil, de cinema e música a ciência e esportes.", "The most important awards in the world and in Brazil, from film and music to science and sports.")),
  P("out", ("My Music Taste", "My Music Taste"), None,
    ("Meu gosto musical em forma de infográfico: fases, subgêneros de rock, playlists e discos que me mudaram.", "My taste in music as an infographic: eras, rock subgenres, playlists and the records that changed me."), "wip", [T["music"]]),
  P("out", ("Biblioteca de Dados", "Data Library"), "https://biblioverse.org/data/",
    ("Fontes de dados, visualização e análise.", "Data sources, visualisation and analysis."), None, [T["data"]]),
  P("out", ("Biblioteca de Web3", "Web3 Library"), "https://biblioverse.org/web3/",
    ("Blockchain, carteiras e o ecossistema descentralizado.", "Blockchain, wallets and the decentralised ecosystem."), None, [T["web3"]]),
  P("out", ("Biblioteca de Organização", "Organisation Library"), "https://biblioverse.org/management/",
    ("Apps e métodos de produtividade e gestão.", "Apps and methods for productivity and management."), None, [T["prod"]]),
  P("out", ("Biblioteca de Emprego", "Jobs Library"), "https://biblioverse.org/job/",
    ("Sites de vagas, currículo e carreira.", "Job boards, resumes and career tips."), None, [T["career"]]),
  P("out", ("App de organização", "Organisation app"), None,
    ("Nome secreto. Um app para deixar a rotina mais organizada.", "Secret name. An app to make everyday life more organised."), "wip", [T["prod"]]),
  P("out", ("Teoria Musical", "Music Theory"), None,
    ("Nome secreto. Teoria musical explicada de um jeito novo.", "Secret name. Music theory explained in a fresh way."), "wip", [T["music"]]),

  # Em desenvolvimento
  P("dev", ("Como Fazer Amigos", "How To Make Friends"), None,
    ("Programa de treino para pessoas tímidas, ansiosas e introvertidas: doze sessões, 30 dias de pequenos exercícios e a pesquisa por trás de tudo.", "A training programme for shy, anxious and introverted people: twelve sessions, 30 days of small exercises and the research behind it all."), "wip"),
]

# ------------------------------------------------------------------
# HABILIDADES usadas em cada projeto (aparecem no card e entram na busca)
# ------------------------------------------------------------------
SKILL_NAMES = {
  "design":   ("Design gráfico", "Graphic design"),
  "editorial":("Design editorial", "Editorial design"),
  "uxui":     ("UX/UI", "UX/UI"),
  "web":      ("Desenvolvimento web", "Web development"),
  "curadoria":("Curadoria", "Curation"),
  "pesquisa": ("Pesquisa", "Research"),
  "escrita":  ("Escrita", "Writing"),
  "criativa": ("Escrita criativa", "Creative writing"),
  "blogging": ("Blogging", "Blogging"),
  "social":   ("Social media", "Social media"),
  "video":    ("Edição de vídeo", "Video editing"),
  "dados":    ("Visualização de dados", "Data visualisation"),
  "comunidade":("Gestão de comunidade", "Community management"),
  "traducao": ("Tradução", "Translation"),
}

LIB = ["curadoria", "pesquisa", "uxui", "web"]           # bibliotecas da BiblioVerse
GUIA = ["escrita", "pesquisa", "uxui", "web"]            # guias Para Iniciantes e de argumentação
CAT = ["pesquisa", "curadoria", "uxui", "web"]           # catálogos e rankings

# chave: (categoria, nome em português)
SKILLS = {
  ("design", "Biblioteca de Design"): LIB,
  ("design", "Brazuca Design"): ["blogging", "escrita", "design"],
  ("design", "Pôsteres"): ["curadoria", "design", "blogging"],
  ("design", "Biblioteca de Fotografia"): LIB,
  ("design", "Biblioteca de Mídia Impressa"): LIB,
  ("design", "Biblioteca de Arte"): LIB,
  ("ia", "Biblioteca de IAs"): LIB,
  ("ia", "Timeline da IA"): ["pesquisa", "dados", "uxui", "web"],
  ("ia", "Curated AI"): CAT,
  ("ia", "Website Checkup"): ["web", "pesquisa", "escrita"],
  ("inter", "Brasileiros na Austrália"): ["curadoria", "pesquisa", "escrita", "uxui", "web"],
  ("inter", "Austrália Para Todos"): ["blogging", "escrita"],
  ("inter", "Austrália vs Brasil"): ["dados", "design", "pesquisa"],
  ("inter", "G'day Julio"): ["social", "video", "criativa"],
  ("inter", "Biblioteca de Idiomas"): LIB,
  ("inter", "Biblioteca de Viagem"): LIB,
  ("inter", "Cultura Australiana"): ["pesquisa", "escrita", "traducao", "uxui", "web"],
  ("inter", "Cultura Brasileira"): ["pesquisa", "escrita", "traducao", "uxui", "web"],
  ("inter", "Brisbane Vegan Guide"): ["curadoria", "pesquisa", "uxui", "web"],
  ("inter", "Brisbanised"): ["escrita", "pesquisa", "traducao", "uxui", "web"],
  ("inter", "Brasileiros em Brisbane"): ["curadoria", "pesquisa"],
  ("inter", "Brissy Op Shops"): ["curadoria", "pesquisa", "uxui", "web"],
  ("pens", "Teste de Visão Moral"): ["escrita", "pesquisa", "uxui", "web"],
  ("pens", "Teste de Coerência"): ["escrita", "pesquisa", "uxui", "web"],
  ("pens", "Novo Iluminismo"): ["blogging", "escrita"],
  ("pens", "Veganismo-S"): ["blogging", "escrita"],
  ("pens", "Biblioteca de Racionalidade"): LIB,
  ("pens", "Biblioteca de Filosofia"): LIB,
  ("pens", "Política Para Iniciantes"): GUIA,
  ("pens", "Ética Para Iniciantes"): GUIA,
  ("pens", "Biblioteca de Conspirações"): LIB,
  ("pens", "Guia de Argumentação Pelos Animais"): GUIA + ["traducao"],
  ("pens", "Guia de Argumentação Pelos Humanos"): GUIA,
  ("pens", "Sentience and Ethics (Senciência e Ética)"): ["pesquisa", "escrita", "traducao", "uxui", "web"],
  ("pens", "Ciência Para Iniciantes"): GUIA,
  ("livro", "Meu Mundo em Listas"): ["criativa", "editorial"],
  ("livro", "Guia de Argumentação Pelos Animais"): ["escrita", "pesquisa", "editorial"],
  ("livro", "Veganismo Baseado em Evidências"): ["escrita", "pesquisa"],
  ("livro", "10 Anos Sem Matar Animais"): ["criativa"],
  ("cur", "BiblioVerse"): ["curadoria", "design", "uxui", "web"],
  ("cur", "Biblioteca de Redes Sociais"): LIB,
  ("cur", "Biblioteca de Listas"): LIB,
  ("guia", "Guia de Alimentos Éticos"): ["pesquisa", "curadoria", "dados", "uxui", "web"],
  ("guia", "Biblioteca Antigolpe"): LIB,
  ("hom", "Arli Prado"): ["escrita", "design", "web"],
  ("out", "IV"): ["curadoria", "blogging"],
  ("out", "BBIE"): ["curadoria", "blogging"],
  ("esp", "GOATs"): CAT,
  ("esp", "Lendas do Futebol Brasileiro"): CAT,
  ("esp", "Os Maiores Clubes do Futebol Mundial"): ["pesquisa", "dados", "uxui", "web"],
  ("esp", "Brasil no Topo do Mundo"): CAT,
  ("esp", "Biblioteca de eSports"): LIB,
  ("esp", "Valorant Spikers"): ["comunidade", "social"],
  ("out", "Biblioteca de Programação"): LIB,
  ("out", "Biblioteca de Games"): LIB,
  ("out", "Biblioteca de Música"): LIB,
  ("out", "Tipos de Rock"): ["pesquisa", "dados", "escrita", "uxui", "web"],
  ("out", "Música Brasileira"): CAT + ["traducao"],
  ("out", "The Love Theory"): ["escrita", "pesquisa", "uxui", "web"],
  ("out", "Biblioteca de História"): LIB,
  ("out", "Biblioteca de True Crime"): LIB,
  ("out", "Biblioteca de Premiações"): LIB,
  ("out", "My Music Taste"): ["dados", "design", "uxui", "web"],
  ("out", "Biblioteca de Dados"): LIB,
  ("out", "Biblioteca de Web3"): LIB,
  ("out", "Biblioteca de Organização"): LIB,
  ("out", "Biblioteca de Emprego"): LIB,
  ("out", "App de organização"): ["uxui"],
  ("out", "Teoria Musical"): ["escrita", "uxui"],
  ("dev", "Como Fazer Amigos"): ["escrita", "pesquisa", "uxui", "web"],
}
for _p in PROJECTS:
    _k = (_p["cat"], _p["name"][0])
    assert _k in SKILLS, f"faltam habilidades para {_k}"
    _p["skills"] = SKILLS[_k]

# ------------------------------------------------------------------
# CSS
# ------------------------------------------------------------------
CSS = r"""
/* Layout: light page, colored category tiles open each section, followed by a 5-column grid of compact rounded cards. */
:root{
  color-scheme:light;
  --bg:#F3F2F8; --surface:#FFFFFF; --ink:#16141F; --muted:#5E5B6E; --line:#E3E1EC;
  --c-design:#C74D0B; --c-ia:#5B3FD1; --c-inter:#0E855C; --c-pens:#DB2877; --c-cur:#996D00; --c-yellow:#FFC21F;
  --c-hom:#8B3A62; --c-esp:#0D7A72; --c-dev:#5E5B6E; --c-guia:#1463F3; --c-out:#3E4460; --c-livro:#C62F3A;
  --font-display:"Gabarito","Trebuchet MS",system-ui,sans-serif;
  --font-body:"Figtree",system-ui,-apple-system,"Segoe UI",sans-serif;
  --r-lg:32px; --r-md:20px; --r-sm:999px;
}
*{box-sizing:border-box}
[hidden]{display:none!important}
html{scroll-behavior:smooth; -webkit-text-size-adjust:100%}
img{max-width:100%}
body{
  margin:0; background:var(--bg); color:var(--ink);
  font-family:var(--font-body); font-size:16px; line-height:1.55;
  padding-left:max(16px, env(safe-area-inset-left, 0px));
  padding-right:max(16px, env(safe-area-inset-right, 0px));
  padding-block:0 48px;
}
a{color:inherit}
:focus-visible{outline:3px solid var(--c-ia); outline-offset:3px; border-radius:12px}
.sr-only{position:absolute!important; width:1px; height:1px; padding:0; margin:-1px; overflow:hidden; clip:rect(0,0,0,0); white-space:nowrap; border:0}
.skip{position:absolute; left:16px; top:-60px; z-index:20; background:var(--ink); color:var(--surface); padding:10px 16px; border-radius:var(--r-sm); font-weight:700; text-decoration:none}
.skip:focus{top:12px}
.wrap{max-width:1240px; margin:0 auto; display:flex; flex-direction:column; gap:20px}

/* Top bar */
.topbar{display:flex; justify-content:flex-end; padding-top:16px}
.lang{display:flex; padding:4px; gap:2px; background:var(--surface); border:1.5px solid var(--line); border-radius:var(--r-sm)}
.lang a{font:700 13px/1 var(--font-body); letter-spacing:.06em; text-decoration:none; padding:8px 12px; border-radius:var(--r-sm); color:var(--muted)}
.lang a[aria-current="true"]{background:var(--ink); color:var(--surface)}
.lang a:not([aria-current="true"]):hover{color:var(--ink)}

/* Hero */
.hero{display:grid; grid-template-columns:1.7fr 1fr; gap:16px}
.hero-main{
  background:var(--surface); border:1.5px solid var(--line);
  border-radius:var(--r-lg); padding:40px clamp(24px,4vw,48px) 0;
  display:grid; grid-template-columns:minmax(0,1fr) 260px; column-gap:24px;
  position:relative; overflow:hidden; min-width:0;
}
.intro{display:flex; flex-direction:column; gap:12px; padding-bottom:40px; min-width:0; container-type:inline-size}
.hello{font-weight:600; font-size:14px; letter-spacing:.08em; text-transform:uppercase; color:var(--muted); margin:0}
.hero h1{font-family:var(--font-display); font-weight:900; font-size:28px; font-size:clamp(22px,6.2cqi,42px); line-height:1.05; margin:0; letter-spacing:-.02em; white-space:nowrap}
.caret{display:inline-block; width:.08em; height:.85em; background:var(--ink); margin-left:.04em; vertical-align:-.05em; animation:blink 1s steps(1) infinite}
.caret.done{animation:blink3 .8s linear 3 forwards}
@keyframes blink{50%{opacity:0}}
@keyframes blink3{0%,49%{opacity:1}50%,100%{opacity:0}}
.bio{margin:0; max-width:46ch; font-size:17px; color:var(--muted)}
.socials{display:flex; flex-wrap:wrap; gap:8px; margin-top:8px; padding:0; list-style:none}
.socials a{display:inline-block; text-decoration:none; font-weight:600; font-size:14px; padding:8px 16px; border-radius:var(--r-sm); border:1.5px solid var(--ink); background:var(--surface)}
.socials a:hover{background:var(--ink); color:var(--surface)}
.me{position:relative; align-self:end; height:290px; margin:0}
.me img{position:absolute; bottom:0; left:50%; transform:translateX(-50%); width:220px; height:auto; display:block}
.stats{list-style:none; margin:0; padding:0}
.stat{position:absolute; z-index:1; color:#fff; padding:8px 14px; border-radius:16px; font:600 13px/1.2 var(--font-body); box-shadow:0 6px 16px rgba(22,20,31,.18)}
.stat b{display:block; font:900 24px/1 var(--font-display); font-variant-numeric:tabular-nums}
.stat-1{background:var(--c-design); top:8px; left:0; transform:rotate(-6deg)}
.stat-2{background:var(--c-ia); top:96px; right:0; transform:rotate(5deg)}
.stat-3{background:var(--c-inter); bottom:36px; left:0; transform:rotate(-3deg)}

.hero-tiles{display:grid; grid-template-columns:1fr 1fr; gap:16px; margin:0; padding:0; list-style:none}
.tile{
  height:100%; border-radius:var(--r-md); padding:18px; color:#fff;
  display:flex; flex-direction:column; justify-content:space-between; gap:12px;
  min-height:120px; text-decoration:none;
  font-family:var(--font-display); font-weight:800; font-size:20px; line-height:1.05;
  transition:transform .2s ease;
}
.tile:hover{transform:translateY(-3px)}
.tile small{font-family:var(--font-body); font-weight:600; font-size:13px}
.tile.dark-text{color:var(--ink)}

/* Filter */
.filter{
  position:sticky; top:env(safe-area-inset-top, 0px); z-index:5;
  background:color-mix(in srgb, var(--bg) 88%, transparent);
  -webkit-backdrop-filter:blur(10px); backdrop-filter:blur(10px);
  margin-inline:-8px; padding:6px 8px;
  display:flex; flex-wrap:wrap; gap:6px;
}
body::before{content:""; position:fixed; inset:0 0 auto; height:env(safe-area-inset-top, 0px); z-index:10; background:var(--bg)}
.filter button{
  flex:none; font:600 14px var(--font-body); color:var(--ink);
  background:var(--surface); border:1.5px solid var(--line);
  padding:8px 14px; border-radius:var(--r-sm); cursor:pointer;
  display:flex; align-items:center; gap:7px;
}
.filter button i{width:9px; height:9px; border-radius:50%; background:var(--dot,var(--ink))}
.filter button[aria-pressed="true"]{background:var(--ink); color:var(--surface); border-color:var(--ink)}
@media (max-width:699px){
  .filter{
    flex-wrap:nowrap; overflow-x:auto; scrollbar-width:none; overscroll-behavior-x:contain; padding-right:32px;
    -webkit-mask-image:linear-gradient(to right,#000 calc(100% - 32px),transparent);
            mask-image:linear-gradient(to right,#000 calc(100% - 32px),transparent);
  }
  .filter::-webkit-scrollbar{display:none}
}
.tools{display:flex; flex-wrap:wrap; gap:10px; align-items:center; margin-bottom:-8px}
.search{flex:1 1 280px; position:relative}
.search::before{content:""; position:absolute; left:16px; top:50%; width:13px; height:13px; margin-top:-8px; border:2px solid var(--muted); border-radius:50%; pointer-events:none}
.search::after{content:""; position:absolute; left:29px; top:50%; width:7px; height:2px; margin-top:5px; background:var(--muted); transform:rotate(45deg); pointer-events:none}
.search input{width:100%; font:500 15px var(--font-body); color:var(--ink); background:var(--surface); border:1.5px solid var(--line); border-radius:var(--r-sm); padding:11px 16px 11px 44px}
.search input::placeholder{color:var(--muted)}
.search input:focus{outline:3px solid var(--c-ia); outline-offset:2px; border-color:var(--ink)}
.kinds{display:flex; flex-wrap:wrap; gap:2px; padding:4px; background:var(--surface); border:1.5px solid var(--line); border-radius:var(--r-sm)}
.kinds button{font:600 14px var(--font-body); color:var(--muted); background:none; border:0; padding:8px 14px; border-radius:var(--r-sm); cursor:pointer}
.kinds button:hover{color:var(--ink)}
.kinds button[aria-pressed="true"]{background:var(--ink); color:var(--surface)}
@media (max-width:640px){ .kinds{flex:1 1 100%} .kinds button{flex:1; padding:8px 6px; font-size:13px} }
.skills{position:relative; z-index:1; margin-top:2px}
.skills summary{list-style:none; display:inline-flex; align-items:center; gap:6px; cursor:pointer; font:700 12px/1 var(--font-body); color:var(--muted); padding:6px 10px 6px 8px; border-radius:var(--r-sm); background:var(--bg)}
.skills summary::-webkit-details-marker{display:none}
.skills summary::before{content:""; width:6px; height:6px; border-right:2px solid currentColor; border-bottom:2px solid currentColor; transform:rotate(-45deg); transition:transform .2s ease}
.skills[open] summary::before{transform:rotate(45deg) translate(-1px,-1px)}
.skills summary:hover{color:var(--ink)}
.skills summary .n{font-variant-numeric:tabular-nums; background:var(--surface); border-radius:var(--r-sm); padding:2px 6px}
.skills ul{list-style:none; margin:8px 0 0; padding:0; display:flex; flex-wrap:wrap; gap:4px}
.skills button{font:600 11.5px/1.2 var(--font-body); color:var(--muted); background:var(--bg); border:0; border-radius:var(--r-sm); padding:4px 8px; cursor:pointer}
.skills button:hover{background:color-mix(in srgb, var(--c) 16%, var(--surface)); color:var(--ink)}

.empty{margin:0; padding:40px 20px; text-align:center; color:var(--muted); background:var(--surface); border:1.5px dashed var(--line); border-radius:var(--r-lg)}

/* Sections */
#projetos{display:flex; flex-direction:column; gap:36px}
.section{display:flex; flex-direction:column; gap:20px; scroll-margin-top:var(--filter-h,72px)}
.sec-head{
  background:var(--c); color:#fff; border-radius:var(--r-lg);
  padding:22px clamp(22px,3.5vw,36px); min-height:112px;
  display:flex; justify-content:space-between; align-items:flex-end; gap:16px; flex-wrap:wrap;
}
.sec-head.dark-text{color:var(--ink)}
.sec-head > div{min-width:0}
.sec-head h2{font-family:var(--font-display); font-weight:900; margin:0; font-size:clamp(30px,4.6vw,52px); line-height:1; letter-spacing:-.015em; text-wrap:balance}
.sec-head p{margin:8px 0 0; max-width:52ch; font-size:16px}
.count{font-weight:700; font-size:14px; background:rgba(255,255,255,.22); padding:8px 14px; border-radius:var(--r-sm); font-variant-numeric:tabular-nums}
.sec-head.dark-text .count{background:rgba(22,20,31,.1)}

.grid{display:grid; grid-template-columns:repeat(5,minmax(0,1fr)); gap:14px; margin:0; padding:0; list-style:none}
@media (max-width:1100px){.grid{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media (max-width:880px){.grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:640px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:420px){.grid{grid-template-columns:1fr}}
.grid > li{display:flex; min-width:0}
.card{
  flex:1; background:var(--surface); border-radius:var(--r-md);
  padding:18px; display:flex; flex-direction:column; gap:8px;
  border:1.5px solid var(--line); min-width:0; position:relative;
  transition:transform .2s ease, border-color .2s ease;
}
.card:hover{transform:translateY(-3px); border-color:var(--c)}
.tags{display:flex; flex-wrap:wrap; gap:6px}
.tag{font-size:11px; font-weight:700; letter-spacing:.04em; text-transform:uppercase; padding:4px 9px; border-radius:var(--r-sm); background:color-mix(in srgb, var(--c) 14%, var(--surface)); color:var(--ink)}
.tag.wip{background:transparent; border:1.5px dashed var(--muted); color:var(--muted); padding:3px 8px}
.card h3{margin:0; font-family:var(--font-display); font-weight:800; font-size:19px; line-height:1.15; overflow-wrap:anywhere}
.card h3 a{text-decoration:none}
.card h3 a::after{content:""; position:absolute; inset:0; border-radius:var(--r-md)}
.card h3 a:focus-visible{outline:none}
.card:has(a:focus-visible){outline:3px solid var(--c-ia); outline-offset:3px}
.card h3 .arrow{display:inline-block; transition:transform .2s ease; color:var(--c)}
.card:hover h3 .arrow{transform:translate(3px,-3px)}
.card p{margin:0; color:var(--muted); font-size:14.5px; line-height:1.5}
.card .url{margin-top:auto; padding-top:4px; font-size:12.5px; font-weight:600; color:var(--muted); overflow-wrap:anywhere}
.card.is-wip{background:transparent; border-style:dashed}

/* Invite + footer */
.invite{
  margin-top:28px; background:var(--c-yellow); color:var(--ink); border-radius:var(--r-lg);
  padding:32px clamp(22px,4vw,48px); display:grid; grid-template-columns:minmax(0,1fr) auto; gap:20px 32px; align-items:end;
}
.invite h2{margin:0 0 8px; font:900 clamp(30px,4.4vw,48px)/1 var(--font-display); letter-spacing:-.015em}
.invite p{margin:0; max-width:58ch; font-size:17px}
.invite-actions{display:flex; flex-wrap:wrap; gap:10px}
.btn{display:inline-block; text-decoration:none; font-weight:700; font-size:15px; padding:12px 20px; border-radius:var(--r-sm); border:2px solid var(--ink)}
.btn-dark{background:var(--ink); color:#fff}
.btn-dark:hover{background:transparent; color:var(--ink)}
.btn-line{background:transparent}
.btn-line:hover{background:var(--ink); color:#fff}
footer{border-top:1.5px solid var(--line); padding-top:20px; margin-top:8px; display:flex; justify-content:space-between; flex-wrap:wrap; gap:12px; color:var(--muted); font-size:14px}

@media (max-width:1060px){
  .hero{grid-template-columns:1fr}
  .hero-tiles{grid-template-columns:repeat(4,minmax(0,1fr))}
}
@media (max-width:760px){ .invite{grid-template-columns:1fr} }
@media (max-width:680px){
  .hero-main{grid-template-columns:1fr; padding-top:28px}
  .intro{padding-bottom:8px}
  .me{width:100%; max-width:300px; justify-self:center; height:270px}
  .hero-tiles{grid-template-columns:1fr 1fr; gap:12px}
  .tile{min-height:96px; font-size:18px}
  .sec-head{padding:20px; min-height:0; border-radius:24px}
  .sec-head p{font-size:15px}
  .invite{border-radius:24px; padding:24px 20px}
}
@media (max-width:420px){
  .stat{padding:6px 10px; font-size:12px}
  .stat b{font-size:20px}
  .me{height:250px}
  .me img{width:200px}
}
footer a{color:inherit}
.legal{max-width:720px; margin:0 auto; display:flex; flex-direction:column; gap:20px; padding-top:24px}
.legal article{background:var(--surface); border:1.5px solid var(--line); border-radius:var(--r-lg); padding:clamp(24px,4vw,44px)}
.legal h1{font:900 clamp(32px,5vw,48px)/1.05 var(--font-display); margin:0 0 8px; letter-spacing:-.015em}
.legal h2{font:800 21px/1.2 var(--font-display); margin:28px 0 8px}
.legal p,.legal li{color:var(--muted)}
.legal a{color:var(--ink); font-weight:600}
@media print{
  @page{margin:14mm}
  body{background:#fff; padding:0; font-size:11pt}
  body::before,.skip,.topbar,.filter,.kinds,.search,.hero-tiles,.invite-actions,.caret,.stats{display:none!important}
  .hero{display:block}
  .hero-main{display:block; border:0; padding:0}
  .me{display:none}
  .section[hidden]{display:flex!important}
  .sec-head{min-height:0; padding:10px 14px; border-radius:10px; -webkit-print-color-adjust:exact; print-color-adjust:exact}
  .grid{grid-template-columns:repeat(3,minmax(0,1fr)); gap:8px}
  .card{break-inside:avoid; padding:10px; border-radius:10px; transform:none!important}
  .card p{font-size:9.5pt}
  .card h3 a::after{content:none}
  .invite{background:none; border:1.5px solid #000; padding:16px; margin-top:12px}
  a{text-decoration:none}
}
@media (prefers-reduced-motion:reduce){
  html{scroll-behavior:auto}
  *{transition:none!important}
  .caret{animation:none}
}
""".strip()
import re as _re
def _min_css(c):
    c = _re.sub(r"/\*.*?\*/", "", c, flags=_re.S)
    c = _re.sub(r"\s+", " ", c)
    c = _re.sub(r"\s*([{};,>])\s*", r"\1", c)
    return c.replace(";}", "}").strip()
CSS = _min_css(CSS)

# ------------------------------------------------------------------
# JS (filtros, atalhos, animação do nome, escolha de idioma)
# ------------------------------------------------------------------
JS = r"""
(function(){
  var filter = document.getElementById("filter");
  var sections = document.getElementById("projetos");

  function setFilterH(){ document.documentElement.style.setProperty("--filter-h", (filter.offsetHeight + 12) + "px"); }
  setFilterH();
  window.addEventListener("resize", setFilterH);

  var cat = "all", kind = "all", q = "";
  var busca = document.getElementById("busca");
  function norm(t){ return t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, ""); }
  sections.querySelectorAll(".grid > li").forEach(function(li){ li.dataset.text = norm(li.textContent); });
  function refresh(){
    sections.querySelectorAll(".section").forEach(function(s){
      var n = 0;
      s.querySelectorAll(".grid > li").forEach(function(li){
        var ok = (kind === "all" || li.dataset.kind === kind) && (!q || q.split(/\s+/).every(function(w){ return li.dataset.text.indexOf(w) > -1; }));
        li.hidden = !ok; if(ok) n++;
      });
      s.hidden = (cat !== "all" && s.dataset.cat !== cat) || n === 0;
      var c = s.querySelector(".count");
      if(c) c.textContent = n + " " + (n === 1 ? c.dataset.one : c.dataset.many);
    });
    document.getElementById("vazio").hidden = !!sections.querySelector(".section:not([hidden])");
  }
  busca.addEventListener("input", function(){ q = norm(busca.value.trim()); refresh(); });
  sections.addEventListener("click", function(e){
    var b = e.target.closest("button[data-skill]"); if(!b) return;
    busca.value = b.dataset.skill; q = norm(b.dataset.skill);
    cat = "all";
    filter.querySelectorAll("button").forEach(function(x){ x.setAttribute("aria-pressed", x.dataset.f === "all" ? "true" : "false"); });
    refresh();
    var top = busca.getBoundingClientRect().top + window.scrollY - 16;
    window.scrollTo({ top: top, behavior: "smooth" });
  });
  var kinds = document.getElementById("kinds");
  kinds.addEventListener("click", function(e){
    var b = e.target.closest("button"); if(!b) return;
    kind = b.dataset.k;
    kinds.querySelectorAll("button").forEach(function(x){ x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
    refresh();
  });

  function applyFilter(f, target){
    cat = f;
    filter.querySelectorAll("button").forEach(function(b){ b.setAttribute("aria-pressed", b.dataset.f === f ? "true" : "false"); });
    refresh();
    var active = filter.querySelector('[data-f="' + f + '"]');
    if(active && filter.scrollWidth > filter.clientWidth){
      filter.scrollLeft = active.offsetLeft - filter.clientWidth / 2 + active.offsetWidth / 2;
    }
    var el = target || sections;
    var top = el.getBoundingClientRect().top + window.scrollY - filter.offsetHeight - 8;
    if(target || window.scrollY > top) window.scrollTo({ top: top, behavior: "smooth" });
  }

  filter.addEventListener("click", function(e){
    var b = e.target.closest("button"); if(!b) return;
    applyFilter(b.dataset.f);
  });

  document.getElementById("atalhos").addEventListener("click", function(e){
    var a = e.target.closest("a[data-f]"); if(!a) return;
    e.preventDefault();
    var t = document.getElementById(a.dataset.f);
    applyFilter("all", t);
    if(history.replaceState) history.replaceState(null, "", "#" + a.dataset.f);
  });

  // Guarda a escolha de idioma quando a pessoa usa o seletor
  document.querySelectorAll(".lang a[hreflang]").forEach(function(a){
    a.addEventListener("click", function(){
      try { localStorage.setItem("jcp-lang", a.dataset.lang); } catch(err){}
    });
  });

  // Animação do nome: "Prado da Silva" vira "Prava"
  var el = document.getElementById("name"), caret = document.getElementById("caret");
  var FULL = "Julio Cesar Prado da Silva", KEEP = "Julio Cesar Pra", FINAL = "Julio Cesar Prava";
  // Ajusta o tamanho para o nome completo caber em uma linha, sem pular de linha na animação
  var h1 = el.parentNode;
  function fit(){
    h1.style.fontSize = "";
    var probe = document.createElement("span");
    probe.style.cssText = "position:absolute;visibility:hidden;white-space:nowrap";
    probe.textContent = FULL;
    h1.appendChild(probe);
    var w = probe.getBoundingClientRect().width, avail = h1.clientWidth;
    if(w > avail){ h1.style.fontSize = Math.floor(parseFloat(getComputedStyle(h1).fontSize) * avail / w * 0.9) + "px"; }
    h1.removeChild(probe);
  }
  fit();
  if(document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
  window.addEventListener("resize", fit);
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if(reduce){ el.textContent = FINAL; caret.hidden = true; return; }
  var text = FULL;
  function step(fn, ms){ setTimeout(fn, ms); }
  function erase(){
    if(text.length > KEEP.length){ text = text.slice(0, -1); el.textContent = text; step(erase, 70); }
    else step(type, 350);
  }
  function type(){
    if(text.length < FINAL.length){ text = FINAL.slice(0, text.length + 1); el.textContent = text; step(type, 140); }
    else {
      caret.addEventListener("animationend", function(){ caret.hidden = true; }, { once: true });
      caret.classList.add("done");
    }
  }
  step(erase, 1400);
})();
""".strip()

# Detecta o idioma do aparelho no primeiro acesso (roda antes da página aparecer)
def lang_detect_script(page_lang, other_href):
    return (
      "<script>(function(){try{var k='jcp-lang',s=localStorage;s.setItem('jcp-t','1');s.removeItem('jcp-t');"
      "if(/bot|crawl|spider|slurp|lighthouse|preview|headless/i.test(navigator.userAgent))return;"
      "var p=s.getItem(k);if(!p){var l=((navigator.languages&&navigator.languages[0])||navigator.language||'').toLowerCase();"
      "p=l.indexOf('pt')===0?'pt':'en';s.setItem(k,p);}"
      f"if(p!=='{page_lang}')location.replace('{other_href}'+location.hash);"
      "}catch(e){}})();</script>"
    )

# ------------------------------------------------------------------
# RENDER
# ------------------------------------------------------------------
e = lambda s: html.escape(s, quote=True)

def fmt_date(d, lang):
    m = UI[lang]["months"][d.month - 1]
    return f"{d.day} de {m} de {d.year}" if lang == "pt" else f"{d.day} {m} {d.year}"

def ordered(cat_id):
    items = [p for p in PROJECTS if p["cat"] == cat_id]
    return sorted(items, key=lambda p: (p["status"] is not None, PROJECTS.index(p)))

def host(url):
    return url.split("//", 1)[1].split("/", 1)[0].removeprefix("www.")

def li(i, lang):  # índice do idioma nas tuplas
    return 0 if lang == "pt" else 1

BLOG_HOSTS = ("tumblr.com", "medium.com", "wordpress.com", "design.blog", "instagram.com", "facebook.com")
def kind(p):
    if p["cat"] == "livro": return "livro"
    link = p["url"][0] if isinstance(p["url"], tuple) else p["url"]
    if link and any(h in link for h in BLOG_HOSTS): return "blog"
    return "site"

def render_card(p, lang):
    u = UI[lang]; k = li(None, lang)
    name, desc = p["name"][k], p["desc"][k]
    chips = ""  # etiquetas removidas dos cards a pedido do Julio (2026-12-12); o card tracejado indica o que está em andamento
    link = p["url"][k] if isinstance(p["url"], tuple) else p["url"]
    if link:
        title = f'<a href="{e(link)}" target="_blank" rel="noopener">{e(name)} <span class="arrow" aria-hidden="true">↗</span></a>'
        url = f'<span class="url">{e(host(link).rstrip("/"))}</span>'
    else:
        title, url = e(name), ""
    cls = "card is-wip" if p["status"] else "card"
    tags = f'<div class="tags">{chips}</div>' if chips else ""
    sk = "".join(f'<li><button type="button" data-skill="{e(SKILL_NAMES[x][k])}" title="{e(u["skill_title"])}">{e(SKILL_NAMES[x][k])}</button></li>' for x in p["skills"])
    skills = (f'<details class="skills"><summary>{e(u["skills_label"])} <span class="n">{len(p["skills"])}</span></summary>'
              f'<ul>{sk}</ul></details>') if sk else ""
    return f'<li data-kind="{kind(p)}"><article class="{cls}">{tags}<h3>{title}</h3><p>{e(desc)}</p>{skills}{url}</article></li>'

def count_label(n, lang):
    u = UI[lang]
    return f'{n} {u["project_one"] if n == 1 else u["project_many"]}'

def render_body(lang, links):
    u = UI[lang]; k = li(None, lang)
    pt_cur = "true" if lang == "pt" else "false"
    en_cur = "true" if lang == "en" else "false"
    socials = "".join(f'<li><a href="{e(h)}" target="_blank" rel="noopener me">{e(n)}</a></li>' for n, h in SOCIALS)
    stats = "".join(f'<li class="stat stat-{i+1}"><b>{e(a)}</b>{e(b)}</li>' for i, (a, b) in enumerate(u["stats"]))
    tiles = "".join(
        f'<li><a class="tile{" dark-text" if c.get("dark") else ""}" href="#{c["id"]}" data-f="{c["id"]}" style="background:var({c["color"]})">'
        f'{e(c[lang][0])}<small>{count_label(len(ordered(c["id"])), lang)}</small></a></li>'
        for c in CATEGORIES[:4])
    chips = f'<button type="button" data-f="all" aria-pressed="true">{e(u["all"])}</button>' + "".join(
        f'<button type="button" data-f="{c["id"]}" aria-pressed="false" aria-controls="{c["id"]}" style="--dot:var({c["color"]})"'
        + (f' title="{e(c[lang][0])}"' if c[lang][1] else "")
        + f'><i aria-hidden="true"></i>{e(c[lang][1] or c[lang][0])}</button>'
        for c in CATEGORIES if c.get("menu", True))
    secs = []
    for c in CATEGORIES:
        items = ordered(c["id"])
        if not items: continue
        dark = " dark-text" if c.get("dark") else ""
        secs.append(
          f'<section class="section" id="{c["id"]}" data-cat="{c["id"]}" style="--c:var({c["color"]})" aria-labelledby="h-{c["id"]}">'
          f'<div class="sec-head{dark}"><div><h2 id="h-{c["id"]}">{e(c[lang][0])}</h2><p>{e(c[lang][2])}</p></div>'
          f'<span class="count" data-one="{e(u["project_one"])}" data-many="{e(u["project_many"])}">{count_label(len(items), lang)}</span></div>'
          f'<ul class="grid">{"".join(render_card(p, lang) for p in items)}</ul></section>')
    d = LAST_UPDATED
    return f"""<a class="skip" href="#projetos">{e(u["skip"])}</a>
<div class="wrap">
  <div class="topbar">
    <nav class="lang" aria-label="{e(u["lang_label"])}">
      <a href="{links["pt"]}" hreflang="pt-BR" lang="pt-BR" data-lang="pt" aria-current="{pt_cur}">PT</a>
      <a href="{links["en"]}" hreflang="en-AU" lang="en-AU" data-lang="en" aria-current="{en_cur}">EN</a>
    </nav>
  </div>
  <header class="hero">
    <div class="hero-main">
      <div class="intro">
        <p class="hello">{e(u["hello"])}</p>
        <h1><span class="sr-only">Julio Cesar Prava</span><span id="name" aria-hidden="true">Julio Cesar Prado da Silva</span><span class="caret" id="caret" aria-hidden="true"></span></h1>
        <p class="bio">{e(u["bio"])}</p>
        <ul class="socials" aria-label="{e(u["socials"])}">{socials}</ul>
      </div>
      <figure class="me">
        <img src="{links["img"]}avatar.webp" alt="{e(u["avatar_alt"])}" width="444" height="520" fetchpriority="high" decoding="async">
        <ul class="stats">{stats}</ul>
      </figure>
    </div>
    <ul class="hero-tiles" id="atalhos" aria-label="{e(u["shortcuts"])}">{tiles}</ul>
  </header>
  <div class="tools">
  <div class="search" role="search"><label class="sr-only" for="busca">{e(u["search_label"])}</label><input type="search" id="busca" placeholder="{e(u["search_ph"])}" autocomplete="off" spellcheck="false"></div>
  <nav class="kinds" id="kinds" aria-label="{e(u["kinds_label"])}">{"".join(f'<button type="button" data-k="{k}" aria-pressed="{"true" if k == "all" else "false"}">{e(n)}</button>' for k, n in u["kinds"])}</nav>
  </div>
  <nav class="filter" id="filter" aria-label="{e(u["filter_label"])}">{chips}</nav>
  <main id="projetos">{"".join(secs)}<p class="empty" id="vazio" role="status" hidden>{e(u["empty"])}</p></main>
  <section class="invite" aria-labelledby="h-invite">
    <div><h2 id="h-invite">{e(u["invite_title"])}</h2><p>{e(u["invite_text"])}</p></div>
    <div class="invite-actions">
      <a class="btn btn-dark" href="https://instagram.com/sencientista" target="_blank" rel="noopener">{e(u["invite_ig"])}</a>
      <a class="btn btn-line" href="https://linkedin.com/in/juliocesarprava" target="_blank" rel="noopener">{e(u["invite_li"])}</a>
    </div>
  </section>
  <footer>
    <span>© {d.year} Julio Cesar Prava · {e(u["place"])} · {e(u["rights"])}</span>
    <span><a href="{links["privacy"]}">{e(u["privacy"])}</a> · {e(u["updated"])}: <time datetime="{d.isoformat()}">{fmt_date(d, lang)}</time></span>
  </footer>
</div>
<script>{JS}</script>"""

def json_ld(lang, url):
    u = UI[lang]
    data = {
      "@context": "https://schema.org",
      "@type": "ProfilePage",
      "url": url,
      "name": u["seo_title"],
      "description": u["seo_desc"],
      "inLanguage": u["html_lang"],
      "dateModified": LAST_UPDATED.isoformat(),
      "mainEntity": {
        "@type": "Person",
        "@id": SITE_URL + "/#julio",
        "name": "Julio Cesar Prava",
        "alternateName": "Julio Cesar Prado da Silva",
        "jobTitle": u["job"],
        "image": SITE_URL + "/og-image.png",
        "url": SITE_URL + "/",
        "homeLocation": {"@type": "Place", "name": "Brisbane, Queensland, Australia"},
        "nationality": {"@type": "Country", "name": "Brazil"},
        "knowsLanguage": ["pt-BR", "en"],
        "knowsAbout": ["Graphic design", "Prepress", "Artificial intelligence", "Critical thinking", "Veganism", "Study abroad in Australia"],
        "sameAs": SAME_AS,
      },
    }
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"

ICONS = '''<link rel="icon" href="/favicon.png" type="image/png" sizes="64x64">
<link rel="icon" href="/icon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">'''

NOSCRIPT = '<noscript><style>#name,#caret,.filter,.kinds,.search{display:none!important}.hero h1 .sr-only{position:static!important;width:auto;height:auto;margin:0;clip:auto;overflow:visible;white-space:nowrap}</style></noscript>'

FONTS = '''<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gabarito:wght@800;900&family=Figtree:wght@400;600;700&display=swap">'''

def page_github(lang):
    u = UI[lang]
    url = SITE_URL + ("/" if lang == "pt" else "/en/")
    links = {"pt": "/", "en": "/en/", "img": "/", "privacy": "/privacidade/" if lang == "pt" else "/en/privacy/"}
    other = "/en/" if lang == "pt" else "/"
    return f"""<!doctype html>
<html lang="{u["html_lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(u["seo_title"])}</title>
<meta name="description" content="{e(u["seo_desc"])}">
<meta name="author" content="Julio Cesar Prava">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#F3F2F8">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="pt-BR" href="{SITE_URL}/">
<link rel="alternate" hreflang="en-AU" href="{SITE_URL}/en/">
<link rel="alternate" hreflang="en" href="{SITE_URL}/en/">
<link rel="alternate" hreflang="x-default" href="{SITE_URL}/">
{ICONS}
<meta property="og:type" content="profile">
<meta property="og:site_name" content="Julio Cesar Prava">
<meta property="og:title" content="{e(u["seo_title"])}">
<meta property="og:description" content="{e(u["seo_desc"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Julio Cesar Prava">
<meta property="og:locale" content="{u["og_locale"]}">
<meta property="og:locale:alternate" content="{UI["en" if lang == "pt" else "pt"]["og_locale"]}">
<meta property="profile:first_name" content="Julio Cesar">
<meta property="profile:last_name" content="Prava">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(u["seo_title"])}">
<meta name="twitter:description" content="{e(u["seo_desc"])}">
<meta name="twitter:image" content="{SITE_URL}/og-image.png">
{lang_detect_script(lang, other)}
{FONTS}
{NOSCRIPT}
<style>
{CSS}
</style>
{json_ld(lang, url)}
</head>
<body>
{render_body(lang, links)}
</body>
</html>
"""

def page_preview(lang):
    # Pré-visualização no Claude: a página PT é envolvida pelo próprio visualizador; a EN é um arquivo à parte
    if lang == "pt":
        links = {"pt": "index.html", "en": "en/index.html", "img": "", "privacy": "privacidade/index.html"}
        return f"""<title>Julio Cesar Prava</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="description" content="{e(UI["pt"]["seo_desc"])}">
{lang_detect_script("pt", "en/index.html")}
{FONTS}
{NOSCRIPT}
<style>
{CSS}
</style>
{render_body("pt", links)}
"""
    links = {"pt": "../index.html", "en": "index.html", "img": "../", "privacy": "privacy/index.html"}
    return f"""<!doctype html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Julio Cesar Prava</title>
{lang_detect_script("en", "../index.html")}
{FONTS}
{NOSCRIPT}
<style>
{CSS}
</style>
</head>
<body>
{render_body("en", links)}
</body>
</html>
"""

def page_404():
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Página não encontrada · Julio Cesar Prava</title>
<meta name="robots" content="noindex">
{ICONS}
{FONTS}
<style>
{CSS}
.nf{{min-height:80vh; display:grid; place-items:center; text-align:center}}
.nf h1{{font:900 clamp(40px,8vw,88px)/1 var(--font-display); margin:0 0 12px}}
.nf p{{color:var(--muted); margin:0 0 24px}}
</style>
</head>
<body>
<main class="nf"><div>
<h1>404</h1>
<p>Esta página não existe. <span lang="en-AU">This page doesn't exist.</span></p>
<p><a class="btn btn-dark" href="/">Ver projetos</a> <a class="btn btn-line" href="/en/" lang="en-AU">See projects</a></p>
</div></main>
<footer><span>© {LAST_UPDATED.year} Julio Cesar Prava</span><span><a href="/privacidade/">Privacidade</a> · <a href="/en/privacy/" lang="en-AU">Privacy</a></span></footer>
</body>
</html>
"""

PRIVACY_BODY = {
  "pt": """<p>Este é um site pessoal e estático, que apenas mostra os meus projetos. Não há cadastro, formulário, comentários, anúncios nem ferramentas de análise ou rastreamento.</p>
<h2>O que fica salvo no seu aparelho</h2>
<p>O site guarda uma única preferência no armazenamento local do navegador (<code>localStorage</code>): o idioma escolhido, português ou inglês, para abrir a versão certa na próxima visita. Esse dado não sai do seu aparelho e você pode apagá-lo limpando os dados do site no navegador. O site não usa cookies.</p>
<h2>Serviços de terceiros</h2>
<ul>
<li><strong>GitHub Pages</strong> hospeda o site. Como qualquer servidor, ele recebe o endereço IP e dados técnicos do navegador para entregar a página e proteger o serviço. Veja a <a href="https://docs.github.com/pt/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">declaração de privacidade do GitHub</a>.</li>
<li><strong>Google Fonts</strong> fornece as fontes do site, então o seu navegador faz um pedido aos servidores do Google ao abrir a página. Veja a <a href="https://developers.google.com/fonts/faq/privacy" rel="noopener">política do Google Fonts</a>.</li>
</ul>
<p>Os links dos cards levam a outros sites, cada um com a sua própria política de privacidade.</p>
<h2>Contato</h2>
<p>Dúvidas sobre privacidade: fale comigo pelo <a href="https://instagram.com/sencientista" rel="noopener">Instagram</a> ou pelo <a href="https://linkedin.com/in/juliocesarprava" rel="noopener">LinkedIn</a>.</p>""",
  "en": """<p>This is a personal, static website that simply shows my projects. There's no sign-up, no forms, no comments, no ads and no analytics or tracking tools.</p>
<h2>What's stored on your device</h2>
<p>The site keeps a single preference in your browser's local storage (<code>localStorage</code>): the language you picked, Portuguese or English, so the right version opens next time. It never leaves your device, and you can delete it by clearing this site's data in your browser. The site doesn't use cookies.</p>
<h2>Third-party services</h2>
<ul>
<li><strong>GitHub Pages</strong> hosts the site. Like any web server, it receives your IP address and technical browser details to deliver the page and keep the service secure. See <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">GitHub's privacy statement</a>.</li>
<li><strong>Google Fonts</strong> serves the site's fonts, so your browser makes a request to Google's servers when the page loads. See the <a href="https://developers.google.com/fonts/faq/privacy" rel="noopener">Google Fonts privacy FAQ</a>.</li>
</ul>
<p>Project cards link to other websites, each with its own privacy policy.</p>
<h2>Contact</h2>
<p>Questions about privacy? Message me on <a href="https://instagram.com/sencientista" rel="noopener">Instagram</a> or <a href="https://linkedin.com/in/juliocesarprava" rel="noopener">LinkedIn</a>.</p>""",
}

def page_privacy(lang):
    u = UI[lang]
    path = "/privacidade/" if lang == "pt" else "/en/privacy/"
    home = "/" if lang == "pt" else "/en/"
    d = LAST_UPDATED
    return f"""<!doctype html>
<html lang="{u["html_lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(u["privacy_seo"])}</title>
<meta name="description" content="{e(u["privacy_desc"])}">
<meta name="author" content="Julio Cesar Prava">
<meta name="theme-color" content="#F3F2F8">
<link rel="canonical" href="{SITE_URL}{path}">
<link rel="alternate" hreflang="pt-BR" href="{SITE_URL}/privacidade/">
<link rel="alternate" hreflang="en-AU" href="{SITE_URL}/en/privacy/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Julio Cesar Prava">
<meta property="og:title" content="{e(u["privacy_seo"])}">
<meta property="og:description" content="{e(u["privacy_desc"])}">
<meta property="og:url" content="{SITE_URL}{path}">
<meta property="og:image" content="{SITE_URL}/og-image.png">
<meta property="og:locale" content="{u["og_locale"]}">
{ICONS}
{FONTS}
<style>
{CSS}
</style>
</head>
<body>
<a class="skip" href="#conteudo">{"Pular para o conteúdo" if lang == "pt" else "Skip to content"}</a>
<div class="wrap legal">
  <nav class="topbar" aria-label="{e(u["lang_label"])}">
    <div class="lang">
      <a href="/privacidade/" hreflang="pt-BR" lang="pt-BR" aria-current="{"true" if lang == "pt" else "false"}">PT</a>
      <a href="/en/privacy/" hreflang="en-AU" lang="en-AU" aria-current="{"true" if lang == "en" else "false"}">EN</a>
    </div>
  </nav>
  <main id="conteudo">
    <article>
      <h1>{e(u["privacy_title"])}</h1>
      <p>{e(u["updated"])}: <time datetime="{d.isoformat()}">{fmt_date(d, lang)}</time></p>
      {PRIVACY_BODY[lang]}
      <p><a class="btn btn-dark" href="{home}">{e(u["back"])}</a></p>
    </article>
  </main>
  <footer><span>© {d.year} Julio Cesar Prava · {e(u["place"])} · {e(u["rights"])}</span></footer>
</div>
</body>
</html>
"""

MANIFEST = {
  "name": "Julio Cesar Prava · Projetos",
  "short_name": "Julio Prava",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#F3F2F8",
  "theme_color": "#F3F2F8",
  "icons": [
    {"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"},
    {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"},
    {"src": "/icon-512-maskable.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}
  ]
}

def sitemap():
    d = LAST_UPDATED.isoformat()
    alt = (f'<xhtml:link rel="alternate" hreflang="pt-BR" href="{SITE_URL}/"/>'
           f'<xhtml:link rel="alternate" hreflang="en-AU" href="{SITE_URL}/en/"/>'
           f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL}/"/>')
    urls = "".join(f"<url><loc>{SITE_URL}{p}</loc><lastmod>{d}</lastmod>{alt}</url>" for p in ("/", "/en/")) + "".join(f"<url><loc>{SITE_URL}{p}</loc><lastmod>{d}</lastmod></url>" for p in ("/privacidade/", "/en/privacy/"))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
            f"{urls}</urlset>\n")

# ------------------------------------------------------------------
# IMAGENS (compartilhamento e ícones), geradas a partir do avatar
# ------------------------------------------------------------------
def _png(im, path):
    # 256 cores com pontilhado: metade do peso, sem perda visível nestas ilustrações
    from PIL import Image
    im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(path, optimize=True)

def make_images(out):
    from PIL import Image, ImageDraw, ImageFont
    av = Image.open(os.path.join(ROOT, "assets", "avatar.webp")).convert("RGBA")
    bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    reg = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    # Ícones: rosto do avatar sobre amarelo (favicon, retina, Android e PWA)
    face = av.crop((40, 0, av.width - 40, av.width - 80))
    for size, name, scale in ((64, "favicon.png", .92), (180, "apple-touch-icon.png", .92), (192, "icon-192.png", .92),
                              (512, "icon-512.png", .92), (512, "icon-512-maskable.png", .72)):
        bg = Image.new("RGBA", (size, size), "#FFC21F")
        k = size * scale / max(face.size)
        f = face.resize((round(face.width * k), round(face.height * k)), Image.LANCZOS)
        bg.paste(f, ((size - f.width) // 2, size - f.height), f)
        _png(bg.convert("RGB"), os.path.join(out, name))

    if not (os.path.exists(bold) and os.path.exists(reg)):
        print("aviso: fontes DejaVu não encontradas; og-image mantida como está")
        return

    og = Image.new("RGB", (1200, 630), "#F3F2F8")
    d = ImageDraw.Draw(og)
    d.rounded_rectangle((40, 40, 1160, 590), 48, fill="#FFFFFF", outline="#E3E1EC", width=3)
    d.text((100, 120), "G'DAY, EU SOU", font=ImageFont.truetype(bold, 28), fill="#5E5B6E")
    d.text((96, 165), "Julio Cesar", font=ImageFont.truetype(bold, 84), fill="#16141F")
    d.text((96, 260), "Prava", font=ImageFont.truetype(bold, 84), fill="#16141F")
    d.text((100, 380), "Design · IA · Intercâmbio · Livros", font=ImageFont.truetype(reg, 30), fill="#5E5B6E")
    colors = ["#F2661B", "#5B3FD1", "#0E855C", "#DB2877", "#C62F3A", "#FFC21F", "#1463F3"]
    for i, c in enumerate(colors):
        d.rounded_rectangle((100 + i * 62, 460, 148 + i * 62, 508), 14, fill=c)
    a = av.copy(); a.thumbnail((440, 516))
    og.paste(a, (1160 - a.width - 40, 590 - a.height), a)
    _png(og, os.path.join(out, "og-image.png"))

# ------------------------------------------------------------------
def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: f.write(text)

def main():
    in_repo = os.path.basename(ROOT) == "_fonte"
    dist = os.path.dirname(ROOT) if in_repo else os.path.join(ROOT, "dist")
    prev = os.path.join(ROOT, "preview")
    shutil.rmtree(prev, ignore_errors=True); os.makedirs(prev)
    if not in_repo:
        shutil.rmtree(dist, ignore_errors=True); os.makedirs(dist)
    write(os.path.join(dist, "index.html"), page_github("pt"))
    write(os.path.join(dist, "en", "index.html"), page_github("en"))
    write(os.path.join(dist, "404.html"), page_404())
    write(os.path.join(dist, "privacidade", "index.html"), page_privacy("pt"))
    write(os.path.join(dist, "en", "privacy", "index.html"), page_privacy("en"))
    write(os.path.join(dist, "manifest.webmanifest"), json.dumps(MANIFEST, ensure_ascii=False, indent=2) + "\n")
    write(os.path.join(dist, "sitemap.xml"), sitemap())
    write(os.path.join(dist, "robots.txt"), f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")
    write(os.path.join(dist, "CNAME"), "meusprojetos.biblioverse.org\n")
    shutil.copy(os.path.join(ROOT, "assets", "avatar.webp"), dist)
    make_images(dist)
    write(os.path.join(prev, "index.html"), page_preview("pt"))
    write(os.path.join(prev, "en", "index.html"), page_preview("en"))
    write(os.path.join(prev, "privacidade", "index.html"), page_privacy("pt"))
    write(os.path.join(prev, "en", "privacy", "index.html"), page_privacy("en"))
    shutil.copy(os.path.join(ROOT, "assets", "avatar.webp"), prev)
    with open(os.path.join(ROOT, "check.js"), "w") as f: f.write(JS)
    print("ok:", dist)

if __name__ == "__main__":
    main()
