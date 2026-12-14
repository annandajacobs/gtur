/* eslint-disable no-unused-vars */
import { useEffect, useState } from "react";
import { Helmet } from "react-helmet";
import { getCategorias, getLugaresByCategoria, getPasseios } from "../services/destination.service";
import { getCombos, getComboById } from "../services/combo.service";
import Carousel from "../components/common/Carousel";
import WeatherTideWidget from "../components/features/WeatherTide/WeatherTideWid";
import SobreNos from "../components/features/AboutUs/SobreNos";
import PromoCard from "../components/common/PromoCard";
import ChamadaAssistente from "../components/features/Assistente/ChamadaAssistente";
import AvaliacoesDestaque from "../components/features/Avaliacoes/AvaliacoesDestaque";
import { Compass, MessageCircle } from "lucide-react";
import "../styles/home.css";
import "../components/common/Carousel.css";
import { useNavigate } from "react-router-dom";
import transladoImg from "../images/gtur_translado2.png";

function HomePage() {
  const navigate = useNavigate();
  const [combos, setCombos] = useState([]);
  const [categorias, setCategorias] = useState([]);
  const [lugaresPorCategoria, setLugaresPorCategoria] = useState({});
  const [passeios, setPasseios] = useState([]);
  const [loadingPasseios, setLoadingPasseios] = useState(true);
  const [loadingCombos, setLoadingCombos] = useState(true);

  useEffect(() => {
    const carregarDados = async () => {
      try {
        const cacheSalvo = sessionStorage.getItem("gtur_home_cache");

        if (cacheSalvo) {
          const dadosDoCache = JSON.parse(cacheSalvo);
          
          setCategorias(dadosDoCache.categorias);
          setPasseios(dadosDoCache.passeios);
          setCombos(dadosDoCache.combos);
          setLugaresPorCategoria(dadosDoCache.lugaresPorCategoria);
          
          setLoadingPasseios(false);
          setLoadingCombos(false);
          return; // Interrompe a função aqui para não chamar a API de novo
        }

        const [cats, dadosCombos, todosPasseios] = await Promise.all([
          getCategorias(),
          getCombos(),
          getPasseios()
        ]);

        const passeiosFormatados = Array.isArray(todosPasseios) ? todosPasseios : [];
        setCategorias(cats);
        setPasseios(passeiosFormatados);
        setLoadingPasseios(false);

        const combosDetalhados = await Promise.all(
          dadosCombos.map(c => getComboById(c.id).catch(() => c))
        );
        setCombos(combosDetalhados);
        setLoadingCombos(false);

        const resultados = await Promise.all(
          cats.map(cat => getLugaresByCategoria(cat.id).catch(() => []))
        );

        const resultLugares = {};
        cats.forEach((cat, i) => {
          resultLugares[cat.id] = Array.isArray(resultados[i]) ? resultados[i] : [];
        });
        setLugaresPorCategoria(resultLugares);

        const dadosParaSalvar = {
          categorias: cats,
          passeios: passeiosFormatados,
          combos: combosDetalhados,
          lugaresPorCategoria: resultLugares
        };
        sessionStorage.setItem("gtur_home_cache", JSON.stringify(dadosParaSalvar));

      } catch (error) {
        console.error("Erro ao carregar dados:", error);
        setLoadingPasseios(false);
        setLoadingCombos(false);
      }
    };

    carregarDados();
  }, []);

  const outrasCategorias = categorias.filter(
    cat => cat.nome?.toLowerCase() !== "nossos passeios"
  );

  return (
    <div id="inicio" className="home-page">
      <Helmet>
        <title>Gtur</title>
        <meta name="description" content="Descubra Maceió com a Gtur. Passeios culturais, praias e experiências inesquecíveis em Alagoas." />
      </Helmet>

      <section className="hero-section">
        <div className="hero-content">
          <h1 className="hero-title">
            Seus dias em Alagoas:<br />
            únicos, imperdíveis,<br />
            inesquecíveis.
          </h1>
          <p className="hero-subtitle">
            Deixe-nos cuidar de cada detalhe da sua estadia enquanto você aproveita o melhor de Alagoas.
          </p>
          <a
            href="https://api.whatsapp.com/send/?phone=%2B5582999355730&text&type=phone_number&app_absent=0"
            className="explore-button"
            target="_blank"
            rel="noopener noreferrer"
          >
            <MessageCircle size={18} />
            Fale conosco agora
          </a>
        </div>
      </section>

      <section className="nossos-passeios-section">
        <div className="nossos-passeios-container">
          <h2 id="passeios" className="nossos-passeios-title">Nossos Passeios</h2>
          {loadingPasseios ? (
            <div className="skeleton-carousel" />
          ) : passeios.length > 0 ? (
            <Carousel
              items={passeios}
              cardType="tour"
              onItemClick={(passeio) => navigate(`/passeios/${passeio.id}`)}
            />
          ) : (
            <div className="empty-category">
              <p className="empty-text">Nenhum passeio encontrado ainda.</p>
            </div>
          )}
        </div>
      </section>

      <ChamadaAssistente />

      {loadingCombos ? (
        <section className="promo-section" style={{ padding: '1rem 0', background: '#f8fafc' }}>
          <div className="container" style={{ maxWidth: '1200px', margin: '0 auto', padding: '0 1rem' }}>
            <h2 className="section-title" style={{ fontSize: '2rem', fontWeight: '700', marginBottom: '2rem', textAlign: 'center', color: '#1e293b' }}>
              Combos e Promoções Imperdíveis
            </h2>
            <div className="skeleton-carousel" />
          </div>
        </section>
      ) : combos.length > 0 && (
        <section className="promo-section" style={{ padding: '1rem 0', background: '#f8fafc' }}>
          <div className="container" style={{ maxWidth: '1200px', margin: '0 auto', padding: '0 1rem' }}>
            <h2 className="section-title" style={{ fontSize: '2rem', fontWeight: '700', marginBottom: '2rem', textAlign: 'center', color: '#1e293b' }}>
              Combos e Promoções Imperdíveis
            </h2>
            <div className="promo-grid">
              {combos.map(combo => (
                <PromoCard
                  key={combo.id}
                  combo={combo}
                  isSingle={combos.length === 1}
                />
              ))}
            </div>
          </div>
        </section>
      )}

      <AvaliacoesDestaque />

      <div id="sobre">
        <SobreNos />
      </div>

      <section className="transfer-section">
        <div className="transfer-container">
          <div className="transfer-content">
            <span className="transfer-badge">
              <Compass size={18} />
              Serviço Privado
            </span>

            <h2 className="transfer-title">
              Translados de Aeroporto
            </h2>

            <p className="transfer-description">
              Oferecemos translado do aeroporto até o seu hotel com total
              segurança e pontualidade. Sua viagem começa com tranquilidade
              a bordo dos nossos veículos de alto padrão.
            </p>

            <ul className="transfer-list">
              <li>Recepção no desembarque</li>
              <li>Veículo climatizado e confortável</li>
              <li>Motorista experiente e cordial</li>
            </ul>

            <a
              href="https://api.whatsapp.com/send/?phone=%2B5582999355730&text&type=phone_number&app_absent=0"
              className="explore-button"
              target="_blank"
              rel="noopener noreferrer"
            >
              <MessageCircle size={18} />
              Agendar translado
            </a>
          </div>

          <div className="transfer-image-wrapper">
            <img
              src={transladoImg}
              alt="Translado aeroporto"
              className="transfer-image"
            />
          </div>
        </div>
      </section>

      <section id="contato" className="explore-section">
        <div className="explore-content">
          <h2 className="explore-title">Explore Alagoas como nunca viu</h2>
          <p className="explore-subtitle">
            Tenha todas as informações necessárias para que a sua viagem a Alagoas seja inesquecível
          </p>
          <a
            href="https://api.whatsapp.com/send/?phone=%2B5582999355730&text&type=phone_number&app_absent=0"
            className="explore-button"
            target="_blank"
            rel="noopener noreferrer"
          >
            <MessageCircle size={18} />
            Fale conosco agora
          </a>
        </div>
      </section>

      <section className="dicas-section">
        <div className="dicas-container">
          <h2 id="destinos" className="dicas-title">Dicas de Viagem</h2>
          <p className="dicas-subtitle">
            Praias, cultura, lazer e muito mais — tudo o que você precisa saber antes e durante sua viagem.
          </p>
          <WeatherTideWidget />
        </div>
      </section>

      <div className="categories-container">
        {outrasCategorias.map((cat) => {
          const lugares = lugaresPorCategoria[cat.id];

          return (
            <section key={cat.id} className="category-section">
              <div className="category-header">
                <div>
                  <h2 className="category-title">{cat.nome}</h2>
                  {lugares && (
                    <p className="category-count">
                      {lugares.length} {lugares.length === 1 ? 'lugar' : 'lugares'}
                    </p>
                  )}
                </div>
              </div>

              {!lugares ? (
                <div className="skeleton-carousel" />
              ) : lugares.length > 0 ? (
                <Carousel
                  items={lugares.filter(Boolean)}
                  cardType="destination"
                  onItemClick={(lugar) => navigate(`/detalhes/${lugar.id}`)}
                />
              ) : (
                <div className="empty-category">
                  <p className="empty-text">Nenhum lugar encontrado nesta categoria ainda.</p>
                </div>
              )}
            </section>
          );
        })}
      </div>
    </div>
  );
}

export default HomePage;