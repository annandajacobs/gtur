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
                    'lugares/praia-de-pajucara-1/b65c34fd-c799-490f-98b9-06de219a0c55.webp',
                    'lugares/praia-de-pajucara-1/dcaa77c8-291e-4eb4-9b0e-c3643ca3e58a.webp',
                    'lugares/praia-de-pajucara-1/442cb726-59ab-4384-b553-017817ca1842.webp',
                    'lugares/praia-de-pajucara-1/08721701-619b-4a04-b6f9-552b30d738c2.webp',
                    'lugares/praias/ponta-verde/ponta-verde4.webp',
                    'lugares/praia-de-pajucara-1/43b1215c-72bb-4ec9-859b-89e8897ad1a7.webp',
                    ]
            },
            {
                'nome': 'Praia de Ponta Verde',
                'descricao': 'Considerada uma das melhores praias urbanas de Maceió, com águas calmas de um azul caribenho. Na maré muito baixa, forma-se o famoso "Caminho de Moisés".',
                'endereco': '',
                'latitude': -9.663836,
                'longitude': -35.705283,
                'fotos': [
                    'lugares/praia-de-ponta-verde-2/12853540-f347-42ec-8d11-f3c36199c0a0.webp',
                    'lugares/praia-de-ponta-verde-2/14b103e2-b1f5-4a6b-a8fa-67a34a2d2d71.webp',
                    'lugares/praia-de-ponta-verde-2/06996f2f-c599-4044-bfa3-a7c95b48b084.webp',
                    'lugares/praia-de-ponta-verde-2/6d127680-44af-4a86-b0b8-2f07bcfcf663.webp',
                    'lugares/praia-de-ponta-verde-2/72b269a7-be85-4d44-9f60-7f670ca6af25.webp',
                ]
            },
            {
                'nome': 'Praia de Jatiúca',
                'descricao': 'Praia urbana de Maceió conhecida por suas ondas mais fortes, ideal para a prática de surfe. É sede de campeonatos de surf durante todo o ano.',
                'endereco': '',
                'latitude': -9.649719,
                'longitude': -35.699656,
                'fotos': [
                    'lugares/praia-de-jatiuca-3/5ae9ab8b-77aa-4f20-bff1-111495743220.webp',
                    'lugares/praia-de-jatiuca-3/4811a622-1521-4546-b47a-e1ee564cbe35.webp',
                    'lugares/praia-de-jatiuca-3/f9b00165-9fdc-4b49-9520-62fd622b9218.webp',
                    'lugares/praia-de-jatiuca-3/559d65f5-dc70-414e-b86c-0e8debe32af8.webp',
                    'lugares/praia-de-jatiuca-3/01bc66e5-3c8f-4390-9744-555af4318fe3.webp'
                    ]
            },
            {
                'nome': 'Praia de Cruz das Almas',
                'descricao': 'Localizada na região central de Maceió, tem ondas fortes e é muito procurada para a prática de surfe.',
                'endereco': '',
                'latitude': -9.633183,
                'longitude': -35.696704,
                'fotos': [
                    'lugares/praia-de-cruz-das-almas-4/99f2ad7f-84de-4ad9-b0f4-1a94633fbd49.webp',
                    'lugares/praia-de-cruz-das-almas-4/8648e276-b1d1-4240-b3fe-b50331d97ea2.webp',
                    'lugares/praia-de-cruz-das-almas-4/808cb24c-1384-4ccc-ae32-e860197cfb62.webp',
                    'lugares/praia-de-cruz-das-almas-4/e38d71f2-3bea-423b-83dc-881f9159539b.webp',
                    'lugares/praia-de-cruz-das-almas-4/952c84f4-fcfe-4d9e-802b-4b9d8268efee.webp'
                    ]
            },
            {
                'nome': 'Praia da Sereia',
                'descricao': 'Praia urbana protegida por uma barreira de corais que forma uma piscina natural. Possui uma escultura com a figura mítica de uma sereia fincada num recife natural.',
                'endereco': 'Rua Jaime de Altavila, Riacho Doce, Maceió - AL',
                'latitude': -9.564305,
                'longitude': -35.644824,
                'fotos': [
                    'lugares/praia-da-sereia-5/0d37bc9e-c391-4bee-93c2-df07282d5f1c.webp',
                    'lugares/praia-da-sereia-5/f01368b0-d0d3-47b0-9e3a-eebf08dcd351.webp',
                    'lugares/praia-da-sereia-5/2480cb1a-0a78-4f0f-8845-3eb0778a73c8.webp',
                    'lugares/praia-da-sereia-5/771b4be3-69c2-4513-a92e-ac4d467778bf.webp',
                    'lugares/praia-da-sereia-5/ef2200e4-5947-465a-b280-0bb923c61bd3.webp'
                    ]
            },
            {
                'nome': 'Praia de Guaxuma',
                'descricao': 'Praia mais isolada do centro da cidade, com uma faixa de areia dourada e mar agitado. Ideal para quem gosta de privacidade.',
                'endereco': '',
                'latitude': -9.592739,
                'longitude': -35.668874,
                'fotos': [
                    'lugares/praia-de-guaxuma-6/601d6d6d-765c-4911-831c-273dcb43a19d.webp',
                    'lugares/praia-de-guaxuma-6/a241c2a3-3a9a-4713-99cd-e98060956b1a.webp',
                    'lugares/praia-de-guaxuma-6/eb2c0541-e101-4fd7-9013-0f166154a3f1.webp',
                    'lugares/praia-de-guaxuma-6/abefef70-2529-4850-9e32-250cded9dd36.webp'
                    ]
            },
            {
                'nome': 'Praia de Garça Torta',
                'descricao': 'Praia com clima de vila de pescadores. Ideal para quem busca tranquilidade longe da muvuca.',
                'endereco': '',
                'latitude': -9.584967,
                'longitude': -35.661193,
                'fotos': [
                    'lugares/praia-de-garca-torta-7/e0c5be43-77ec-4baf-b5a4-828113333093.webp',
                    'lugares/praia-de-garca-torta-7/8b17d5c3-321e-4127-aad6-7d3dd7b99446.webp',
                    'lugares/praia-de-garca-torta-7/8ed5e69b-2060-41c4-8f8f-764e5765169a.webp',
                    'lugares/praia-de-garca-torta-7/30e5e2f9-9f5c-4627-8ee4-eb4913e47f66.webp',
                    'lugares/praia-de-garca-torta-7/a481080f-85fb-4ba4-be4f-ed3b074529d3.webp',
                    'lugares/praia-de-garca-torta-7/4223c9c8-af42-482c-973a-7fa7791021c1.webp'
                    ]
            },
            {
                'nome': 'Praia de Pratagy',
                'descricao': 'Praia tranquila localizada no litoral norte de Maceió, conhecida por seu resort homônimo. Oferece águas calmas e ambiente familiar, ideal para quem busca relaxamento. É uma das praias mais desertas da região, perfeita para descanso.',
                'endereco': '',
                'latitude': -9.55076,
                'longitude': -35.629742,
                'fotos': [
                    'lugares/praia-de-pratagy-8/bb827971-0e18-4b03-84df-9eb7557ba50f.webp',
                    'lugares/praia-de-pratagy-8/a9855725-3bdc-4a0e-b3a0-b8229b385521.webp',
                    'lugares/praia-de-pratagy-8/bd9bb0a4-6b1f-4c48-93e1-9b38d4dd9545.webp',
                    'lugares/praia-de-pratagy-8/1cb8050d-7be5-4fd2-b205-62daba324072.webp'
                ]
            },
            {
                'nome': 'Praia de Jacarecica',
                'descricao': 'Praia urbana com ondas fortes, ideal para a prática de surfe. É uma praia menos movimentada que as centrais, mas possui boa estrutura com barracas e restaurantes. O mar mais agitado atrai praticantes de esportes aquáticos.',
                'endereco': '',
                'latitude': -9.61545,
                'longitude': -35.687889,
                'fotos': [
                    'lugares/praia-de-jacarecica-9/a9de4ca0-988d-4841-819d-667f4fdf24f4.webp',
                    'lugares/praia-de-jacarecica-9/fe138f17-f0d8-4e5c-b07f-a7c742c86f2e.webp',
                    'lugares/praia-de-jacarecica-9/7636fbeb-35d6-452e-83ed-138c8cb545c9.webp',
                    'lugares/praia-de-jacarecica-9/868636d5-f320-4a48-a470-a5e700e161b5.webp'
                ]
            },
            {
                'nome': 'Praia do Francês',
                'descricao': 'A Praia do Francês, localizada em Marechal Deodoro (a apenas 20-30 km de Maceió, AL), é famosa por suas águas cristalinas e recifes. O lado esquerdo é protegido por corais, formando piscinas naturais ideais para famílias, enquanto o lado direito, com ondas fortes, atrai surfistas. Oferece excelente gastronomia, quiosques, beach clubs e passeios de barco.',
                'endereco': '',
                'latitude': -9.769909,
                'longitude': -35.840032,
                'fotos': [
                    'lugares/praia-do-frances-10/f5bc3eb2-efdb-4b85-85fe-df2e59c59d06.webp',
                    'lugares/praia-do-frances-10/5f91f308-0b53-45a7-97e8-aca8758a71a0.webp',
                    'lugares/praia-do-frances-10/53431877-8bd9-4e2a-a55e-773c81a6caee.webp',
                    'lugares/praia-do-frances-10/e278e36a-1c67-499e-b41b-25ae07474091.webp',
                    'lugares/praia-do-frances-10/f284b8c0-15e9-4bf7-8a2b-8576f9a6918e.webp'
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
                    'lugares/museu-theo-brandao-11/10880dcd-f732-4dfc-8e34-2013dca50757.webp',
                    'lugares/museu-theo-brandao-11/d4b6ce7e-f7ee-4007-b2d9-575808e71101.webp',
                    'lugares/museu-theo-brandao-11/07878e5b-d9e5-4733-ab3f-48fc19d506c0.webp',
                    'lugares/museu-theo-brandao-11/f36cb807-4cdc-4555-9989-c7ed6543c1ae.webp',
                    'lugares/museu-theo-brandao-11/6fc699ea-bba3-4c46-b763-0a6fded10b72.webp'
                ]
            },
            {
                'nome': 'Catedral Metropolitana de Maceió',
                'descricao': 'Fundada em 1859, é uma das maiores provas do multiculturalismo brasileiro. A arquitetura conta com estilos que vão do neo clássico ao moderno.',
                'endereco': 'Praça Dom Pedro ll, s/n - Centro, Maceió, Brazil 57030-170',
                'latitude': -9.665371,
                'longitude': -35.735628,
                'fotos': [
                    'lugares/catedral-metropolitana-de-maceio-12/ad11a9fa-4000-4e7e-8df4-fbb110706669.webp',
                    'lugares/catedral-metropolitana-de-maceio-12/80b05e99-394e-4406-8289-f02d793af7c2.webp',
                    'lugares/catedral-metropolitana-de-maceio-12/4fc326bb-7047-4901-a59f-d1bd6accfd60.webp',
                    'lugares/catedral-metropolitana-de-maceio-12/fe3042c5-695b-4e99-a551-7c36a2e2f9c4.webp',
                    'lugares/catedral-metropolitana-de-maceio-12/8733f9e9-b031-4bfb-a087-51157662be96.webp'
                    ]
            },
            {
                'nome': 'Praça dos Martírios',
                'descricao': 'Em seu entorno está o Palácio Floriano Peixoto, antiga sede do governo estadual.',
                'endereco': 'R. Barão de Maceió, 57020-050 - Centro, Maceió - AL',
                'latitude': -9.660213,
                'longitude': -35.739029,
                'fotos': [
                    'lugares/praca-dos-martirios-13/ebb5eda1-6538-47de-913c-7c4e383ce97c.webp',
                    'lugares/praca-dos-martirios-13/e15926b5-f769-457d-b0aa-4e31c819a65a.webp',
                    'lugares/praca-dos-martirios-13/65ae8da0-6732-45a0-9018-39821c9788e0.webp',
                    'lugares/praca-dos-martirios-13/bf97992a-e05d-4dd2-9000-ad87f6ef61c9.webp'
                    ]
            },
            {
                'nome': 'Igreja Bom Jesus dos Martírios',
                'descricao': 'Inaugurada em 1880, junto ao Largo dos Martírios, que viria a se tornar a Praça dos Martírios.',
                'endereco': 'Rua do Sol, 632 - Centro, Maceió - AL, 57020-170',
                'latitude': -9.659962,
                'longitude': -35.738651,
                'fotos': [
                    'lugares/igreja-bom-jesus-dos-martirios-14/984baecf-b29b-4b9c-ad67-0bea2a12f409.webp',
                    'lugares/igreja-bom-jesus-dos-martirios-14/f4ebb773-8e42-456c-9489-6c02bd0491bd.webp',
                    'lugares/igreja-bom-jesus-dos-martirios-14/bb57475a-a4d4-4509-b617-addfa6d1aa95.webp',
                    'lugares/igreja-bom-jesus-dos-martirios-14/05335b53-923b-49ea-86a4-b95c2c5adb66.webp',
                    'lugares/igreja-bom-jesus-dos-martirios-14/aa574010-0016-4113-a7c0-36123f9b5e83.webp'
                    ]
            },
            {
                'nome': 'Bairro Histórico do Jaraguá',
                'descricao': 'Antigo distrito portuário que guarda a arquitetura do século XIX, com sobrados coloridos e ruas de paralelepípedo.',
                'endereco': '',
                'latitude': -9.672485,
                'longitude': -35.722155,
                'fotos': [
                    'lugares/igreja-bom-jesus-dos-martirios-14/aa574010-0016-4113-a7c0-36123f9b5e83.webp',
                    'lugares/bairro-historico-do-jaragua-15/a1866590-eae0-465b-88eb-0c73e6f313da.webp',
                    'lugares/bairro-historico-do-jaragua-15/a1866590-eae0-465b-88eb-0c73e6f313da.webp',
                    'lugares/bairro-historico-do-jaragua-15/80208c81-32e5-43cc-81bc-756e78e95325.webp',
                    'lugares/bairro-historico-do-jaragua-15/e8330b87-7b97-459a-b03a-cced3621c6f2.webp'
                    ]
            },
            {
                'nome': 'Palácio Marechal Floriano Peixoto',
                'descricao': 'Antiga sede do governo alagoano, abriga um amplo acervo de itens históricos e objetos de decoração.',
                'endereco': 'Praça dos Martírios, 517 - Farol, Maceió - AL, 57020-090',
                'latitude': -9.660050,
                'longitude': -35.739783,
                'fotos': [
                    'lugares/palacio-marechal-floriano-peixoto-16/00229d44-733b-4a1e-86e5-1404c476a9b6.webp',
                    'lugares/palacio-marechal-floriano-peixoto-16/ecae092e-0150-4596-bb92-39856cc3cb00.webp',
                    'lugares/palacio-marechal-floriano-peixoto-16/40bc0ee3-9ea9-4796-a682-5af67f6a4022.webp',
                    'lugares/palacio-marechal-floriano-peixoto-16/c45bfacf-4a5b-4762-ad4d-faababdd46e8.webp',
                    'lugares/palacio-marechal-floriano-peixoto-16/3df2b687-89c3-4be2-9abf-714cbf442c6f.webp'
                    ]
            },
            {
                'nome': 'Teatro Deodoro',
                'descricao': 'O teatro mais tradicional de Maceió e um dos prédios históricos mais importantes de Alagoas.',
                'endereco': 'R. Barão de Maceió - Centro, Maceió - AL, 57020-360',
                'latitude': -9.664700,
                'longitude': -35.741517,
                'fotos': [
                    'lugares/teatro-deodoro-17/696da131-8138-417d-af49-1e4f56213f54.webp',
                    'lugares/teatro-deodoro-17/ab32ed65-c4a3-4baa-a7ba-e1280b7a8f43.webp',
                    'lugares/teatro-deodoro-17/5e61c32f-8560-4914-ba96-4071b8d04a99.webp',
                    'lugares/teatro-deodoro-17/7d6a9f8b-359b-4512-8892-e50df74230ec.webp'
                    ]
            },
            {
                'nome': 'Biblioteca Pública Graciliano Ramos',
                'descricao': 'Com 90 mil obras no acervo, sendo mais de 6 mil escritas por alagoanos, é referência cultural e digital no país.',
                'endereco': 'Praça Dom Pedro II, S/N - Centro, Maceió - AL, 57020-130',
                'latitude': -9.664772,
                'longitude': -35.736430,
                'fotos': [
                    'lugares/biblioteca-publica-graciliano-ramos-18/0bd994c7-26b0-494a-bd43-1037d407916a.webp',
                    'lugares/biblioteca-publica-graciliano-ramos-18/241eb10c-a185-4bc0-88ed-da0a889e0104.webp',
                    'lugares/biblioteca-publica-graciliano-ramos-18/c074ac0c-c674-48a2-a04e-ae5cf588f0cb.webp',
                    'lugares/biblioteca-publica-graciliano-ramos-18/902a85ec-c39f-484b-82ce-c20f11eb9059.webp'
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
                    'lugares/feirinha-da-pajucara-19/15130dae-a9eb-4c5b-b63b-a9cf52709044.webp',
                    'lugares/feirinha-da-pajucara-19/e5b1b83a-945d-4c3b-93ab-0673294938e0.webp',
                    'lugares/feirinha-da-pajucara-19/0a68c5a8-d97d-438f-b3cf-02840a85bc20.webp',
                    'lugares/feirinha-da-pajucara-19/5bda2488-d4a8-4c09-95cc-ec4bcc79283b.webp',
                    'lugares/feirinha-da-pajucara-19/98606fff-1935-415c-b792-ce91df856daf.webp',
                ]
            },
            {
                'nome': 'Pavilhão do Artesanato',
                'descricao': 'Espaço dedicado ao artesanato alagoano, com dezenas de lojas que oferecem rendas, bordados, esculturas e peças típicas da cultura local. Ideal para quem deseja conhecer a riqueza artística da região em um só lugar.',
                'endereco': 'Av. Silvio Carlos Viana, 1447 - Ponta Verde, Maceió - AL, 57035-160',
                'latitude': -9.663464,
                'longitude': -35.708125,
                'fotos': [
                    'lugares/pavilhao-do-artesanato-20/f6bb886a-ecfa-485d-81fe-696cfb1a1fe1.webp',
                    'lugares/pavilhao-do-artesanato-20/3efce9c2-4089-4af9-b3ab-1d8c10d8576e.webp',
                    'lugares/pavilhao-do-artesanato-20/006a7491-04ca-44bc-8cc1-af2856492f1a.webp',
                    'lugares/pavilhao-do-artesanato-20/acc67d49-f3eb-428b-b9a5-384779be9c8d.webp',
                    'lugares/pavilhao-do-artesanato-20/52c59344-31e4-4896-be1a-fdfc649c5e11.webp'
                ]
            },
            {
                'nome': 'Mirante São Gonçalo',
                'descricao': 'Mirante panorâmico que oferece uma vista privilegiada de Maceió, incluindo a orla urbana e áreas próximas. Excelente ponto para fotos e contemplação da cidade ao entardecer.',
                'endereco': 'Mirante São Gonçalo - Farol, Maceió - AL, 57051-510',
                'latitude': -9.663308,
                'longitude': -35.732788,
                'fotos': [
                    'lugares/mirante-sao-goncalo-21/613e8b1b-a7d1-42b2-ad6f-feb805e7cad6.webp',
                    'lugares/mirante-sao-goncalo-21/fe8437f7-ec7b-4819-98d5-65d15c1efa59.webp',
                    'lugares/mirante-sao-goncalo-21/a093c75e-1329-4b72-a757-888b7cfdf1ae.webp',
                    'lugares/mirante-sao-goncalo-21/25387af8-3d12-4aa7-b700-6de86cc9bb9d.webp',
                    'lugares/mirante-sao-goncalo-21/e6b12945-f30e-4d79-94f2-2806dc806d0e.webp',
                ]
            },
            {
                'nome': 'Piscinas Naturais da Pajuçara',
                'descricao': 'Formações de corais que criam piscinas naturais a cerca de 2 km da costa, com águas cristalinas e repletas de peixes coloridos. O acesso é feito por jangadas tradicionais, tornando o passeio uma experiência única.',
                'endereco': '',
                'latitude': -9.668295,
                'longitude': -35.714078,
                'fotos': [
                    'lugares/piscinas-naturais-da-pajucara-22/69c982fd-d51d-4824-b668-0be0cecb945f.webp',
                    'lugares/piscinas-naturais-da-pajucara-22/904fafe9-540f-4538-9fad-aa6e603e3ec7.webp',
                    'lugares/piscinas-naturais-da-pajucara-22/14859540-067f-4fb1-895f-4414a7510013.webp',
                    'lugares/piscinas-naturais-da-pajucara-22/1ef8cc8e-ca8a-4189-8417-aac3d1af247f.webp',
                    'lugares/piscinas-naturais-da-pajucara-22/7a46a16f-2563-462d-a558-e45ef99876d4.webp',
                ]
            },
            {
                'nome': 'Cadeira Gigante',
                'descricao': 'Escultura icônica na orla de Ponta Verde, em formato de cadeira gigante. Um ponto divertido e instagramável para fotos e passeios à beira-mar.',
                'endereco': 'R. José Freire Moura, 26 - 8 - Ponta Verde, Maceió - AL, 57035-110',
                'latitude': -9.663679,
                'longitude': -35.701833,
                'fotos': [
                    'lugares/cadeira-gigante-23/d2126011-39c1-4d0c-a898-71bf972b73f6.webp',
                    'lugares/cadeira-gigante-23/df23e487-7983-4bed-bb49-449e9977608d.webp',
                    'lugares/cadeira-gigante-23/8686fb93-cf65-4a36-af5f-658a3181a30f.webp',
                    'lugares/cadeira-gigante-23/c326fac0-0939-4e64-80af-562b65430389.webp',
                ]
            },
            {
                'nome': 'Roda Gigante de Maceió',
                'descricao': 'Roda-gigante que proporciona vistas panorâmicas da orla de Pajuçara, sendo um passeio divertido para todas as idades, especialmente ao pôr do sol.',
                'endereco': 'Av. Dr. Antônio Gouveia, 1 - Pajuçara, Maceió - AL, 57030-170',
                'latitude': -9.668308,
                'longitude': -35.713431,
                'fotos': [
                    'lugares/roda-gigante-de-maceio-24/5d77ed39-3e04-47ee-a4b0-37d2f295db5d.webp',
                    'lugares/roda-gigante-de-maceio-24/e2aaa44c-3f0d-4652-8c9f-c2d2b15c2b41.webp',
                    'lugares/roda-gigante-de-maceio-24/f871c37a-1666-43c3-b590-c947510f98f6.webp',
                    'lugares/roda-gigante-de-maceio-24/551ed643-c90d-464f-884c-db3b8e741e72.webp',
                ]
            },
            {
                'nome': 'Marco dos Corais',
                'descricao': 'Monumento que simboliza a barreira de corais que protege o litoral de Maceió, localizado entre Ponta Verde e Jatiúca. É um ponto muito visitado para fotos e contemplação da paisagem litorânea.',
                'endereco': 'Av. Silvio Carlos Viana, 2186 - Ponta Verde, Maceió - AL, 57035-160',
                'latitude': -9.665994,
                'longitude': -35.696425,
                'fotos': [
                    'lugares/marco-dos-corais-25/cb39847c-325b-4a02-bad2-a6ed96d26df9.webp',
                    'lugares/marco-dos-corais-25/988fbc17-52cc-481f-8401-bae8d5c8c694.webp',
                    'lugares/marco-dos-corais-25/cac1a5c3-eec9-4f5f-9da9-8a8b248bdf63.webp',
                    'lugares/marco-dos-corais-25/c031c0c5-7ec9-446d-8c85-f74adc6bef13.webp',
                    'lugares/marco-dos-corais-25/c0cd617d-e252-4401-a686-5b1c05f54941.webp',
                ]
            },
            {
                'nome': 'Mercado das Artes 31',
                'descricao': 'Espaço dedicado ao artesanato local, com lojas que vendem produtos típicos de Alagoas, incluindo rendas, esculturas e lembranças, sendo um ótimo lugar para compras culturais.',
                'endereco': 'Av. Indl. Cícero Toledo, 31 - Jaraguá, Maceió - AL, 57022-170',
                'latitude': -9.673403,
                'longitude': -35.721925,
                'fotos': [
                    'lugares/mercado-das-artes-31-26/148bae18-c6d8-414b-9cb2-4efb62012dd5.webp',
                    'lugares/mercado-das-artes-31-26/ccf75308-066a-4886-9be6-46c81a9ce4e9.webp',
                    'lugares/mercado-das-artes-31-26/4241c1e8-6007-416d-add4-4b9c8fa85bbe.webp',
                    'lugares/mercado-das-artes-31-26/25d225f7-7943-4f4c-9594-3354bba4e903.webp',
                    'lugares/mercado-das-artes-31-26/9cee37ba-22c6-442c-8425-257bae9db5e7.webp'
                ]
            },
            {
                'nome': 'Mirante da Santa Amélia',
                'descricao': 'Mirante pouco explorado pelos turistas, oferecendo vistas incríveis da Lagoa Mundaú e bairros vizinhos. Um local tranquilo para contemplação e fotos da paisagem urbana e natural.',
                'endereco': 'R. Ana Sampaio Lins, 108 - Santa Amélia, Maceió - AL, 57063-241',
                'latitude': -9.609594,
                'longitude': -35.770492,
                'fotos': [
                    'lugares/mirante-da-santa-amelia-27/74d38ed7-ed06-4ca3-a626-df741e9b294a.webp',
                    'lugares/mirante-da-santa-amelia-27/4f1da7bb-8cc2-4d98-bb33-56b2fd352cc5.webp',
                    'lugares/mirante-da-santa-amelia-27/26e75c64-1c6a-4560-8f45-6b6028b72415.webp',
                    'lugares/mirante-da-santa-amelia-27/ddf5c88a-39c8-4755-83f1-efe94979327a.webp',
                    'lugares/mirante-da-santa-amelia-27/280d78fd-c9ef-4737-b9a7-388c8fea14ea.webp',
                ]
            },
            {
                'nome': 'Pontal da Barra',
                'descricao': 'Bairro famoso pelas rendeiras e artesanato local, com casinhas coloridas e belíssima vista da Lagoa Mundaú. É ideal para passeios culturais e fotografias.',
                'endereco': 'Rua Alípio Barbosa da Silva - Pontal da Barra, Maceió - AL, 57010-810',
                'latitude': -9.694209,
                'longitude': -35.778719,
                'fotos': [
                    'lugares/pontal-da-barra-28/c5ad8343-19b7-4ee4-98bd-b5e536bf963e.webp',
                    'lugares/pontal-da-barra-28/755bd07d-e250-44b2-86fa-e769aa63c4da.webp',
                    'lugares/pontal-da-barra-28/e196aad0-d58f-49b6-89e9-8ccce7a453a8.webp',
                    'lugares/pontal-da-barra-28/b46d6472-64c2-4936-9118-a8bf5650684b.webp',
                    'lugares/pontal-da-barra-28/78f5f232-20bb-4d14-89d7-ff7a396aae7b.webp'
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
                    'passeios/56f16650-1f9e-4007-9faf-c142e7b6970e.webp'
                ]
            },
            {
                'nome': 'Praia de Ipioca',
                'descricao': 'Conhecida por suas águas calmas e corais, Ipioca é uma das joias do litoral norte, perfeita para relaxar e admirar paisagens paradisíacas.',
                'preco': 119.99,
                'fotos': [
                    'passeios/f269f5b2-d6fb-4f23-a0be-428c8ab25305.webp'
                ]
            },
            {
                'nome': 'City Tour em Maceió',
                'descricao': 'Descubra o centro histórico, artesanato e cultura local em um passeio imperdível pela capital alagoana.',
                'preco': 99.99,
                'fotos': [
                    'passeios/f952833e-7ce5-4d5e-8909-6f28344ae1c6.webp',
                ]
            },
            {
                'nome': 'Maragogi',
                'descricao': 'Maragogi é conhecida como o "Caribe Brasileiro" por suas águas cristalinas entre o azul-turquesa e o verde-esmeralda, areia branca e coqueirais. É um destino rústico e acolhedor, famoso pelas piscinas naturais (Galés) da Costa dos Corais, ideais para mergulho entre peixes coloridos, além das belas praias de São Bento e Antunes.',
                'preco': 180.0,
                'fotos': [
                    'passeios/df4b192d-703a-4ad2-a987-27e89e088105.webp',
                ]
            },
            {
                'nome': 'São Miguel dos Milagres',
                'descricao': 'São Miguel dos Milagres, em Alagoas, é um paraíso rústico e isolado, com falésias coloridas, piscinas naturais calmas e águas cristalinas. Ideal para quem foge do agito, o destino encanta pela Praia do Toque, pela piscina natural de São Miguel e pela atmosfera de vila pescadora preservada.',
                'preco': 190.0,
                'fotos': [
                    'passeios/b6e79df6-9df0-46ff-8383-27a08341e9fe.webp',
                ]
            },
            {
                'nome': 'Praia do Gunga',
                'descricao': 'Praia do Gunga é um espetáculo da natureza com falésias coloridas, areia clara e mar esverdeado. Famoso pelo encontro da Lagoa do Roteiro com o oceano, o destino encanta pelos passeios de buggy entre os penhascos e pela atmosfera alegre e cinematográfica.',
                'preco': 120.0,
                'fotos': [
                    'passeios/13f884e7-5d64-49f4-8e91-3b1f9b53f674.webp',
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
