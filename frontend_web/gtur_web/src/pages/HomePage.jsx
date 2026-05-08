/* eslint-disable no-unused-vars */
import { useEffect, useState } from "react";
import { Helmet } from "react-helmet";
import { getCategorias, getLugaresByCategoria, getPasseiosByCategory, getCombos } from "../services/destination.service";
import Carousel from "../components/common/Carousel";
import WeatherTideWidget from "../components/features/WeatherTideWid";
import SobreNos from "../components/features/AboutUs/SobreNos";
import PromoCard from "../components/common/PromoCard";
import { Compass, Loader2, MessageCircle } from "lucide-react";
import "../styles/home.css";
import "../components/common/Carousel.css";
import { useNavigate } from "react-router-dom";
import Testimonials from '../components/features/Testimonials/Testimonials';

function HomePage() {
  const navigate = useNavigate();
  const [categorias, setCategorias] = useState([]);
  const [combos, setCombos] = useState([]);
  const [lugaresPorCategoria, setLugaresPorCategoria] = useState({});
  const [passeiosPorCategoria, setPasseiosPorCategoria] = useState({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const carregarDados = async () => {
      try {
        // Carregar categorias e combos simultaneamente
        const [cats, dadosCombos] = await Promise.all([
          getCategorias(),
          getCombos()
        ]);
        
        setCategorias(cats);
        setCombos(dadosCombos);

        const resultLugares = {};
        const resultPasseios = {};

        for (const categoria of cats) {
          try {
            const lugares = await getLugaresByCategoria(categoria.id);
            resultLugares[categoria.id] = Array.isArray(lugares) ? lugares : [];
          } catch (err) {
            resultLugares[categoria.id] = [];
            console.error("Erro carregando categoria:", categoria.nome);
          }

          try {
            const passeios = await getPasseiosByCategory(categoria.id);
            resultPasseios[categoria.id] = Array.isArray(passeios) ? passeios : [];
          } catch (err) {
            resultPasseios[categoria.id] = [];
            console.error("Erro carregando passeios da categoria:", categoria.nome);
          }
        }

        setLugaresPorCategoria(resultLugares);
        setPasseiosPorCategoria(resultPasseios);
      } catch (error) {
        console.error("Erro ao carregar dados:", error);
      } finally {
        setLoading(false);
      }
    };

    carregarDados();
  }, []);

  if (loading) {
    return (
      <div className="loading-container">
        <Loader2 className="loading-icon" size={48} />
        <p className="loading-text">Carregando destinos incríveis...</p>
      </div>
    );
  }

  // separar a categoria "Nossos Passeios" das demais
  const categoriaNossosPasseios = categorias.find(
    cat => cat.nome?.toLowerCase() === "nossos passeios"
  );
  const outrasCategorias = categorias.filter(
    cat => cat.nome?.toLowerCase() !== "nossos passeios"
  );

  return (
    <div id="inicio" className="home-page">

      <Helmet>
        <title>Gtur | Melhores Passeios em Maceió e Alagoas</title>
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
          <a href="#contato" className="hero-button">
            <MessageCircle size={18} />
            Fale conosco agora
          </a>
        </div>
      </section>

      {categoriaNossosPasseios && (
        <section className="nossos-passeios-section">
          <div className="nossos-passeios-container">
            <h2 id="passeios" className="nossos-passeios-title">Nossos Passeios</h2>

            {passeiosPorCategoria[categoriaNossosPasseios.id]?.length > 0 ? (
              <Carousel
                items={passeiosPorCategoria[categoriaNossosPasseios.id].filter(Boolean)}
                cardType="tour"
                onItemClick={(passeio) => {
                  console.log("Passeio clicado:", passeio);
                }}
              />
            ) : (
              <div className="empty-category">
                <p className="empty-text">
                  Nenhum passeio encontrado ainda.
                </p>
              </div>
            )}
          </div>
        </section>
      )}

      {/* Seção de Combos e Promoções */}
      {combos && combos.length > 0 && (
        <section className="promo-section" style={{ padding: '4rem 0', background: '#f8fafc' }}>
          <div className="container" style={{ maxWidth: '1200px', margin: '0 auto', padding: '0 1rem' }}>
            <h2 className="section-title" style={{ fontSize: '2rem', fontWeight: '700', marginBottom: '2rem', textAlign: 'center', color: '#1e293b' }}>
              Combos e Promoções Imperdíveis
            </h2>
            <div className="promo-grid">
              {combos.map(combo => (
                <PromoCard key={combo.id} combo={combo} />
              ))}
            </div>
          </div>
        </section>
      )}

      <div id="sobre">
        <SobreNos />
      </div>

      <section id="contato" className="explore-section">
        <div className="explore-content">
          <h2 className="explore-title">Explore Alagoas como nunca viu</h2>
          <p className="explore-subtitle">
            Tenha todas as informações necessárias para que a sua viagem a Alagoas seja inesquecível
          </p>
          <a href="#contato" className="explore-button">
            <MessageCircle size={18} />
            Fale conosco agora
          </a>
        </div>
      </section>

      <Testimonials />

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
          const lugares = lugaresPorCategoria[cat.id] || [];
          const temLugares = lugares.length > 0;

          return (
            <section key={cat.id} className="category-section">
              <div className="category-header">
                <div>
                  <h2 className="category-title">{cat.nome}</h2>
                  <p className="category-count">
                    {lugares.length} {lugares.length === 1 ? 'lugar' : 'lugares'}
                  </p>
                </div>
              </div>

              {temLugares ? (
                <Carousel
                  items={lugares.filter(Boolean)}
                  cardType="destination"
                  onItemClick={(lugar) => {
                    navigate(`/detalhes/${lugar.id}`);
                  }}
                />
              ) : (
                <div className="empty-category">
                  <p className="empty-text">
                    Nenhum lugar encontrado nesta categoria ainda.
                  </p>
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