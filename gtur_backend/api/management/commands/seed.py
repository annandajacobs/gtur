from django.core.management.base import BaseCommand
from api.models import Categoria, Lugar, Passeio, Foto


class Command(BaseCommand):
    help = 'Popula o banco com dados iniciais'

    def handle(self, *args, **kwargs):
        self.stdout.write('Iniciando seed...')

        praia, _ = Categoria.objects.get_or_create(nome='Praias')
        lazer, _ = Categoria.objects.get_or_create(nome='Lazer')
        cultura, _ = Categoria.objects.get_or_create(nome='Passeios Culturais')
        nossos_passeios, _ = Categoria.objects.get_or_create(nome='Nossos Passeios')
        self.stdout.write('✓ Categorias criadas')

        lugares_praias = [
            {
                'nome': 'Praia de Pajuçara',
                'descricao': 'Uma das praias mais famosas de Maceió, conhecida por suas águas calmas e cristalinas. É o ponto de partida para passeios de jangada às piscinas naturais a 2km da costa.',
                'endereco': '',
                'latitude': -9.668599,
                'longitude': -35.713393,
                'fotos': [
                    'lugares/praias/pajucara/pajucara.webp',
                    'lugares/praias/pajucara/pajucara1.webp',
                    'lugares/praias/pajucara/pajucara2.webp',
                    'lugares/praias/pajucara/pajucara3.webp',
                    'lugares/praias/pajucara/pajucara4.webp',
                    'lugares/praias/pajucara/pajucara5.webp',
                ]
            },
            {
                'nome': 'Praia de Ponta Verde',
                'descricao': 'Considerada uma das melhores praias urbanas de Maceió, com águas calmas de um azul caribenho. Na maré muito baixa, forma-se o famoso "Caminho de Moisés".',
                'endereco': '',
                'latitude': -9.663836,
                'longitude': -35.705283,
                'fotos': [
                    'lugares/praias/ponta-verde/ponta-verde.webp',
                    'lugares/praias/ponta-verde/ponta-verde1.webp',
                    'lugares/praias/ponta-verde/ponta-verde2.webp',
                    'lugares/praias/ponta-verde/ponta-verde3.webp',
                    'lugares/praias/ponta-verde/ponta-verde4.webp',
                    'lugares/praias/ponta-verde/ponta-verde5.webp',
                    'lugares/praias/ponta-verde/ponta-verde6.webp',
                    'lugares/praias/ponta-verde/ponta-verde7.webp'
                ]
            },
            {
                'nome': 'Praia de Jatiúca',
                'descricao': 'Praia urbana de Maceió conhecida por suas ondas mais fortes, ideal para a prática de surfe. É sede de campeonatos de surf durante todo o ano.',
                'endereco': '',
                'latitude': -9.649719,
                'longitude': -35.699656,
                'fotos': [
                    'lugares/praias/jatiuca/jatiuca.webp',
                    'lugares/praias/jatiuca/jatiuca1.webp',
                    'lugares/praias/jatiuca/jatiuca3.webp',
                    'lugares/praias/jatiuca/jatiuca4.webp',
                    'lugares/praias/jatiuca/jatiuca5.webp'
                    ]
            },
            {
                'nome': 'Praia de Cruz das Almas',
                'descricao': 'Localizada na região central de Maceió, tem ondas fortes e é muito procurada para a prática de surfe.',
                'endereco': '',
                'latitude': -9.633183,
                'longitude': -35.696704,
                'fotos': [
                    'lugares/praias/cruz-das-almas/cruz-das-almas.webp',
                    'lugares/praias/cruz-das-almas/cruz-das-almas1.webp',
                    'lugares/praias/cruz-das-almas/cruz-das-almas2.webp',
                    'lugares/praias/cruz-das-almas/cruz-das-almas3.webp',
                    'lugares/praias/cruz-das-almas/cruz-das-almas4.webp'
                    ]
            },
            {
                'nome': 'Praia da Sereia',
                'descricao': 'Praia urbana protegida por uma barreira de corais que forma uma piscina natural. Possui uma escultura com a figura mítica de uma sereia fincada num recife natural.',
                'endereco': 'Rua Jaime de Altavila, Riacho Doce, Maceió - AL',
                'latitude': -9.564305,
                'longitude': -35.644824,
                'fotos': [
                    'lugares/praias/praia-da-sereia/praia-da-sereia.webp',
                    'lugares/praias/praia-da-sereia/praia-da-sereia1.webp',
                    'lugares/praias/praia-da-sereia/praia-da-sereia2.webp',
                    'lugares/praias/praia-da-sereia/praia-da-sereia3.webp',
                    'lugares/praias/praia-da-sereia/praia-da-sereia4.webp'
                    ]
            },
            {
                'nome': 'Praia de Guaxuma',
                'descricao': 'Praia mais isolada do centro da cidade, com uma faixa de areia dourada e mar agitado. Ideal para quem gosta de privacidade.',
                'endereco': '',
                'latitude': -9.592739,
                'longitude': -35.668874,
                'fotos': [
                    'lugares/praias/guaxuma/guaxuma.webp',
                    'lugares/praias/guaxuma/guaxuma1.webp',
                    'lugares/praias/guaxuma/guaxuma2.webp',
                    'lugares/praias/guaxuma/guaxuma3.webp'
                    ]
            },
            {
                'nome': 'Praia de Garça Torta',
                'descricao': 'Praia com clima de vila de pescadores. Ideal para quem busca tranquilidade longe da muvuca.',
                'endereco': '',
                'latitude': -9.584967,
                'longitude': -35.661193,
                'fotos': [
                    'lugares/praias/garca-torta/garca-torta.webp',
                    'lugares/praias/garca-torta/garca-torta1.webp',
                    'lugares/praias/garca-torta/garca-torta2.webp',
                    'lugares/praias/garca-torta/garca-torta3.webp',
                    'lugares/praias/garca-torta/garca-torta4.webp',
                    'lugares/praias/garca-torta/garca-torta5.webp'
                    ]
            },
            {
                'nome': 'Praia de Pratagy',
                'descricao': 'Praia tranquila localizada no litoral norte de Maceió, conhecida por seu resort homônimo. Oferece águas calmas e ambiente familiar, ideal para quem busca relaxamento. É uma das praias mais desertas da região, perfeita para descanso.',
                'endereco': '',
                'latitude': -9.55076,
                'longitude': -35.629742,
                'fotos': [
                    'lugares/praias/pratagi/pratagi1.webp',
                    'lugares/praias/pratagi/pratagi2.webp',
                    'lugares/praias/pratagi/pratagi3.webp',
                    'lugares/praias/pratagi/pratagi4.webp',
                    'lugares/praias/pratagi/pratagi5.webp'
                ]
            },
            {
                'nome': 'Praia de Jacarecica',
                'descricao': 'Praia urbana com ondas fortes, ideal para a prática de surfe. É uma praia menos movimentada que as centrais, mas possui boa estrutura com barracas e restaurantes. O mar mais agitado atrai praticantes de esportes aquáticos.',
                'endereco': '',
                'latitude': -9.61545,
                'longitude': -35.687889,
                'fotos': [
                    'lugares/praias/jacarecica/jacarecica.webp',
                    'lugares/praias/jacarecica/jacarecica2.webp',
                    'lugares/praias/jacarecica/jacarecica3.webp',
                    'lugares/praias/jacarecica/jacarecica4.webp'
                ]
            },
            {
                'nome': 'Praia do Francês',
                'descricao': 'A Praia do Francês, localizada em Marechal Deodoro (a apenas 20-30 km de Maceió, AL), é famosa por suas águas cristalinas e recifes. O lado esquerdo é protegido por corais, formando piscinas naturais ideais para famílias, enquanto o lado direito, com ondas fortes, atrai surfistas. Oferece excelente gastronomia, quiosques, beach clubs e passeios de barco.',
                'endereco': '',
                'latitude': -9.769909,
                'longitude': -35.840032,
                'fotos': [
                    'lugares/praias/frances/frances.webp',
                    'lugares/praias/frances/frances1.webp',
                    'lugares/praias/frances/frances2.webp',
                    'lugares/praias/frances/frances3.webp',
                    'lugares/praias/frances/frances4.webp'
                ]
            },
        ]

        for dados in lugares_praias:
            fotos = dados.pop('fotos')
            lugar, created = Lugar.objects.get_or_create(
                nome=dados['nome'],
                defaults={**dados, 'categoria': praia}
            )
            if created:
                for caminho in fotos:
                    Foto.objects.create(lugar=lugar, caminho=caminho)

        lugares_cultura = [
            {
                'nome': 'Museu Théo Brandão',
                'descricao': 'É a maior referência cultural popular alagoana. O Museu Théo Brandão proporciona aos seus visitantes uma verdadeira viagem pelas tradições e costumes da região. Por lá você encontra fotografias, cordel, livros, filmes, gravações históricas de manifestações de cultura popular, discos clássicos e mais!',
                'endereco': 'Av. da Paz, 1490 - Centro, Maceió - AL, 57030-440',
                'latitude': -9.669544,
                'longitude': -35.732612,
                'fotos': [
                    'lugares/cultura/museu-theo/theo1.webp',
                    'lugares/cultura/museu-theo/theo2.webp',
                    'lugares/cultura/museu-theo/theo3.webp',
                    'lugares/cultura/museu-theo/theo4.webp',
                    'lugares/cultura/museu-theo/theo5.webp',
                    'lugares/cultura/museu-theo/theo6.webp'
                ]
            },
            {
                'nome': 'Catedral Metropolitana de Maceió',
                'descricao': 'Fundada em 1859, é uma das maiores provas do multiculturalismo brasileiro. A arquitetura conta com estilos que vão do neo clássico ao moderno.',
                'endereco': 'Praça Dom Pedro ll, s/n - Centro, Maceió, Brazil 57030-170',
                'latitude': -9.665371,
                'longitude': -35.735628,
                'fotos': [
                    'lugares/cultura/catedral/catedral.webp',
                    'lugares/cultura/catedral/catedral1.webp',
                    'lugares/cultura/catedral/catedral2.webp',
                    'lugares/cultura/catedral/catedral3.webp',
                    'lugares/cultura/catedral/catedral4.webp'
                    ]
            },
            {
                'nome': 'Praça dos Martírios',
                'descricao': 'Em seu entorno está o Palácio Floriano Peixoto, antiga sede do governo estadual.',
                'endereco': 'R. Barão de Maceió, 57020-050 - Centro, Maceió - AL',
                'latitude': -9.660213,
                'longitude': -35.739029,
                'fotos': [
                    'lugares/cultura/marti/marti1_1.webp',
                    'lugares/cultura/marti/marti1_2.webp',
                    'lugares/cultura/marti/marti1_3.webp',
                    'lugares/cultura/marti/marti1_4.webp'
                    ]
            },
            {
                'nome': 'Igreja Bom Jesus dos Martírios',
                'descricao': 'Inaugurada em 1880, junto ao Largo dos Martírios, que viria a se tornar a Praça dos Martírios.',
                'endereco': 'Rua do Sol, 632 - Centro, Maceió - AL, 57020-170',
                'latitude': -9.659962,
                'longitude': -35.738651,
                'fotos': [
                    'lugares/cultura/jesus-martirios/jesus-martirios1.webp',
                    'lugares/cultura/jesus-martirios/jesus-martirios2.webp',
                    'lugares/cultura/jesus-martirios/jesus-martirios3.webp',
                    'lugares/cultura/jesus-martirios/jesus-martirios4.webp',
                    'lugares/cultura/jesus-martirios/jesus-martirios5.webp'
                    ]
            },
            {
                'nome': 'Bairro Histórico do Jaraguá',
                'descricao': 'Antigo distrito portuário que guarda a arquitetura do século XIX, com sobrados coloridos e ruas de paralelepípedo.',
                'endereco': '',
                'latitude': -9.672485,
                'longitude': -35.722155,
                'fotos': [
                    'lugares/cultura/jaragua/jaragua.webp',
                    'lugares/cultura/jaragua/jaragua1.webp',
                    'lugares/cultura/jaragua/jaragua2.webp',
                    'lugares/cultura/jaragua/jaragua3.webp',
                    'lugares/cultura/jaragua/jaragua4.webp',
                    'lugares/cultura/jaragua/jaragua5.webp',
                    'lugares/cultura/jaragua/jaragua6.webp'
                    ]
            },
            {
                'nome': 'Palácio Marechal Floriano Peixoto',
                'descricao': 'Antiga sede do governo alagoano, abriga um amplo acervo de itens históricos e objetos de decoração.',
                'endereco': 'Praça dos Martírios, 517 - Farol, Maceió - AL, 57020-090',
                'latitude': -9.660050,
                'longitude': -35.739783,
                'fotos': [
                    'lugares/cultura/floriano/floriano_1.webp',
                    'lugares/cultura/floriano/floriano_2.webp',
                    'lugares/cultura/floriano/floriano_3.webp',
                    'lugares/cultura/floriano/floriano_4.webp',
                    'lugares/cultura/floriano/floriano_5.webp',
                    'lugares/cultura/floriano/floriano_6.webp',
                    'lugares/cultura/floriano/floriano_7.webp'
                    ]
            },
            {
                'nome': 'Teatro Deodoro',
                'descricao': 'O teatro mais tradicional de Maceió e um dos prédios históricos mais importantes de Alagoas.',
                'endereco': 'R. Barão de Maceió - Centro, Maceió - AL, 57020-360',
                'latitude': -9.664700,
                'longitude': -35.741517,
                'fotos': [
                    'lugares/cultura/teatro-deodoro/teatro-deodoro.webp',
                    'lugares/cultura/teatro-deodoro/teatro-deodoro1.webp',
                    'lugares/cultura/teatro-deodoro/teatro-deodoro2.webp',
                    'lugares/cultura/teatro-deodoro/teatro-deodoro3.webp',
                    'lugares/cultura/teatro-deodoro/teatro-deodoro4.webp'
                    ]
            },
            {
                'nome': 'Biblioteca Pública Graciliano Ramos',
                'descricao': 'Com 90 mil obras no acervo, sendo mais de 6 mil escritas por alagoanos, é referência cultural e digital no país.',
                'endereco': 'Praça Dom Pedro II, S/N - Centro, Maceió - AL, 57020-130',
                'latitude': -9.664772,
                'longitude': -35.736430,
                'fotos': [
                    'lugares/cultura/biblioteca/biblioteca_1.webp',
                    'lugares/cultura/biblioteca/biblioteca_2.webp',
                    'lugares/cultura/biblioteca/biblioteca_3.webp',
                    'lugares/cultura/biblioteca/biblioteca_4.webp'
                    ]
            },
        ]

        for dados in lugares_cultura:
            fotos = dados.pop('fotos')
            lugar, created = Lugar.objects.get_or_create(
                nome=dados['nome'],
                defaults={**dados, 'categoria': cultura}
            )
            if created:
                for caminho in fotos:
                    Foto.objects.create(lugar=lugar, caminho=caminho)

        self.stdout.write('✓ Lugares criados')

        lugares_lazer = [
            {
                'nome': 'Feirinha da Pajuçara',
                'descricao': 'Tradicional ponto turístico de Maceió, a Feirinha da Pajuçara reúne dezenas de barracas de artesanato, roupas, acessórios e comidas típicas. É perfeita para quem quer levar lembranças da cultura alagoana e experimentar iguarias locais.',
                'endereco': 'Av. Dr. Antônio Gouveia, 1260 - Pajuçara, Maceió - AL, 57030-170',
                'latitude': -9.664342,
                'longitude': -35.708657,
                'fotos': [
                    'lugares/lazer/feirinha-pajucara/feirinha0.webp',
                    'lugares/lazer/feirinha-pajucara/feirinha1.webp',
                    'lugares/lazer/feirinha-pajucara/feirinha2.webp',
                    'lugares/lazer/feirinha-pajucara/feirinha3.webp',
                    'lugares/lazer/feirinha-pajucara/feirinha4.webp',
                ]
            },
            {
                'nome': 'Pavilhão do Artesanato',
                'descricao': 'Espaço dedicado ao artesanato alagoano, com dezenas de lojas que oferecem rendas, bordados, esculturas e peças típicas da cultura local. Ideal para quem deseja conhecer a riqueza artística da região em um só lugar.',
                'endereco': 'Av. Silvio Carlos Viana, 1447 - Ponta Verde, Maceió - AL, 57035-160',
                'latitude': -9.663464,
                'longitude': -35.708125,
                'fotos': [
                    'lugares/lazer/pavilhao/pavilhao0.webp',
                    'lugares/lazer/pavilhao/pavilhao1.webp',
                    'lugares/lazer/pavilhao/pavilhao2.webp',
                    'lugares/lazer/pavilhao/pavilhao3.webp',
                    'lugares/lazer/pavilhao/pavilhao4.webp',
                    'lugares/lazer/pavilhao/pavilhao5.webp',
                ]
            },
            {
                'nome': 'Mirante São Gonçalo',
                'descricao': 'Mirante panorâmico que oferece uma vista privilegiada de Maceió, incluindo a orla urbana e áreas próximas. Excelente ponto para fotos e contemplação da cidade ao entardecer.',
                'endereco': 'Mirante São Gonçalo - Farol, Maceió - AL, 57051-510',
                'latitude': -9.663308,
                'longitude': -35.732788,
                'fotos': [
                    'lugares/lazer/mirante-goncalo/mirante-goncalo.webp',
                    'lugares/lazer/mirante-goncalo/mirante-goncalo1.webp',
                    'lugares/lazer/mirante-goncalo/mirante-goncalo2.webp',
                    'lugares/lazer/mirante-goncalo/mirante-goncalo3.webp',
                    'lugares/lazer/mirante-goncalo/mirante-goncalo4.webp',
                ]
            },
            {
                'nome': 'Piscinas Naturais da Pajuçara',
                'descricao': 'Formações de corais que criam piscinas naturais a cerca de 2 km da costa, com águas cristalinas e repletas de peixes coloridos. O acesso é feito por jangadas tradicionais, tornando o passeio uma experiência única.',
                'endereco': '',
                'latitude': -9.668295,
                'longitude': -35.714078,
                'fotos': [
                    'lugares/lazer/piscinas-paju/piscinas1.webp',
                    'lugares/lazer/piscinas-paju/piscinas2.webp',
                    'lugares/lazer/piscinas-paju/piscinas4.webp',
                    'lugares/lazer/piscinas-paju/piscinas5.webp',
                    'lugares/lazer/piscinas-paju/piscinas6.webp',
                ]
            },
            {
                'nome': 'Cadeira Gigante',
                'descricao': 'Escultura icônica na orla de Ponta Verde, em formato de cadeira gigante. Um ponto divertido e instagramável para fotos e passeios à beira-mar.',
                'endereco': 'R. José Freire Moura, 26 - 8 - Ponta Verde, Maceió - AL, 57035-110',
                'latitude': -9.663679,
                'longitude': -35.701833,
                'fotos': [
                    'lugares/lazer/cadeira/cadeira1.webp',
                    'lugares/lazer/cadeira/cadeira2.webp',
                    'lugares/lazer/cadeira/cadeira3.webp',
                    'lugares/lazer/cadeira/cadeira4.webp',
                ]
            },
            {
                'nome': 'Roda Gigante de Maceió',
                'descricao': 'Roda-gigante que proporciona vistas panorâmicas da orla de Pajuçara, sendo um passeio divertido para todas as idades, especialmente ao pôr do sol.',
                'endereco': 'Av. Dr. Antônio Gouveia, 1 - Pajuçara, Maceió - AL, 57030-170',
                'latitude': -9.668308,
                'longitude': -35.713431,
                'fotos': [
                    'lugares/lazer/roda-gigante/roda1.webp',
                    'lugares/lazer/roda-gigante/roda2.webp',
                    'lugares/lazer/roda-gigante/roda3.webp',
                    'lugares/lazer/roda-gigante/roda4.webp',
                ]
            },
            {
                'nome': 'Marco dos Corais',
                'descricao': 'Monumento que simboliza a barreira de corais que protege o litoral de Maceió, localizado entre Ponta Verde e Jatiúca. É um ponto muito visitado para fotos e contemplação da paisagem litorânea.',
                'endereco': 'Av. Silvio Carlos Viana, 2186 - Ponta Verde, Maceió - AL, 57035-160',
                'latitude': -9.665994,
                'longitude': -35.696425,
                'fotos': [
                    'lugares/lazer/marco-dos-corais/marco1.webp',
                    'lugares/lazer/marco-dos-corais/marco2.webp',
                    'lugares/lazer/marco-dos-corais/marco3.webp',
                    'lugares/lazer/marco-dos-corais/marco5.webp',
                    'lugares/lazer/marco-dos-corais/marco6.webp',
                ]
            },
            {
                'nome': 'Mercado das Artes 31',
                'descricao': 'Espaço dedicado ao artesanato local, com lojas que vendem produtos típicos de Alagoas, incluindo rendas, esculturas e lembranças, sendo um ótimo lugar para compras culturais.',
                'endereco': 'Av. Indl. Cícero Toledo, 31 - Jaraguá, Maceió - AL, 57022-170',
                'latitude': -9.673403,
                'longitude': -35.721925,
                'fotos': [
                    'lugares/lazer/mercado31/mercado31.webp',
                    'lugares/lazer/mercado31/mercado31-1.webp',
                    'lugares/lazer/mercado31/mercado31-2.webp',
                    'lugares/lazer/mercado31/mercado31-3.webp',
                    'lugares/lazer/mercado31/mercado31-4.webp',
                    'lugares/lazer/mercado31/mercado31-5.webp',
                    'lugares/lazer/mercado31/mercado31-6.webp',
                ]
            },
            {
                'nome': 'Mirante da Santa Amélia',
                'descricao': 'Mirante pouco explorado pelos turistas, oferecendo vistas incríveis da Lagoa Mundaú e bairros vizinhos. Um local tranquilo para contemplação e fotos da paisagem urbana e natural.',
                'endereco': 'R. Ana Sampaio Lins, 108 - Santa Amélia, Maceió - AL, 57063-241',
                'latitude': -9.609594,
                'longitude': -35.770492,
                'fotos': [
                    'lugares/lazer/mirante-amelia/mirante.webp',
                    'lugares/lazer/mirante-amelia/mirante1.webp',
                    'lugares/lazer/mirante-amelia/mirante2.webp',
                    'lugares/lazer/mirante-amelia/mirante3.webp',
                    'lugares/lazer/mirante-amelia/mirante4.webp',
                ]
            },
            {
                'nome': 'Pontal da Barra',
                'descricao': 'Bairro famoso pelas rendeiras e artesanato local, com casinhas coloridas e belíssima vista da Lagoa Mundaú. É ideal para passeios culturais e fotografias.',
                'endereco': 'Rua Alípio Barbosa da Silva - Pontal da Barra, Maceió - AL, 57010-810',
                'latitude': -9.694209,
                'longitude': -35.778719,
                'fotos': [
                    'lugares/lazer/pontal-da-barra/pontal_da_barra.webp',
                    'lugares/lazer/pontal-da-barra/pontal_da_barra3.webp',
                    'lugares/lazer/pontal-da-barra/pontal_da_barra4.webp',
                    'lugares/lazer/pontal-da-barra/pontal_da_barra5.webp',
                    'lugares/lazer/pontal-da-barra/pontal_da_barra6.webp',
                    'lugares/lazer/pontal-da-barra/pontal_da_barra7.webp',
                ]
            },
        ]

        for dados in lugares_lazer:
            fotos = dados.pop('fotos')
            lugar, created = Lugar.objects.get_or_create(
                nome=dados['nome'],
                defaults={**dados, 'categoria': lazer}
            )
            if created:
                for caminho in fotos:
                    Foto.objects.create(lugar=lugar, caminho=caminho)

        passeios_data = [
            {
                'nome': 'Praia do Francês',
                'descricao': 'Localizada a apenas 20 km de Maceió, a Praia do Francês oferece águas cristalinas, trechos calmos para famílias e boas ondas para surfistas.',
                'preco': 139.99,
                'fotos': [
                    'passeios/frances.webp'
                ]
            },
            {
                'nome': 'Praia de Ipioca',
                'descricao': 'Conhecida por suas águas calmas e corais, Ipioca é uma das joias do litoral norte, perfeita para relaxar e admirar paisagens paradisíacas.',
                'preco': 119.99,
                'fotos': [
                    'passeios/ipioca1.webp'
                ]
            },
            {
                'nome': 'City Tour em Maceió',
                'descricao': 'Descubra o centro histórico, artesanato e cultura local em um passeio imperdível pela capital alagoana.',
                'preco': 99.99,
                'fotos': [
                    'passeios/jaragua2.webp',
                ]
            },
        ]

        for dados in passeios_data:
            fotos = dados.pop('fotos')
            passeio, created = Passeio.objects.get_or_create(
                nome=dados['nome'],
                defaults={**dados, 'categoria': nossos_passeios}
            )
            
            if created:
                for caminho in fotos:
                    if caminho:
                        Foto.objects.create(passeio=passeio, caminho=caminho)

        self.stdout.write('✓ Passeios criados')
        self.stdout.write(self.style.SUCCESS('Seed finalizado com sucesso!'))
