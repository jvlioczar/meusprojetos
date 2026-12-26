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
LAST_UPDATED = date(2026, 12, 27)

# ------------------------------------------------------------------
# TEXTOS DA INTERFACE
# ------------------------------------------------------------------
UI = {
  "pt": {
    "html_lang": "pt-BR", "og_locale": "pt_BR",
    "seo_title": "Julio Cesar Prava · Projetos de design, IA e intercâmbio",
    "seo_desc": "Portfólio de Julio Cesar Prava, designer gráfico brasileiro em Brisbane: projetos de design, IA, intercâmbio, ética, livros, guias e esportes.",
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
  P("ia", ("Linha do Tempo da História da IA", "AI History Timeline"), ("https://aihistory.biblioverse.org/pt/", "https://aihistory.biblioverse.org"),
    ("Linha do tempo interativa com os marcos da história da IA.", "An interactive timeline of the big milestones in AI history.")),
  P("ia", ("Curated AI", "Curated AI"), ("https://curatedai.biblioverse.org/pt/", "https://curatedai.biblioverse.org"),
    ("Catálogo dos melhores projetos feitos com IA e curados por humanos.", "A catalogue of the best AI-assisted projects, curated by humans.")),
  P("ia", ("Website Checkup", "Website Checkup"), "https://github.com/jvlioczar/website-checkup",
    ("Agente para o Claude Code que audita sites antes e depois do lançamento, com um checklist de 97 itens e um relatório priorizado.", "A Claude Code agent that audits websites before and after launch, with a 97-item checklist and a prioritised report.")),

  # Intercâmbio e Idiomas
  P("inter", ("Brasileiros na Austrália", "Brazilians in Australia"), ("https://brasileirosnaaustralia.biblioverse.org", "https://brasileirosnaaustralia.biblioverse.org/en/"),
    ("Criadores, agências, apps e guia de chegada para quem vem para a Austrália.", "Creators, agencies, apps and an arrival guide for anyone moving to Australia.")),
  P("inter", ("Austrália Para Todos", "Australia For Everyone"), "https://australiaparatodos.wordpress.com",
    ("Conteúdo sobre a Austrália para o público brasileiro.", "Content about Australia for a Brazilian audience.")),
  P("inter", ("Brasil vs Austrália", "Brazil vs Australia"), ("https://brasilvsaustralia.biblioverse.org", "https://brasilvsaustralia.biblioverse.org/en/"),
    ("Infográfico interativo comparando os dois países com índices oficiais.", "An interactive infographic comparing both countries using official data.")),
  P("inter", ("G'day Julio", "G'day Julio"), "https://instagram.com/gdayjulio",
    ("Dicas, reflexões e humor sobre estudar, trabalhar e viver na Austrália.", "Tips, reflections and a laugh or two about studying, working and living in Australia.")),
  P("inter", ("Biblioteca de Idiomas", "Language Library"), "https://biblioverse.org/language/",
    ("Apps, canais e métodos para aprender idiomas.", "Apps, channels and methods for learning languages.")),
  P("inter", ("Biblioteca de Viagem", "Travel Library"), "https://biblioverse.org/travel/",
    ("Ferramentas para planejar viagens e intercâmbio.", "Tools for planning trips and study abroad.")),
  P("inter", ("Cultura Australiana", "Australian Culture"), ("https://australianculture.biblioverse.org/pt/", "https://australianculture.biblioverse.org"),
    ("Uma jornada para entender a Austrália e os australianos.", "A journey to understand Australia and Australians.")),
  P("inter", ("Cultura Brasileira", "Brazilian Culture"), ("https://brazilianculture.biblioverse.org/pt/", "https://brazilianculture.biblioverse.org"),
    ("Uma jornada para entender o Brasil e os brasileiros.", "A journey to understand Brazil and Brazilians.")),

  # Pensamento crítico
  P("pens", ("Teste de Visão Moral", "Moral Outlook Test"), "https://ethicstest.biblioverse.org",
    ("Teste bilíngue que mapeia sua visão ética e moral.", "A bilingual quiz that maps your ethical and moral outlook.")),
  P("pens", ("Check-up Filosófico", "Philosophical Check-up"), "https://coherencetest.biblioverse.org",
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
    ("Conceitos e ideias políticas explicados para quem está começando.", "Political ideas and concepts explained for people just starting out (in Portuguese).")),
  P("pens", ("Ética Para Iniciantes", "Ethics for Beginners"), "https://eticaparainiciantes.biblioverse.org",
    ("Guia de ética em três níveis: teorias, círculo moral, metaética, ética animal, dilemas e filósofos.", "A three-level ethics guide: theories, the moral circle, metaethics, animal ethics, dilemmas and philosophers (in Portuguese).")),
  P("pens", ("Biblioteca de Conspirações", "Conspiracy Library"), "https://biblioverse.org/conspiracy/",
    ("Teorias da conspiração, pseudociências e crenças falsas, e como desmenti-las.", "Conspiracy theories, pseudoscience and false beliefs, and how to debunk them.")),
  P("pens", ("Guia de Argumentação Pelos Animais", "For the Animals: An Argument Guide"), ("https://pelosanimais.biblioverse.org", "https://fortheanimals.biblioverse.org"),
    ("Toda objeção merece uma boa resposta: mais de 300 argumentos contra o veganismo, na versão mais forte, com o que acertam, onde falham e como responder.", "Every objection deserves a good answer: more than 300 arguments against veganism, in their strongest form, with what they get right, where they fail and how to answer.")),
  P("pens", ("Guia de Argumentação Pelos Humanos", "For the Humans: An Argument Guide"), ("https://peloshumanos.biblioverse.org", "https://forthehumans.biblioverse.org"),
    ("Toda objeção à emancipação humana merece ser levada a sério: +210 argumentos contra a igual consideração entre as pessoas, na versão mais forte, com o que acertam e onde falham.", "Every objection to human emancipation deserves to be taken seriously: 210+ arguments against equal consideration between people, in their strongest form, with what they get right and where they fail.")),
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
  # quando abrir: trocar None por "https://brissyopshops.com.au" e tirar o "wip"
  P("inter", ("Brissy Op Shops", "Brissy Op Shops"), None,
    ("Guia dos brechós (op shops) de Brisbane, com mapa, horários e dicas.", "Your guide to Brisbane's op shops, with a map, opening hours and tips."), "wip"),
  P("guia", ("Guia de Alimentos Éticos", "Ethical Food Guide"), ("https://ethicalfood.biblioverse.org/pt/", "https://ethicalfood.biblioverse.org"),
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
  P("esp", ("GOATs", "GOATs"), ("https://goat.biblioverse.org", "https://goat.biblioverse.org/en/"),
    ("Quem é o maior atleta de todos os tempos em mais de 300 modalidades, com fontes.", "Who's the greatest athlete of all time in 300+ sports, with sources.")),
  P("esp", ("Lendas do Futebol Brasileiro", "Lendas do Futebol Brasileiro"), "https://lendasdofutebolbrasileiro.biblioverse.org",
    ("As seleções de todos os tempos da Seleção Brasileira e de 74 clubes do Brasil.", "All-time line-ups for Brazil's national team and 74 Brazilian clubs (in Portuguese)."), tags=[T["football"]]),
  P("esp", ("Os Maiores Clubes do Futebol Mundial", "The World's Biggest Football Clubs"), ("https://biggestclubs.biblioverse.org", "https://biggestclubs.biblioverse.org/en/"),
    ("383 clubes de 16 países ranqueados por títulos mundiais, continentais e nacionais.", "383 clubs from 16 countries ranked by world, continental and national titles."), tags=[T["football"]]),
  P("esp", ("Brasil no Topo do Mundo", "Brazil on Top of the World"), "https://brasilnotopodomundo.biblioverse.org",
    ("Mais de 1.200 títulos mundiais do Brasil, das Copas do Mundo aos grandes prêmios, com fonte para cada um.", "More than 1,200 world titles won by Brazil, from World Cups to major awards, each with a source (in Portuguese).")),
  P("esp", ("FPS Hall of Fame", "FPS Hall of Fame"), ("https://fpshalloffame.biblioverse.org/pt/", "https://fpshalloffame.biblioverse.org"),
    ("Títulos mundiais, MVPs, melhores do ano e times de Counter-Strike, Valorant, Rainbow Six, Call of Duty e Overwatch, com fonte para cada número.", "World titles, MVPs, best of the year and teams in Counter-Strike, Valorant, Rainbow Six, Call of Duty and Overwatch, with a source for every number."), tags=[T["esports"]]),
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
  P("out", ("Tipos de Rock", "Types of Rock"), ("https://typesofrock.biblioverse.org/pt/", "https://typesofrock.biblioverse.org"),
    ("A teoria da evolução aplicada ao rock: 97 gêneros numa árvore interativa.", "The theory of evolution applied to rock: 97 genres on an interactive tree."), tags=[T["music"]]),
  P("out", ("Música Brasileira", "Brazilian Music"), ("https://brazilianmusic.biblioverse.org/pt/", "https://brazilianmusic.biblioverse.org"),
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
  ("ia", "Linha do Tempo da História da IA"): ["pesquisa", "dados", "uxui", "web"],
  ("ia", "Curated AI"): CAT,
  ("ia", "Website Checkup"): ["web", "pesquisa", "escrita"],
  ("inter", "Brasileiros na Austrália"): ["curadoria", "pesquisa", "escrita", "uxui", "web"],
  ("inter", "Austrália Para Todos"): ["blogging", "escrita"],
  ("inter", "Brasil vs Austrália"): ["dados", "design", "pesquisa"],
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
  ("pens", "Check-up Filosófico"): ["escrita", "pesquisa", "uxui", "web"],
  ("pens", "Novo Iluminismo"): ["blogging", "escrita"],
  ("pens", "Veganismo-S"): ["blogging", "escrita"],
  ("pens", "Biblioteca de Racionalidade"): LIB,
  ("pens", "Biblioteca de Filosofia"): LIB,
  ("pens", "Política Para Iniciantes"): GUIA,
  ("pens", "Ética Para Iniciantes"): GUIA,
  ("pens", "Biblioteca de Conspirações"): LIB,
  ("pens", "Guia de Argumentação Pelos Animais"): GUIA + ["traducao"],
  ("pens", "Guia de Argumentação Pelos Humanos"): GUIA + ["traducao"],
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
  ("esp", "FPS Hall of Fame"): ["pesquisa", "dados", "uxui", "web"],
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
# TEXTOS DO NOVO VISUAL (colagem / scrapbook)
# ------------------------------------------------------------------
UI["pt"].update({
  "nav_projects": "Projetos", "nav_contact": "Contato", "menu": "Menu", "close": "Fechar",
  "tagline": "design, ideias e boas listas",
  "lead": "Faço sites, bibliotecas, guias, testes e livros. Tudo recortado, colado e publicado à mão, de Brisbane para o mundo.",
  "drag_hint": "pode arrastar os adesivos",
  "cats_title": "Escolha uma pilha",
  "cats_note": "cada folha é uma categoria",
  "projects_title": "Todos os projetos",
  "projects_note": "recorte por tema, tipo ou habilidade",
  "loading": "Recortando e colando",
  "ticker": ["Inteligência Artificial", "Intercâmbio", "Pensamento Crítico", "Livros", "Curadoria", "Design", "Esportes", "Música", "Feito em Brisbane"],
  "invite_note": "a porta está sempre aberta",
  "visit": "Visitar",
})
UI["en"].update({
  "nav_projects": "Projects", "nav_contact": "Contact", "menu": "Menu", "close": "Close",
  "tagline": "design, ideas and good lists",
  "lead": "I make websites, libraries, guides, quizzes and books. All cut, pasted and published by hand, from Brisbane to the world.",
  "drag_hint": "go on, drag the stickers",
  "cats_title": "Pick a pile",
  "cats_note": "every sheet is a category",
  "projects_title": "All projects",
  "projects_note": "cut them by topic, type or skill",
  "loading": "Cutting and pasting",
  "ticker": ["Artificial Intelligence", "Study Abroad", "Critical Thinking", "Books", "Curation", "Design", "Sport", "Music", "Made in Brisbane"],
  "invite_note": "the door's always open",
  "visit": "Visit",
})

# Categorias com fundo escuro (texto claro)
LIGHT_TEXT = {"ia", "esp", "out"}

# ------------------------------------------------------------------
# Bordas rasgadas: polígonos com serrilhado irregular (sempre iguais entre builds)
# ------------------------------------------------------------------
import random as _rnd
def torn(edge="bottom", teeth=46, depth=2.2, seed=7):
    r = _rnd.Random(seed)
    pts = []
    for i in range(teeth + 1):
        x = round(100 * i / teeth, 2)
        y = round(r.uniform(0, depth), 2)
        pts.append((x, y))
    if edge == "bottom":
        poly = ["0% 0%", "100% 0%"] + [f"{x}% calc(100% - {y}vw)" for x, y in reversed(pts)]
    else:
        poly = [f"{x}% {y}vw" for x, y in pts] + ["100% 100%", "0% 100%"]
    return "polygon(" + ",".join(poly) + ")"

TORN_TOP = torn("top", seed=3)
TORN_BOTTOM = torn("bottom", seed=11)
TORN_SMALL = torn("bottom", teeth=24, depth=.9, seed=5)

# ------------------------------------------------------------------
# CSS
# ------------------------------------------------------------------
CSS = r"""
/* Visual: colagem em papel (papel quente, fita crepe, adesivos recortados), tipografia Satoshi + Instrument Serif. */
/* Fontes reserva com a largura e a altura das originais: a página não se mexe quando as fontes chegam. */
@font-face{font-family:"Satoshi Reserva";font-weight:500;src:local("Arial"),local("ArialMT");size-adjust:101%;ascent-override:100%;descent-override:23.8%;line-gap-override:0%}
@font-face{font-family:"Satoshi Reserva";font-weight:700;src:local("Arial Bold"),local("Arial-BoldMT");size-adjust:96.9%;ascent-override:104.2%;descent-override:24.8%;line-gap-override:0%}
@font-face{font-family:"Satoshi Reserva";font-weight:900;src:local("Arial Bold"),local("Arial-BoldMT");size-adjust:100.3%;ascent-override:100.7%;descent-override:23.9%;line-gap-override:0%}
@font-face{font-family:"Instrument Reserva";font-style:italic;src:local("Georgia Italic"),local("Georgia-Italic");size-adjust:78.4%;ascent-override:126.2%;descent-override:39.5%;line-gap-override:0%}
:root{
  color-scheme:light;
  --paper:#F1EFE8; --sheet:#FFFDF8; --ink:#141414; --muted:#55524B; --line:#D8D3C6;
  --cobalt:#2F3DFF; --tomato:#FF5317; --yellow:#FFE14A; --kraft:#D9C3A0; --tape:rgba(217,195,160,.82);
  --c-design:#FF5317; --c-ia:#2F3DFF; --c-inter:#35C17E; --c-pens:#FF8CC2; --c-livro:#D9C3A0; --c-cur:#FFE14A;
  --c-guia:#86CDF7; --c-hom:#C7B5F5; --c-esp:#0B7A63; --c-out:#141414; --c-dev:#BDB6A6; --c-yellow:#FFE14A;
  --font-display:"Satoshi","Satoshi Reserva","Helvetica Neue",Arial,system-ui,sans-serif;
  --font-body:"Satoshi","Satoshi Reserva","Helvetica Neue",Arial,system-ui,sans-serif;
  --font-serif:"Instrument Serif","Instrument Reserva",Georgia,"Times New Roman",serif;
  --shadow:0 1px 0 rgba(20,20,20,.06),0 10px 24px -12px rgba(20,20,20,.35);
  --r:6px; --pill:999px;
}
*{box-sizing:border-box}
[hidden]{display:none!important}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%;overflow-x:clip}
img{max-width:100%}
body{
  margin:0; background:var(--paper); color:var(--ink);
  font-family:var(--font-body); font-size:16px; line-height:1.55; font-weight:500;
  overflow-x:clip; /* hidden aqui solta o menu e os filtros fixos */
  background-image:radial-gradient(rgba(20,20,20,.045) 1px,transparent 1px);
  background-size:22px 22px;
}
a{color:inherit}
:focus-visible{outline:3px solid var(--cobalt);outline-offset:3px;border-radius:6px}
.sr-only{position:absolute!important;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
.skip{position:absolute;left:16px;top:-60px;z-index:60;background:var(--ink);color:var(--sheet);padding:10px 16px;border-radius:var(--pill);font-weight:700;text-decoration:none}
.skip:focus{top:12px}
.wrap{max-width:1240px;margin:0 auto;padding-inline:max(20px,env(safe-area-inset-left,0px))}
em,.serif{font-family:var(--font-serif);font-style:italic;font-weight:400}

/* Fita crepe reutilizável */
.tape{position:absolute;width:86px;height:24px;background:var(--tape);box-shadow:0 1px 2px rgba(0,0,0,.08);
  clip-path:polygon(3% 0,97% 4%,100% 30%,96% 52%,100% 78%,95% 100%,4% 96%,0 70%,4% 48%,0 22%);z-index:2;pointer-events:none}

/* Carregamento: adesivos empilham ao lado do contador e a folha rasga para cima */
.loader{display:none}
html.is-loading{overflow:hidden}
html.is-loading .loader{display:grid}
.loader{position:fixed;inset:0;z-index:100;background:var(--paper);place-items:center;clip-path:__TORN_BOTTOM__;transition:transform .7s cubic-bezier(.7,0,.2,1)}
.loader.out{transform:translateY(-110%)}
.loader-pile{position:relative;width:180px;height:150px}
.loader-pile span{position:absolute;left:50%;top:50%;padding:8px 14px;border-radius:var(--pill);font:800 14px/1 var(--font-display);border:2px solid var(--ink);
  box-shadow:0 0 0 4px var(--sheet),var(--shadow);opacity:0;transform:translate(-50%,-50%) scale(1.6) rotate(var(--r));animation:stick .38s cubic-bezier(.2,1.4,.4,1) forwards;animation-delay:var(--d)}
@keyframes stick{to{opacity:1;transform:translate(calc(-50% + var(--x)),calc(-50% + var(--y))) scale(1) rotate(var(--r))}}
.loader-count{font:900 clamp(56px,10vw,110px)/1 var(--font-display);letter-spacing:-.04em;font-variant-numeric:tabular-nums;text-align:center}
.loader-count small{display:block;font:400 22px/1.2 var(--font-serif);font-style:italic;letter-spacing:0;margin-top:6px;color:var(--muted)}
.loader-inner{display:flex;align-items:center;gap:clamp(16px,4vw,48px);flex-wrap:wrap;justify-content:center;padding:24px}

/* Navegação fixa */
.nav{position:sticky;top:0;z-index:40;padding:12px 0}
/* o desfoque fica no ::before: no próprio .nav ele prenderia o menu do celular dentro da barra */
.nav::before{content:"";position:absolute;inset:0;z-index:-1;opacity:0;transition:opacity .25s;background:rgba(241,239,232,.92);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);box-shadow:0 1px 0 var(--line)}
.nav.scrolled::before{opacity:1}
.nav .wrap{display:flex;align-items:center;justify-content:space-between;gap:16px}
.logo{font:900 20px/1 var(--font-display);letter-spacing:-.03em;text-decoration:none;display:inline-flex;align-items:center;gap:8px}
.logo img{display:block;width:38px;height:38px;border-radius:50%;object-fit:cover;object-position:50% 6%;background:var(--yellow);border:2px solid var(--ink);box-shadow:0 0 0 3px var(--sheet)}
.logo{gap:10px}
.nav-links{display:flex;align-items:center;gap:6px;list-style:none;margin:0;padding:0}
.nav-links a.lnk{text-decoration:none;font-weight:700;font-size:15px;padding:8px 14px;border-radius:var(--pill)}
.nav-links a.lnk:hover{background:var(--yellow)}
.lang{display:flex;padding:3px;gap:2px;background:var(--sheet);border:2px solid var(--ink);border-radius:var(--pill)}
.lang a{font:800 12px/1 var(--font-body);letter-spacing:.06em;text-decoration:none;padding:7px 11px;border-radius:var(--pill);color:var(--muted)}
.lang a[aria-current="true"]{background:var(--ink);color:var(--sheet)}
.lang a:not([aria-current="true"]):hover{color:var(--ink)}
.menu-btn{display:none;font:800 14px/1 var(--font-body);background:var(--ink);color:var(--sheet);border:0;border-radius:var(--pill);padding:11px 16px;cursor:pointer}
@media (max-width:760px){
  .menu-btn{display:inline-block}
  .nav-links{position:fixed;inset:0;z-index:50;background:var(--cobalt);color:#fff;flex-direction:column;justify-content:center;gap:14px;
    transform:translateY(-102%);visibility:hidden;transition:transform .5s cubic-bezier(.7,0,.2,1),visibility 0s .5s;clip-path:__TORN_BOTTOM__;padding-bottom:4vw}
  .nav-links.open{transform:none;visibility:visible;transition:transform .5s cubic-bezier(.7,0,.2,1),visibility 0s}
  .nav-links a.lnk{font:900 clamp(34px,10vw,56px)/1.1 var(--font-display);letter-spacing:-.03em}
  .nav-links a.lnk:hover{background:none;color:var(--yellow)}
  .nav-links .lang{margin-top:18px}
  .nav-links .close-menu{display:inline-block;position:absolute;top:18px;right:20px;background:var(--sheet);color:var(--ink)}
}
.close-menu{display:none}

/* Hero */
.hero{position:relative;padding:clamp(28px,6vw,72px) 0 clamp(48px,7vw,96px)}
.hero .wrap{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:clamp(24px,5vw,64px);align-items:center}
.hello{display:inline-block;margin:0 0 18px -6px;background:rgba(255,225,74,.92);padding:9px 26px 8px;font-weight:800;font-size:14px;letter-spacing:.08em;text-transform:uppercase;transform:rotate(-3deg);clip-path:polygon(2% 0,98% 6%,100% 28%,97% 50%,100% 74%,97% 100%,3% 94%,0 72%,3% 50%,0 26%);background-image:repeating-linear-gradient(90deg,rgba(255,255,255,.18) 0 2px,transparent 2px 6px);filter:drop-shadow(0 2px 2px rgba(20,20,20,.15))}
.hero h1{margin:0;font:900 clamp(44px,8.4vw,112px)/.9 var(--font-display);letter-spacing:-.045em;container-type:inline-size}
.hero h1 .strip{display:inline-block;background:var(--sheet);padding:.06em .14em .1em;box-shadow:var(--shadow);transform:rotate(-1.2deg);white-space:nowrap;clip-path:polygon(0 4%,8% 0,30% 3%,55% 0,78% 4%,100% 1%,99% 52%,100% 97%,70% 100%,44% 96%,20% 100%,0 97%,1% 50%)}
.hero h1 .strip + .strip{transform:rotate(1.4deg);margin-top:.08em;margin-left:.4em}
.cut{display:inline-block;opacity:0;transform:translateY(.25em) rotate(4deg)}
.ready .cut{animation:cutin .5s cubic-bezier(.2,1.3,.4,1) forwards;animation-delay:calc(var(--i) * 45ms + 120ms)}
@keyframes cutin{to{opacity:1;transform:none}}
.caret{display:inline-block;width:.07em;height:.78em;background:var(--tomato);margin-left:.03em;vertical-align:-.04em;animation:blink 1s steps(1) infinite}
.caret.done{animation:blink3 .8s linear 3 forwards}
@keyframes blink{50%{opacity:0}}
@keyframes blink3{0%,49%{opacity:1}50%,100%{opacity:0}}
.tagline{font:400 clamp(26px,3.4vw,42px)/1.05 var(--font-serif);font-style:italic;margin:22px 0 14px;color:var(--ink)}
.tagline mark{background:linear-gradient(transparent 55%,var(--yellow) 55%,var(--yellow) 92%,transparent 92%);color:inherit;padding:0 .08em}
.bio{margin:0;max-width:52ch;font-size:17px;color:var(--muted)}
.lead{margin:10px 0 0;max-width:52ch;font-size:17px;color:var(--ink);font-weight:600}
.socials{display:flex;flex-wrap:wrap;gap:10px;margin:24px 0 0;padding:0;list-style:none}
.socials a{display:inline-block;text-decoration:none;font-weight:800;font-size:14px;padding:10px 18px;border-radius:var(--pill);border:2px solid var(--ink);background:var(--sheet);transition:transform .2s,background .2s,color .2s;box-shadow:3px 3px 0 var(--ink)}
.socials a:hover{background:var(--ink);color:var(--sheet);transform:translate(-2px,-2px);box-shadow:5px 5px 0 var(--tomato)}
.collage{position:relative;aspect-ratio:1/1.08;max-width:460px;width:100%;justify-self:center}
.collage .board{position:absolute;inset:6% 8% 4% 6%;background:var(--kraft);transform:rotate(3deg);box-shadow:var(--shadow);clip-path:polygon(1% 2%,99% 0,100% 98%,0 100%)}
.collage .board::after{content:"";position:absolute;inset:0;background:repeating-linear-gradient(90deg,rgba(255,255,255,.07) 0 2px,transparent 2px 7px)}
.me{position:absolute;left:50%;bottom:4%;width:72%;transform:translateX(-50%);margin:0;filter:drop-shadow(0 0 0 #fff) drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 5px 0 #fff) drop-shadow(0 -5px 0 #fff) drop-shadow(0 14px 18px rgba(20,20,20,.28))}
.me img{display:block;width:100%;height:auto}
.collage .tape.t1{top:3%;left:16%;transform:rotate(-14deg)}
.collage .tape.t2{bottom:8%;right:4%;transform:rotate(22deg)}
.stats{list-style:none;margin:0;padding:0}
.stat{position:absolute;z-index:3;padding:10px 16px 11px;border-radius:14px;font:700 13px/1.15 var(--font-body);border:2px solid var(--ink);
  box-shadow:0 0 0 5px var(--sheet),0 12px 20px -8px rgba(20,20,20,.45);cursor:grab;touch-action:none;user-select:none;-webkit-user-select:none;transition:box-shadow .2s}
.stat.dragging{cursor:grabbing;box-shadow:0 0 0 5px var(--sheet),0 24px 30px -10px rgba(20,20,20,.5)}
.stat b{display:block;font:900 30px/1 var(--font-display);letter-spacing:-.03em;font-variant-numeric:tabular-nums}
.stat-1{background:var(--tomato);top:4%;right:0;rotate:8deg}
.stat-2{background:var(--yellow);top:44%;left:-6%;rotate:-7deg;border-radius:50%;width:116px;height:116px;display:grid;place-content:center;text-align:center}
.stat-3{background:var(--c-pens);bottom:2%;right:-2%;rotate:-4deg}
.drag-hint{position:absolute;left:-2%;bottom:-6%;font:400 20px/1 var(--font-serif);font-style:italic;color:var(--muted);transform:rotate(-4deg)}
.drag-hint::before{content:"↖ "}

/* Fita em movimento */
.ticker{position:relative;z-index:4;margin:0 -6px;transform:rotate(-1.6deg);overflow:hidden;
  background:linear-gradient(180deg,rgba(255,255,255,.28),rgba(255,255,255,0) 30%,rgba(0,0,0,0) 70%,rgba(0,0,0,.05)),rgba(255,225,74,.88);
  filter:drop-shadow(0 2px 3px rgba(20,20,20,.16));
  clip-path:polygon(0 4%,1.2% 0,98.6% 3%,100% 0,99.2% 26%,100% 50%,98.9% 74%,100% 100%,1.4% 97%,0 100%,.8% 72%,0 47%,1% 24%)}
.ticker.alt{background:linear-gradient(180deg,rgba(255,255,255,.22),rgba(255,255,255,0) 30%,rgba(0,0,0,0) 70%,rgba(0,0,0,.05)),var(--tape);transform:rotate(1.2deg);margin-top:-6px;z-index:3;
  clip-path:polygon(0 0,1.5% 5%,99% 0,100% 3%,99.1% 30%,100% 55%,99% 80%,99.6% 100%,1% 96%,0 100%,1.1% 68%,0 44%,.9% 20%)}
.ticker-track{display:flex;width:max-content;height:calc(clamp(18px,2.4vw,28px) + 28px)}
.ticker.alt .ticker-track{height:calc(clamp(20px,2.6vw,30px) + 28px)}
.ticker-track span{display:inline-flex;align-items:center;gap:22px;padding:14px 11px;font:900 clamp(18px,2.4vw,28px)/1 var(--font-display);letter-spacing:-.02em;white-space:nowrap;text-transform:uppercase}
.ticker-track span::after{content:"✂";font-weight:400;font-size:.8em}
.ticker.alt .ticker-track span{font:400 clamp(20px,2.6vw,30px)/1 var(--font-serif);font-style:italic;text-transform:none}
.ticker.alt .ticker-track span::after{content:"✶"}

/* Títulos de bloco */
.block{padding:clamp(56px,8vw,110px) 0 0}
.block-head{display:flex;align-items:end;justify-content:space-between;gap:16px;flex-wrap:wrap;margin-bottom:clamp(24px,3vw,40px)}
.block-head h2{margin:0;font:900 clamp(36px,6vw,76px)/.92 var(--font-display);letter-spacing:-.045em}
.block-head h2 em{color:var(--tomato)}
.note{font:400 22px/1.1 var(--font-serif);font-style:italic;color:var(--muted);transform:rotate(-2deg);display:inline-block}
.note::before{content:"→ "}

/* Pilhas de folhas (atalhos de categoria) */
.sheets{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:22px 18px}
.sheet-tile{position:relative;display:flex;flex-direction:column;justify-content:space-between;min-height:168px;padding:22px 20px 18px;text-decoration:none;
  background:var(--bg);color:var(--fg);box-shadow:var(--shadow);transform:rotate(var(--rot));transition:transform .35s cubic-bezier(.2,1.3,.4,1),box-shadow .3s}
.sheets li{position:relative;isolation:isolate}
.sheets li::before,.sheets li::after{content:"";position:absolute;inset:0;background:var(--sheet);z-index:-1;box-shadow:var(--shadow);transition:transform .35s cubic-bezier(.2,1.3,.4,1);transform:rotate(-3deg) translate(4px,5px)}
.sheets li::after{background:var(--kraft);transform:rotate(4deg) translate(-3px,7px)}
.sheets li:nth-child(even)::before{transform:rotate(3.5deg) translate(-4px,5px)}
.sheets li:nth-child(even)::after{transform:rotate(-2.5deg) translate(5px,8px)}
.sheets li:hover::before{transform:rotate(-7deg) translate(12px,8px)}
.sheets li:hover::after{transform:rotate(8deg) translate(-12px,10px)}
.sheet-tile:hover{transform:rotate(0) translateY(-6px)}
.sheet-tile b{font:900 26px/.98 var(--font-display);letter-spacing:-.03em}
.sheet-tile small{display:flex;justify-content:space-between;align-items:center;font-weight:700;font-size:14px}
.sheet-tile small span{font:400 22px/1 var(--font-serif);font-style:italic}
.sheet-tile .tape{top:-11px;left:50%;margin-left:-43px;transform:rotate(calc(var(--rot) * -2))}

/* Ferramentas: busca, tipos e categorias */
.tools{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-bottom:14px}
.search{flex:1 1 320px;position:relative}
.search::before{content:"⌕";position:absolute;left:18px;top:50%;transform:translateY(-52%);font-size:22px;font-weight:700;pointer-events:none}
.search input{width:100%;font:600 16px/1.2 var(--font-body);color:var(--ink);background:var(--sheet);border:2px solid var(--ink);border-radius:var(--pill);padding:14px 18px 14px 46px;box-shadow:3px 3px 0 var(--ink);-webkit-appearance:none;appearance:none}
.search input::placeholder{color:#8A857A}
.search input:focus{outline:none;box-shadow:3px 3px 0 var(--cobalt);border-color:var(--cobalt)}
.kinds{display:flex;flex-wrap:wrap;gap:6px;padding:4px;background:var(--sheet);border:2px solid var(--ink);border-radius:var(--pill)}
.kinds button,.filter button{font:800 14px/1 var(--font-body);color:var(--ink);background:transparent;border:0;border-radius:var(--pill);padding:10px 14px;cursor:pointer}
.kinds button[aria-pressed="true"]{background:var(--ink);color:var(--sheet)}
.filter{position:sticky;top:var(--nav-h,64px);z-index:30;display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;padding:10px 2px 12px;margin:0 -2px 8px;background:linear-gradient(var(--paper) 78%,transparent)}
.filter::-webkit-scrollbar{display:none}
.filter button{flex:0 0 auto;display:inline-flex;align-items:center;gap:8px;background:var(--sheet);border:2px solid var(--ink);transition:transform .2s}
.filter button i{width:12px;height:12px;border-radius:50%;background:var(--dot);border:1.5px solid var(--ink)}
.filter button:hover{transform:rotate(-2deg)}
.filter button[aria-pressed="true"]{background:var(--ink);color:var(--sheet)}

/* Seções de projetos */
.section{margin-top:clamp(36px,5vw,64px);scroll-margin-top:calc(var(--nav-h,64px) + var(--filter-h,64px))}
.sec-head{position:relative;display:flex;justify-content:space-between;align-items:end;gap:16px;flex-wrap:wrap;background:var(--c);color:var(--fg,var(--ink));
  padding:26px clamp(20px,3vw,34px) calc(26px + 1.2vw);margin-bottom:28px;clip-path:__TORN_BOTTOM__;transform:rotate(-.6deg)}
.sec-head h2{margin:0 0 6px;font:900 clamp(30px,4.4vw,54px)/.95 var(--font-display);letter-spacing:-.04em}
.sec-head p{margin:0;max-width:58ch;font-weight:600;opacity:.92}
.count{font:400 26px/1 var(--font-serif);font-style:italic;white-space:nowrap}
.grid{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(232px,1fr));gap:26px 20px}
.grid > li{display:flex}
.card{position:relative;flex:1;display:flex;flex-direction:column;gap:8px;background:var(--sheet);padding:22px 18px 16px;box-shadow:var(--shadow);
  transform:rotate(var(--rot,0deg));transition:transform .3s cubic-bezier(.2,1.3,.4,1),box-shadow .3s}
.grid > li:nth-child(4n+1) .card{--rot:-1deg}
.grid > li:nth-child(4n+2) .card{--rot:.8deg}
.grid > li:nth-child(4n+3) .card{--rot:-.4deg}
.grid > li:nth-child(4n) .card{--rot:1.2deg}
.card::before{content:"";position:absolute;top:-10px;left:50%;width:70px;height:20px;margin-left:-35px;background:var(--tape);
  clip-path:polygon(3% 0,97% 4%,100% 30%,96% 52%,100% 78%,95% 100%,4% 96%,0 70%,4% 48%,0 22%);transform:rotate(calc(var(--rot,0deg) * -4))}
.grid > li:nth-child(3n+2) .card::before{left:18%;transform:rotate(-8deg)}
.grid > li:nth-child(3n) .card::before{left:78%;transform:rotate(9deg)}
.card::after{content:"";position:absolute;left:0;right:0;bottom:0;height:5px;background:var(--c)}
.card:hover{transform:rotate(0) translateY(-5px);box-shadow:0 1px 0 rgba(20,20,20,.06),0 22px 34px -14px rgba(20,20,20,.4)}
.card h3{margin:0;font:900 20px/1.08 var(--font-display);letter-spacing:-.025em}
.card h3 a{text-decoration:none}
.card h3 a::after{content:"";position:absolute;inset:0;z-index:0}
.card h3 .arrow{display:inline-block;color:var(--tomato);transition:transform .2s}
.card:hover h3 .arrow{transform:translate(3px,-3px)}
.card p{margin:0;color:var(--muted);font-size:15px;line-height:1.45}
.card .url{margin-top:auto;padding-top:6px;font:400 16px/1.2 var(--font-serif);font-style:italic;color:var(--ink);overflow-wrap:anywhere}
.card.is-wip{background:transparent;box-shadow:none;border:2px dashed #9A9486}
.card.is-wip::before{background:rgba(217,195,160,.5)}
.card.is-wip::after{display:none}
.skills{position:relative;z-index:1;font-size:13px}
.skills summary{cursor:pointer;font-weight:800;list-style:none;display:inline-flex;align-items:center;gap:6px;color:var(--ink)}
.skills summary::-webkit-details-marker{display:none}
.skills summary::before{content:"+";display:inline-grid;place-items:center;width:18px;height:18px;border:1.5px solid var(--ink);border-radius:50%;font-size:13px;line-height:1}
.skills[open] summary::before{content:"−"}
.skills .n{font:400 15px/1 var(--font-serif);font-style:italic;color:var(--muted)}
.skills ul{list-style:none;margin:10px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:6px}
.skills button{font:700 12px/1 var(--font-body);color:var(--ink);background:var(--yellow);border:1.5px solid var(--ink);border-radius:var(--pill);padding:6px 10px;cursor:pointer}
.skills li:nth-child(even) button{background:var(--sheet)}
.skills button:hover{background:var(--ink);color:var(--sheet)}
.empty{text-align:center;font:400 28px/1.2 var(--font-serif);font-style:italic;color:var(--muted);padding:48px 0}
.reveal{opacity:0;transform:translateY(26px)}
.reveal.in{opacity:1;transform:none;transition:opacity .6s,transform .7s cubic-bezier(.2,1,.3,1)}

/* Convite: a folha rasga e mostra o azul */
.invite{position:relative;margin-top:clamp(80px,10vw,140px);background:var(--cobalt);color:#fff;padding:calc(56px + 2.2vw) 0 clamp(56px,7vw,90px);clip-path:__TORN_TOP__}
.invite .wrap{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:32px;align-items:end}
.invite h2{margin:0 0 14px;font:900 clamp(40px,7vw,96px)/.9 var(--font-display);letter-spacing:-.045em}
.invite h2 em{color:var(--yellow)}
.invite p{margin:0;max-width:56ch;font-size:18px;opacity:.92}
.invite .note{color:#fff;opacity:.85;margin-bottom:12px}
.invite-actions{display:flex;flex-direction:column;gap:12px;align-items:flex-start}
.btn{display:inline-block;text-decoration:none;font:800 16px/1 var(--font-body);padding:16px 24px;border-radius:var(--pill);border:2px solid var(--ink);transition:transform .2s,box-shadow .2s}
.btn-dark{background:var(--ink);color:var(--sheet);box-shadow:4px 4px 0 var(--tomato)}
.btn-line{background:var(--sheet);color:var(--ink);box-shadow:4px 4px 0 var(--ink)}
.invite .btn-dark{background:var(--yellow);color:var(--ink);box-shadow:5px 5px 0 var(--ink)}
.invite .btn-line{background:transparent;color:#fff;border-color:#fff;box-shadow:5px 5px 0 rgba(0,0,0,.35)}
.btn:hover{transform:translate(-2px,-2px)}
.invite .sticker{position:absolute;right:6%;top:18%;width:120px;height:120px;border-radius:50%;background:var(--tomato);color:var(--ink);display:grid;place-content:center;text-align:center;
  font:900 15px/1.05 var(--font-display);text-transform:uppercase;letter-spacing:.02em;border:2px solid var(--ink);box-shadow:0 0 0 5px var(--sheet);transform:rotate(12deg);animation:spin 18s linear infinite}
@keyframes spin{to{transform:rotate(372deg)}}

footer{background:var(--ink);color:#D8D3C6;padding:26px 0 calc(26px + env(safe-area-inset-bottom,0px));font-size:14px}
footer .wrap{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}
footer a{color:#fff;display:inline-block;padding:4px 0}

/* Páginas simples (privacidade, 404) */
.legal main{padding:32px 0 64px}
.legal article{background:var(--sheet);max-width:760px;margin:0 auto;padding:clamp(28px,5vw,56px);box-shadow:var(--shadow);position:relative;transform:rotate(-.4deg)}
.legal h1{font:900 clamp(34px,5vw,56px)/.95 var(--font-display);letter-spacing:-.04em;margin:0 0 12px}
.legal h2{font:900 24px/1.1 var(--font-display);letter-spacing:-.02em;margin:32px 0 8px}
.legal code{background:var(--yellow);padding:1px 6px}
.legal .tape{top:-12px;left:50%;margin-left:-43px;transform:rotate(-3deg)}
.legal .topbar{display:flex;justify-content:space-between;align-items:center;padding:16px 0}

@media (max-width:900px){
  .hero .wrap{grid-template-columns:1fr}
  .collage{max-width:380px;margin-top:8px}
  .invite .wrap{grid-template-columns:1fr}
  .invite .sticker{display:none}
}
@media (max-width:520px){
  .grid{grid-template-columns:1fr}
  .sheets{grid-template-columns:1fr 1fr;gap:18px 14px}
  .sheet-tile{min-height:132px;padding:18px 14px 14px}
  .sheet-tile b{font-size:20px}
  .stat-2{width:96px;height:96px}
  .stat b{font-size:24px}
  .kinds{width:100%;justify-content:space-between}
  .kinds button{padding:10px 10px}
}
@media print{
  .loader,.skip,.nav-links,.menu-btn,.tools,.filter,.ticker,.drag-hint{display:none!important}
  .nav,.filter{position:static}
  .reveal,.cut{opacity:1!important;transform:none!important}
}
@media (prefers-reduced-motion:reduce){
  *,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}
  .cut,.reveal{opacity:1!important;transform:none!important}
}
""".replace("__TORN_BOTTOM__", TORN_BOTTOM).replace("__TORN_TOP__", TORN_TOP)

import re as _re
def _min_css(c):
    c = _re.sub(r"/\*.*?\*/", "", c, flags=_re.S)
    c = _re.sub(r"\s+", " ", c)
    c = _re.sub(r"\s*([{};>])\s*", r"\1", c)
    return c.replace(";}", "}").strip()
CSS = _min_css(CSS)

# Decide antes da pintura se mostra a tela de carregamento (só na primeira visita da sessão)
LOADER_HEAD = ("<script>(function(){try{var d=document.documentElement;"
  "if(/bot|crawl|spider|slurp|lighthouse|preview|headless/i.test(navigator.userAgent))return;"
  "if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)return;"
  "if(sessionStorage.getItem('jcp-seen'))return;sessionStorage.setItem('jcp-seen','1');"
  "d.classList.add('is-loading');setTimeout(function(){d.classList.remove('is-loading')},4000);"
  "}catch(e){}})();</script>")

# ------------------------------------------------------------------
# JS
# ------------------------------------------------------------------
JS = r"""
(function(){
  var root = document.documentElement;
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var nav = document.getElementById("nav");
  var filter = document.getElementById("filter");
  var sections = document.getElementById("projetos");
  var el = document.getElementById("name"), caret = document.getElementById("caret");

  // Alturas fixas para o filtro e para as âncoras
  function setH(){
    root.style.setProperty("--nav-h", nav.offsetHeight + "px");
    root.style.setProperty("--filter-h", (filter.offsetHeight + 12) + "px");
  }
  setH(); window.addEventListener("resize", setH);
  function onScroll(){ nav.classList.toggle("scrolled", window.scrollY > 10); }
  onScroll(); window.addEventListener("scroll", onScroll, { passive: true });

  // Menu no celular
  var links = document.getElementById("nav-links"), mb = document.getElementById("menu-btn");
  var closeBtn = links.querySelector(".close-menu");
  function menu(open){
    links.classList.toggle("open", open); mb.setAttribute("aria-expanded", open ? "true" : "false"); root.style.overflow = open ? "hidden" : "";
    if(open) closeBtn.focus({ preventScroll: true });
  }
  mb.addEventListener("click", function(){ menu(true); });
  links.addEventListener("click", function(e){
    if(!links.classList.contains("open")) return;
    if(e.target.closest(".close-menu")){ menu(false); mb.focus(); }
    else if(e.target.closest("a.lnk")) menu(false);
  });
  document.addEventListener("keydown", function(e){
    if(!links.classList.contains("open")) return;
    if(e.key === "Escape"){ menu(false); mb.focus(); }
    // Com o menu aberto, o Tab dá a volta dentro dele
    if(e.key === "Tab"){
      var f = links.querySelectorAll("a, button"), first = f[0], last = f[f.length - 1];
      if(e.shiftKey && document.activeElement === first){ e.preventDefault(); last.focus(); }
      else if(!e.shiftKey && document.activeElement === last){ e.preventDefault(); first.focus(); }
    }
  });

  // Tela de carregamento: adesivos + contador, depois a folha rasga para cima
  var loader = document.getElementById("loader");
  function start(){ document.body.classList.add("ready"); runName(); }
  if(root.classList.contains("is-loading") && loader){
    var c = document.getElementById("loader-n"), n = 0, t0 = performance.now(), dur = 1300;
    (function tick(now){
      n = Math.min(100, Math.round((now - t0) / dur * 100));
      c.textContent = n + "%";
      if(n < 100) requestAnimationFrame(tick);
      else setTimeout(function(){
        loader.classList.add("out");
        setTimeout(function(){ root.classList.remove("is-loading"); loader.classList.remove("out"); start(); }, 650);
      }, 180);
    })(t0);
  } else { if(loader) loader.hidden = true; start(); }

  // Fitas: andam sozinhas e aceleram quando a página rola
  var tracks = [].slice.call(document.querySelectorAll(".ticker-track"));
  if(!reduce && tracks.length && tracks[0].animate){
    var anims = tracks.map(function(tr, i){
      return tr.animate([{ transform: "translateX(0)" }, { transform: "translateX(-50%)" }], { duration: 38000 + i * 6000, iterations: Infinity, direction: i % 2 ? "reverse" : "normal" });
    });
    var lastY = window.scrollY, boost = 0;
    window.addEventListener("scroll", function(){ boost = Math.min(7, boost + Math.abs(window.scrollY - lastY) / 40); lastY = window.scrollY; }, { passive: true });
    (function loop(){ boost *= .92; anims.forEach(function(a){ a.playbackRate = 1 + boost; }); requestAnimationFrame(loop); })();
  }

  // Aparecer ao rolar
  var io = "IntersectionObserver" in window ? new IntersectionObserver(function(es){
    es.forEach(function(en){ if(en.isIntersecting){ en.target.classList.add("in"); io.unobserve(en.target); } });
  }, { rootMargin: "0px 0px -8% 0px" }) : null;
  document.querySelectorAll(".reveal").forEach(function(el){ if(io && !reduce) io.observe(el); else el.classList.add("in"); });

  // Adesivos que dá para arrastar (descolar e colar de novo)
  document.querySelectorAll(".stat").forEach(function(s){
    var x = 0, y = 0, sx, sy, id = null;
    s.addEventListener("pointerdown", function(e){ id = e.pointerId; sx = e.clientX - x; sy = e.clientY - y; s.setPointerCapture(id); s.classList.add("dragging"); });
    s.addEventListener("pointermove", function(e){ if(e.pointerId !== id) return; x = e.clientX - sx; y = e.clientY - sy; s.style.transform = "translate(" + x + "px," + y + "px) scale(1.06)"; });
    function up(e){ if(e.pointerId !== id) return; id = null; s.classList.remove("dragging"); s.style.transform = "translate(" + x + "px," + y + "px)"; }
    s.addEventListener("pointerup", up); s.addEventListener("pointercancel", up);
  });

  // Filtros e busca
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
    sections.querySelectorAll(".reveal").forEach(function(el){ el.classList.add("in"); });
    document.getElementById("vazio").hidden = !!sections.querySelector(".section:not([hidden])");
  }
  function toTop(el, off){
    var top = el.getBoundingClientRect().top + window.scrollY - (off || 0);
    window.scrollTo({ top: top, behavior: reduce ? "auto" : "smooth" });
  }
  busca.addEventListener("input", function(){ q = norm(busca.value.trim()); refresh(); });
  sections.addEventListener("click", function(e){
    var b = e.target.closest("button[data-skill]"); if(!b) return;
    busca.value = b.dataset.skill; q = norm(b.dataset.skill);
    cat = "all";
    filter.querySelectorAll("button").forEach(function(x){ x.setAttribute("aria-pressed", x.dataset.f === "all" ? "true" : "false"); });
    refresh();
    toTop(busca, nav.offsetHeight + 16);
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
    if(active && filter.scrollWidth > filter.clientWidth){ filter.scrollLeft = active.offsetLeft - filter.clientWidth / 2 + active.offsetWidth / 2; }
    var el = target || sections;
    var off = nav.offsetHeight + filter.offsetHeight + 8;
    var top = el.getBoundingClientRect().top + window.scrollY - off;
    if(target || window.scrollY > top) toTop(el, off);
  }
  filter.addEventListener("click", function(e){ var b = e.target.closest("button"); if(b) applyFilter(b.dataset.f); });
  document.getElementById("atalhos").addEventListener("click", function(e){
    var a = e.target.closest("a[data-f]"); if(!a) return;
    e.preventDefault();
    applyFilter("all", document.getElementById(a.dataset.f));
    if(history.replaceState) history.replaceState(null, "", "#" + a.dataset.f);
  });

  // Guarda a escolha de idioma
  document.querySelectorAll(".lang a[hreflang]").forEach(function(a){
    a.addEventListener("click", function(){ try { localStorage.setItem("jcp-lang", a.dataset.lang); } catch(err){} });
  });

  // Nome: "Prado da Silva" vira "Prava", letra por letra, como recorte
  var KEEP = "Pra", FINAL = "Prava";
  function paint(t, animate){
    el.innerHTML = "";
    for(var i = 0; i < t.length; i++){
      var s = document.createElement("span"); s.className = animate ? "cut" : "";
      s.style.setProperty("--i", i); s.textContent = t[i] === " " ? "\u00a0" : t[i]; el.appendChild(s);
    }
  }
  var text = "";
  function runName(){
    text = el.textContent;
    if(reduce){ paint(FINAL, false); caret.hidden = true; return; }
    paint(text, true);
    setTimeout(erase, 1600);
  }
  function erase(){
    if(text.length > KEEP.length){ text = text.slice(0, -1); paint(text, false); setTimeout(erase, 60); }
    else setTimeout(type, 300);
  }
  function type(){
    if(text.length < FINAL.length){ text = FINAL.slice(0, text.length + 1); paint(text, false); setTimeout(type, 130); }
    else { caret.addEventListener("animationend", function(){ caret.hidden = true; }, { once: true }); caret.classList.add("done"); }
  }
})();
""".strip()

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

def li(i, lang):
    return 0 if lang == "pt" else 1

def link_of(p, k):
    return p["url"][k] if isinstance(p["url"], tuple) else p["url"]

def cat_style(cid):
    c = next(x for x in CATEGORIES if x["id"] == cid)
    fg = "#FFFDF8" if cid in LIGHT_TEXT else "var(--ink)"
    return f'--c:var({c["color"]});--bg:var({c["color"]});--fg:{fg}'

BLOG_HOSTS = ("tumblr.com", "medium.com", "wordpress.com", "design.blog", "instagram.com", "facebook.com")
def kind(p):
    if p["cat"] == "livro": return "livro"
    link = p["url"][0] if isinstance(p["url"], tuple) else p["url"]
    if link and any(h in link for h in BLOG_HOSTS): return "blog"
    return "site"

def render_card(p, lang):
    u = UI[lang]; k = li(None, lang)
    name, desc = p["name"][k], p["desc"][k]
    link = link_of(p, k)
    if link:
        title = f'<a href="{e(link)}" target="_blank" rel="noopener">{e(name)} <span class="arrow" aria-hidden="true">↗</span></a>'
        url = f'<span class="url">{e(host(link).rstrip("/"))}</span>'
    else:
        title, url = e(name), f'<span class="url">{e(u[p["status"]] if p["status"] else "")}</span>'
    cls = "card is-wip" if p["status"] else "card"
    sk = "".join(f'<li><button type="button" data-skill="{e(SKILL_NAMES[x][k])}" title="{e(u["skill_title"])}">{e(SKILL_NAMES[x][k])}</button></li>' for x in p["skills"])
    skills = (f'<details class="skills"><summary>{e(u["skills_label"])} <span class="n">{len(p["skills"])}</span></summary>'
              f'<ul>{sk}</ul></details>') if sk else ""
    return f'<li data-kind="{kind(p)}"><article class="{cls}"><h3>{title}</h3><p>{e(desc)}</p>{skills}{url}</article></li>'

def count_label(n, lang):
    u = UI[lang]
    return f'{n} {u["project_one"] if n == 1 else u["project_many"]}'

ROTS = [-2.5, 1.8, -1.2, 2.6, -1.8, 1.1, -2.2, 2.0, -.8, 1.5, -1.5]

def render_body(lang, links):
    u = UI[lang]; k = li(None, lang)
    pt_cur = "true" if lang == "pt" else "false"
    en_cur = "true" if lang == "en" else "false"
    lang_nav = (f'<nav class="lang" aria-label="{e(u["lang_label"])}">'
                f'<a href="{links["pt"]}" hreflang="pt-BR" lang="pt-BR" data-lang="pt" aria-current="{pt_cur}">PT</a>'
                f'<a href="{links["en"]}" hreflang="en-AU" lang="en-AU" data-lang="en" aria-current="{en_cur}">EN</a></nav>')
    socials = "".join(f'<li><a href="{e(h)}" target="_blank" rel="noopener me">{e(n)}</a></li>' for n, h in SOCIALS)
    stats = "".join(f'<li class="stat stat-{i+1}"><b>{e(a)}</b>{e(b)}</li>' for i, (a, b) in enumerate(u["stats"]))

    # adesivos da tela de carregamento
    pile = [("design", -12, -30, -14), ("ia", 18, -8, 9), ("inter", -22, 22, -6), ("pens", 20, 34, 12), ("livro", -4, 4, -3), ("cur", 6, -44, 7)]
    stickers = "".join(
        f'<span style="background:var({next(c for c in CATEGORIES if c["id"] == cid)["color"]});color:{"#FFFDF8" if cid in LIGHT_TEXT else "var(--ink)"};'
        f'--x:{x}px;--y:{y}px;--r:{r}deg;--d:{i * 170}ms">{e(next(c for c in CATEGORIES if c["id"] == cid)[lang][1] or next(c for c in CATEGORIES if c["id"] == cid)[lang][0])}</span>'
        for i, (cid, x, y, r) in enumerate(pile))

    ticker_words = "".join(f"<span>{e(w)}</span>" for w in u["ticker"])
    cats = [c for c in CATEGORIES if c.get("menu", True)]
    tiles = "".join(
        f'<li class="reveal"><a class="sheet-tile" href="#{c["id"]}" data-f="{c["id"]}" style="{cat_style(c["id"])};--rot:{ROTS[i % len(ROTS)]}deg">'
        f'<i class="tape" aria-hidden="true"></i><b>{e(c[lang][0])}</b><small>{e(u["project_many"])}<span>{len(ordered(c["id"]))}</span></small></a></li>'
        for i, c in enumerate(cats))

    chips = f'<button type="button" data-f="all" aria-pressed="true">{e(u["all"])}</button>' + "".join(
        f'<button type="button" data-f="{c["id"]}" aria-pressed="false" aria-controls="{c["id"]}" style="--dot:var({c["color"]})"'
        + (f' title="{e(c[lang][0])}"' if c[lang][1] else "")
        + f'><i aria-hidden="true"></i>{e(c[lang][1] or c[lang][0])}</button>'
        for c in cats)

    secs = []
    for c in CATEGORIES:
        items = ordered(c["id"])
        if not items: continue
        secs.append(
          f'<section class="section" id="{c["id"]}" data-cat="{c["id"]}" style="{cat_style(c["id"])}" aria-labelledby="h-{c["id"]}">'
          f'<div class="sec-head reveal"><div><h2 id="h-{c["id"]}">{e(c[lang][0])}</h2><p>{e(c[lang][2])}</p></div>'
          f'<span class="count" data-one="{e(u["project_one"])}" data-many="{e(u["project_many"])}">{count_label(len(items), lang)}</span></div>'
          f'<ul class="grid">{"".join(render_card(p, lang) for p in items)}</ul></section>')
    d = LAST_UPDATED
    tag = e(u["tagline"])
    first, _, rest = tag.partition(",")
    tagline = f'<mark>{first}</mark>,{rest}' if rest else tag

    return f"""<a class="skip" href="#projetos">{e(u["skip"])}</a>
<div class="loader" id="loader" aria-hidden="true"><div class="loader-inner"><div class="loader-pile">{stickers}</div>
<div class="loader-count"><span id="loader-n">0%</span><small>{e(u["loading"])}</small></div></div></div>
<header class="nav" id="nav"><div class="wrap">
  <a class="logo" href="#top"><img src="{links["img"]}avatar.webp" alt="" width="38" height="38">Julio Cesar Prava</a>
  <button class="menu-btn" id="menu-btn" type="button" aria-expanded="false" aria-controls="nav-links">{e(u["menu"])}</button>
  <ul class="nav-links" id="nav-links">
    <li><a class="lnk" href="#todos">{e(u["nav_projects"])}</a></li>
    <li><a class="lnk" href="#contato">{e(u["nav_contact"])}</a></li>
    <li>{lang_nav}</li>
    <li><button class="menu-btn close-menu" type="button">{e(u["close"])}</button></li>
  </ul>
</div></header>
<main id="top">
<section class="hero"><div class="wrap">
  <div class="intro">
    <p class="hello">{e(u["hello"])}</p>
    <h1><span class="sr-only">Julio Cesar Prava</span><span aria-hidden="true"><span class="strip">Julio Cesar</span><br><span class="strip"><span id="name">Prado da Silva</span><span class="caret" id="caret"></span></span></span></h1>
    <p class="tagline">{tagline}</p>
    <p class="bio">{e(u["bio"])}</p>
    <ul class="socials" aria-label="{e(u["socials"])}">{socials}</ul>
  </div>
  <figure class="collage">
    <span class="board" aria-hidden="true"></span>
    <span class="me"><img src="{links["img"]}avatar.webp" alt="{e(u["avatar_alt"])}" width="444" height="520" fetchpriority="high" decoding="async"></span>
    <i class="tape t1" aria-hidden="true"></i><i class="tape t2" aria-hidden="true"></i>
    <ul class="stats">{stats}</ul>
    <figcaption class="drag-hint" aria-hidden="true">{e(u["drag_hint"])}</figcaption>
  </figure>
</div></section>
<div class="ticker" aria-hidden="true"><div class="ticker-track">{ticker_words}{ticker_words}</div></div>
<div class="ticker alt" aria-hidden="true"><div class="ticker-track">{"".join(f"<span>{e(w)}</span>" for w in [u["lead"]])*4}</div></div>

<section class="block" aria-labelledby="h-cats"><div class="wrap">
  <div class="block-head"><h2 id="h-cats">{e(u["cats_title"])}</h2><span class="note">{e(u["cats_note"])}</span></div>
  <ul class="sheets" id="atalhos" aria-label="{e(u["shortcuts"])}">{tiles}</ul>
</div></section>

<section class="block" id="todos" aria-labelledby="h-all"><div class="wrap">
  <div class="block-head"><h2 id="h-all">{e(u["projects_title"])}</h2><span class="note">{e(u["projects_note"])}</span></div>
  <div class="tools">
    <div class="search" role="search"><label class="sr-only" for="busca">{e(u["search_label"])}</label><input type="search" id="busca" placeholder="{e(u["search_ph"])}" autocomplete="off" spellcheck="false"></div>
    <nav class="kinds" id="kinds" aria-label="{e(u["kinds_label"])}">{"".join(f'<button type="button" data-k="{kk}" aria-pressed="{"true" if kk == "all" else "false"}">{e(n)}</button>' for kk, n in u["kinds"])}</nav>
  </div>
  <nav class="filter" id="filter" aria-label="{e(u["filter_label"])}">{chips}</nav>
  <div id="projetos">{"".join(secs)}<p class="empty" id="vazio" role="status" hidden>{e(u["empty"])}</p></div>
</div></section>

<section class="invite" id="contato" aria-labelledby="h-invite"><div class="wrap">
  <div><span class="note">{e(u["invite_note"])}</span><h2 id="h-invite">{e(u["invite_title"])}</h2><p>{e(u["invite_text"])}</p></div>
  <div class="invite-actions">
    <a class="btn btn-dark" href="https://instagram.com/sencientista" target="_blank" rel="noopener">{e(u["invite_ig"])}</a>
    <a class="btn btn-line" href="https://linkedin.com/in/juliocesarprava" target="_blank" rel="noopener">{e(u["invite_li"])}</a>
  </div>
  <span class="sticker" aria-hidden="true">Made in<br>Brisbane</span>
</div></section>
</main>
<footer><div class="wrap">
  <span>© {d.year} Julio Cesar Prava · {e(u["place"])} · {e(u["rights"])}</span>
  <span><a href="{links["privacy"]}">{e(u["privacy"])}</a> · {e(u["updated"])}: <time datetime="{d.isoformat()}">{fmt_date(d, lang)}</time></span>
</div></footer>
<script>{JS}</script>"""

def json_ld(lang, url):
    u = UI[lang]
    data = {
      "@context": "https://schema.org", "@type": "ProfilePage", "url": url, "name": u["seo_title"],
      "description": u["seo_desc"], "inLanguage": u["html_lang"], "dateModified": LAST_UPDATED.isoformat(),
      "mainEntity": {
        "@type": "Person", "@id": SITE_URL + "/#julio", "name": "Julio Cesar Prava",
        "alternateName": "Julio Cesar Prado da Silva", "jobTitle": u["job"], "image": SITE_URL + "/" + OG_IMAGE[lang],
        "url": SITE_URL + "/", "homeLocation": {"@type": "Place", "name": "Brisbane, Queensland, Australia"},
        "nationality": {"@type": "Country", "name": "Brazil"}, "knowsLanguage": ["pt-BR", "en"],
        "knowsAbout": ["Graphic design", "Prepress", "Artificial intelligence", "Critical thinking", "Veganism", "Study abroad in Australia"],
        "sameAs": SAME_AS,
      },
    }
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"

ICONS = '''<link rel="icon" href="/favicon.png" type="image/png" sizes="64x64">
<link rel="icon" href="/icon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/manifest.webmanifest">'''

NOSCRIPT = '<noscript><style>.menu-btn,.caret,.filter,.kinds,.search,.loader{display:none!important}.reveal,.cut{opacity:1!important;transform:none!important}</style></noscript>'

FONTS = '''<link rel="preconnect" href="https://api.fontshare.com" crossorigin>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
'''
_FONT_CSS = ("https://api.fontshare.com/v2/css?f[]=satoshi@500,700,900&amp;display=swap",
             "https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&amp;display=swap")
# Não seguram a página: se um dos servidores demorar, o texto já aparece com a fonte reserva
FONTS += "\n".join(f'<link rel="stylesheet" href="{h}" media="print" onload="this.media=\'all\'">' for h in _FONT_CSS)
FONTS += "\n<noscript>" + "".join(f'<link rel="stylesheet" href="{h}">' for h in _FONT_CSS) + "</noscript>"

THEME = "#F1EFE8"
# Nome novo a cada visual: as redes guardam a imagem antiga pelo endereço
OG_IMAGE = {"pt": "og-colagem.png", "en": "og-colagem-en.png"}
OG_ALT = {
  "pt": "Colagem em papel com o nome Julio Cesar Prava e a ilustração dele: cabelo preto, bigode, barba castanha e moletom azul",
  "en": "Paper collage with the name Julio Cesar Prava and his illustration: black hair, moustache, brown beard and a blue hoodie",
}

def head_common(lang, extra=""):
    return f"""{FONTS}
{NOSCRIPT}
<style>
{CSS}
</style>{extra}"""

def page_github(lang):
    u = UI[lang]
    url = SITE_URL + ("/" if lang == "pt" else "/en/")
    links = {"pt": "/", "en": "/en/", "img": "/", "privacy": "/privacidade/" if lang == "pt" else "/en/privacy/"}
    other = "/en/" if lang == "pt" else "/"
    return f"""<!doctype html>
<html lang="{u["html_lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(u["seo_title"])}</title>
<meta name="description" content="{e(u["seo_desc"])}">
<meta name="author" content="Julio Cesar Prava">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="{THEME}">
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
<meta property="og:image" content="{SITE_URL}/{OG_IMAGE[lang]}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(OG_ALT[lang])}">
<meta property="og:locale" content="{u["og_locale"]}">
<meta property="og:locale:alternate" content="{UI["en" if lang == "pt" else "pt"]["og_locale"]}">
<meta property="profile:first_name" content="Julio Cesar">
<meta property="profile:last_name" content="Prava">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(u["seo_title"])}">
<meta name="twitter:description" content="{e(u["seo_desc"])}">
<meta name="twitter:image" content="{SITE_URL}/{OG_IMAGE[lang]}">
{lang_detect_script(lang, other)}
{LOADER_HEAD}
{head_common(lang)}
{json_ld(lang, url)}
</head>
<body>
{render_body(lang, links)}
</body>
</html>
"""

def page_preview(lang):
    if lang == "pt":
        links = {"pt": "index.html", "en": "en/index.html", "img": "", "privacy": "privacidade/index.html"}
        other = "en/index.html"
    else:
        links = {"pt": "../index.html", "en": "index.html", "img": "../", "privacy": "privacy/index.html"}
        other = "../index.html"
    return f"""<!doctype html>
<html lang="{UI[lang]["html_lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Julio Cesar Prava</title>
<meta name="description" content="{e(UI[lang]["seo_desc"])}">
{lang_detect_script(lang, other)}
{LOADER_HEAD}
{head_common(lang)}
</head>
<body>
{render_body(lang, links)}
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
<meta name="theme-color" content="{THEME}">
{ICONS}
{head_common("pt", '''
<style>.nf{{min-height:82vh;display:grid;place-items:center;text-align:center;padding:24px}}
.nf h1{{font:900 clamp(90px,20vw,220px)/.85 var(--font-display);letter-spacing:-.06em;margin:0 0 8px;display:inline-block;background:var(--yellow);padding:0 .1em;transform:rotate(-3deg);box-shadow:var(--shadow)}}
.nf p{{font:400 26px/1.2 var(--font-serif);font-style:italic;color:var(--muted);margin:18px 0 28px}}
.nf .btn{{margin:6px}}</style>'''.replace("{{", "{").replace("}}", "}"))}
</head>
<body>
<main class="nf"><div>
<h1>404</h1>
<p>Esta página foi recortada. <span lang="en-AU">This page got cut out.</span></p>
<p><a class="btn btn-dark" href="/">Ver projetos</a> <a class="btn btn-line" href="/en/" lang="en-AU">See projects</a></p>
</div></main>
<footer><div class="wrap"><span>© {LAST_UPDATED.year} Julio Cesar Prava</span><span><a href="/privacidade/">Privacidade</a> · <a href="/en/privacy/" lang="en-AU">Privacy</a></span></div></footer>
</body>
</html>
"""
PRIVACY_BODY = {
  "pt": """<p>Este é um site pessoal e estático, que apenas mostra os meus projetos. Não há cadastro, formulário, comentários, anúncios nem ferramentas de análise ou rastreamento.</p>
<h2>O que fica salvo no seu aparelho</h2>
<p>O site guarda uma preferência no armazenamento local do navegador (<code>localStorage</code>): o idioma escolhido, português ou inglês, para abrir a versão certa na próxima visita. Também anota, só durante a visita (<code>sessionStorage</code>), que a animação de abertura já foi mostrada. Esse dado não sai do seu aparelho e você pode apagá-lo limpando os dados do site no navegador. O site não usa cookies.</p>
<h2>Serviços de terceiros</h2>
<ul>
<li><strong>GitHub Pages</strong> hospeda o site. Como qualquer servidor, ele recebe o endereço IP e dados técnicos do navegador para entregar a página e proteger o serviço. Veja a <a href="https://docs.github.com/pt/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">declaração de privacidade do GitHub</a>.</li>
<li><strong>Fontshare</strong> (Indian Type Foundry) e <strong>Google Fonts</strong> fornecem as fontes do site, então o seu navegador faz um pedido aos servidores deles ao abrir a página. Veja a <a href="https://www.fontshare.com/terms" rel="noopener">página do Fontshare</a> e a <a href="https://developers.google.com/fonts/faq/privacy" rel="noopener">política do Google Fonts</a>.</li>
</ul>
<p>Os links dos cards levam a outros sites, cada um com a sua própria política de privacidade.</p>
<h2>Contato</h2>
<p>Dúvidas sobre privacidade: fale comigo pelo <a href="https://instagram.com/sencientista" rel="noopener">Instagram</a> ou pelo <a href="https://linkedin.com/in/juliocesarprava" rel="noopener">LinkedIn</a>.</p>""",
  "en": """<p>This is a personal, static website that simply shows my projects. There's no sign-up, no forms, no comments, no ads and no analytics or tracking tools.</p>
<h2>What's stored on your device</h2>
<p>The site keeps one preference in your browser's local storage (<code>localStorage</code>): the language you picked, Portuguese or English, so the right version opens next time. It also notes, for the current visit only (<code>sessionStorage</code>), that the opening animation has already played. It never leaves your device, and you can delete it by clearing this site's data in your browser. The site doesn't use cookies.</p>
<h2>Third-party services</h2>
<ul>
<li><strong>GitHub Pages</strong> hosts the site. Like any web server, it receives your IP address and technical browser details to deliver the page and keep the service secure. See <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">GitHub's privacy statement</a>.</li>
<li><strong>Fontshare</strong> (Indian Type Foundry) and <strong>Google Fonts</strong> serve the site's fonts, so your browser makes a request to their servers when the page loads. See <a href="https://www.fontshare.com/terms" rel="noopener">Fontshare's terms</a> and the <a href="https://developers.google.com/fonts/faq/privacy" rel="noopener">Google Fonts privacy FAQ</a>.</li>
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
<meta name="theme-color" content="{THEME}">
<link rel="canonical" href="{SITE_URL}{path}">
<link rel="alternate" hreflang="pt-BR" href="{SITE_URL}/privacidade/">
<link rel="alternate" hreflang="en-AU" href="{SITE_URL}/en/privacy/">
<link rel="alternate" hreflang="en" href="{SITE_URL}/en/privacy/">
<link rel="alternate" hreflang="x-default" href="{SITE_URL}/privacidade/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Julio Cesar Prava">
<meta property="og:title" content="{e(u["privacy_seo"])}">
<meta property="og:description" content="{e(u["privacy_desc"])}">
<meta property="og:url" content="{SITE_URL}{path}">
<meta property="og:image" content="{SITE_URL}/{OG_IMAGE[lang]}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(OG_ALT[lang])}">
<meta property="og:locale" content="{u["og_locale"]}">
<meta property="og:locale:alternate" content="{UI["en" if lang == "pt" else "pt"]["og_locale"]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(u["privacy_seo"])}">
<meta name="twitter:description" content="{e(u["privacy_desc"])}">
<meta name="twitter:image" content="{SITE_URL}/{OG_IMAGE[lang]}">
{ICONS}
{head_common(lang)}
</head>
<body class="legal">
<a class="skip" href="#conteudo">{"Pular para o conteúdo" if lang == "pt" else "Skip to content"}</a>
<div class="wrap">
  <nav class="topbar" aria-label="{e(u["lang_label"])}">
    <a class="logo" href="{home}"><img src="/avatar.webp" alt="" width="38" height="38">Julio Cesar Prava</a>
    <div class="lang">
      <a href="/privacidade/" hreflang="pt-BR" lang="pt-BR" aria-current="{"true" if lang == "pt" else "false"}">PT</a>
      <a href="/en/privacy/" hreflang="en-AU" lang="en-AU" aria-current="{"true" if lang == "en" else "false"}">EN</a>
    </div>
  </nav>
  <main id="conteudo">
    <article>
      <i class="tape" aria-hidden="true"></i>
      <h1>{e(u["privacy_title"])}</h1>
      <p>{e(u["updated"])}: <time datetime="{d.isoformat()}">{fmt_date(d, lang)}</time></p>
      {PRIVACY_BODY[lang]}
      <p><a class="btn btn-dark" href="{home}">{e(u["back"])}</a></p>
    </article>
  </main>
</div>
<footer><div class="wrap"><span>© {d.year} Julio Cesar Prava · {e(u["place"])} · {e(u["rights"])}</span></div></footer>
</body>
</html>
"""

MANIFEST = {
  "name": "Julio Cesar Prava · Projetos",
  "short_name": "Julio Prava",
  "start_url": "/",
  "display": "standalone",
  "background_color": THEME,
  "theme_color": THEME,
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
    alt_priv = (f'<xhtml:link rel="alternate" hreflang="pt-BR" href="{SITE_URL}/privacidade/"/>'
                f'<xhtml:link rel="alternate" hreflang="en-AU" href="{SITE_URL}/en/privacy/"/>'
                f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL}/privacidade/"/>')
    urls = "".join(f"<url><loc>{SITE_URL}{p}</loc><lastmod>{d}</lastmod>{alt}</url>" for p in ("/", "/en/")) + "".join(f"<url><loc>{SITE_URL}{p}</loc><lastmod>{d}</lastmod>{alt_priv}</url>" for p in ("/privacidade/", "/en/privacy/"))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
            f"{urls}</urlset>\n")

def llms_txt():
    """Resumo em texto simples, em inglês, tirado dos mesmos dados dos cards."""
    out = ["# Julio Cesar Prava", "", "> " + UI["en"]["seo_desc"], "",
           f"- [English]({SITE_URL}/en/)", f"- [Português]({SITE_URL}/)"]
    for c in CATEGORIES:
        items = [p for p in ordered(c["id"]) if link_of(p, 1)]
        if items:
            out += ["", "## " + c["en"][0], ""] + [f'- [{p["name"][1]}]({link_of(p, 1)}): {p["desc"][1]}' for p in items]
    return "\n".join(out) + "\n"

# ------------------------------------------------------------------
# IMAGENS (compartilhamento e ícones), geradas a partir do avatar
# ------------------------------------------------------------------
def _png(im, path):
    from PIL import Image
    im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(path, optimize=True)

def make_images(out):
    from PIL import Image, ImageDraw, ImageFont
    av = Image.open(os.path.join(ROOT, "assets", "avatar.webp")).convert("RGBA")
    def font_path(*paths): return next((p for p in paths if os.path.exists(p)), None)
    win = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    bold = font_path(os.path.join(win, "seguibl.ttf"), os.path.join(win, "ariblk.ttf"), "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    serif = font_path(os.path.join(win, "georgiai.ttf"), "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf") or bold
    face = av.crop((40, 0, av.width - 40, av.width - 80))
    for size, name, scale in ((64, "favicon.png", .92), (180, "apple-touch-icon.png", .92), (192, "icon-192.png", .92),
                              (512, "icon-512.png", .92), (512, "icon-512-maskable.png", .72)):
        bg = Image.new("RGBA", (size, size), "#FFE14A")
        k = size * scale / max(face.size)
        f = face.resize((round(face.width * k), round(face.height * k)), Image.LANCZOS)
        bg.paste(f, ((size - f.width) // 2, size - f.height), f)
        _png(bg.convert("RGB"), os.path.join(out, name))
    if not bold:
        print("aviso: nenhuma fonte encontrada; imagens de compartilhamento mantidas como estão")
        return
    for lang, hello, tagline in (("pt", "G'DAY, EU SOU", UI["pt"]["tagline"]), ("en", "G'DAY, I'M", UI["en"]["tagline"])):
        og = Image.new("RGB", (1200, 630), "#F1EFE8")
        d = ImageDraw.Draw(og)
        def paste(im, xy, rot):
            im = im.rotate(rot, expand=True, resample=Image.BICUBIC); og.paste(im, xy, im)
        # papel kraft e folha azul atrás do avatar
        paste(Image.new("RGBA", (470, 520), "#D9C3A0"), (680, 50), 4)
        paste(Image.new("RGBA", (330, 360), "#2F3DFF"), (790, 110), -6)
        # faixa amarela + nome em tiras de papel
        fnt = ImageFont.truetype(bold, 26)
        tag = Image.new("RGBA", (int(d.textlength(hello, font=fnt)) + 40, 52), "#FFE14A")
        ImageDraw.Draw(tag).text((20, 26), hello, font=fnt, fill="#141414", anchor="lm")
        paste(tag, (80, 84), 2)
        fnt = ImageFont.truetype(bold, 98)
        for i, (txt, y, rot) in enumerate((("Julio Cesar", 160, 1.2), ("Prava", 292, -1.4))):
            strip = Image.new("RGBA", (int(d.textlength(txt, font=fnt)) + 44, 122), "#FFFDF8")
            ImageDraw.Draw(strip).text((22, 94), txt, font=fnt, fill="#141414", anchor="ls")
            paste(strip, (70 + i * 40, y), rot)
        d.text((86, 450), tagline, font=ImageFont.truetype(serif, 38), fill="#55524B")
        for i, c in enumerate(["#FF5317", "#2F3DFF", "#35C17E", "#FF8CC2", "#FFE14A", "#86CDF7", "#141414"]):
            d.ellipse((90 + i * 58, 530, 132 + i * 58, 572), fill=c, outline="#141414", width=3)
        a = av.copy(); a.thumbnail((430, 500))
        og.paste(a, (1150 - a.width - 40, 630 - a.height), a)
        _png(og, os.path.join(out, OG_IMAGE[lang]))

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
    write(os.path.join(dist, "llms.txt"), llms_txt())
    write(os.path.join(dist, "CNAME"), "meusprojetos.biblioverse.org\n")
    shutil.copy(os.path.join(ROOT, "assets", "avatar.webp"), dist)
    make_images(dist)
    write(os.path.join(prev, "index.html"), page_preview("pt"))
    write(os.path.join(prev, "en", "index.html"), page_preview("en"))
    write(os.path.join(prev, "privacidade", "index.html"), page_privacy("pt"))
    write(os.path.join(prev, "en", "privacy", "index.html"), page_privacy("en"))
    shutil.copy(os.path.join(ROOT, "assets", "avatar.webp"), prev)
    print("ok:", dist)

if __name__ == "__main__":
    main()
