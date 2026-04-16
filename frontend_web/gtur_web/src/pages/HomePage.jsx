/* eslint-disable no-unused-vars */
import { useEffect, useState } from "react";
import { getCategorias, getLugaresByCategoria } from "../services/destination.service";
import Carousel from "../components/common/Carousel";
import WeatherTideWidget from "../components/features/WeatherTideWid";
import { Compass, Loader2, MessageCircle } from "lucide-react";
import "../styles/home.css";
import "../components/common/Carousel.css";
import { useNavigate } from "react-router-dom";

function HomePage() {
  const navigate = useNavigate();
  const [categorias, setCategorias] = useState([]);
  const [lugaresPorCategoria, setLugaresPorCategoria] = useState({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const carregarDados = async () => {
      try {
        const cats = await getCategorias();
        setCategorias(cats);

        const result = {};

        for (const categoria of cats) {
          try {
            const lugares = await getLugaresByCategoria(categoria._id);
            result[categoria._id] = Array.isArray(lugares) ? lugares : [];
          } catch (err) {
            result[categoria._id] = [];
            console.error("Erro carregando categoria:", categoria.nome_categoria);
          }
        }

        setLugaresPorCategoria(result);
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

  // Separar a categoria "Nossos Passeios" das demais
  const categoriaNossosPasseios = categorias.find(
    cat => cat.nome_categoria?.toLowerCase() === "nossos passeios"
  );
  const outrasCategorias = categorias.filter(
    cat => cat.nome_categoria?.toLowerCase() !== "nossos passeios"
  );

  return (
    <div className="home-page">
      {/* Hero Section */}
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

      {/* Seção Nossos Passeios */}
      {categoriaNossosPasseios && (
        <section className="nossos-passeios-section">
          <div className="nossos-passeios-container">
            <h2 className="nossos-passeios-title">Nossos Passeios</h2>
            {lugaresPorCategoria[categoriaNossosPasseios._id]?.length > 0 ? (
              <Carousel 
                items={lugaresPorCategoria[categoriaNossosPasseios._id].filter(Boolean)} 
                onItemClick={(lugar) => {
                  navigate(`/detalhes/${lugar._id}`);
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

      <section className="nossos-passeios-section">
        <div className="nossos-passeios-container">
          <h2 className="nossos-passeios-title">Sobre Nós</h2>
        </div>
      </section>

      {/* Seção Explore Alagoas */}
      <section className="explore-section">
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

      {/* Seção Dicas de Viagem */}
      <section className="dicas-section">
        <div className="dicas-container">
          <h2 className="dicas-title">Dicas de Viagem</h2>
          <p className="dicas-subtitle">
            Praias, cultura, lazer e muito mais — tudo o que você precisa saber antes e durante sua viagem.
          </p>
          <WeatherTideWidget />
        </div>
      </section>

      {/* Categorias de Lugares */}
      <div className="categories-container">
        {outrasCategorias.map((cat) => {
          const lugares = lugaresPorCategoria[cat._id] || [];
          const temLugares = lugares.length > 0;

          return (
            <section key={cat._id} className="category-section">
              <div className="category-header">
                <div>
                  <h2 className="category-title">{cat.nome_categoria}</h2>
                  <p className="category-count">
                    {lugares.length} {lugares.length === 1 ? 'lugar' : 'lugares'}
                  </p>
                </div>
              </div>

              {temLugares ? (
                <Carousel 
                  items={lugares.filter(Boolean)} 
                  onItemClick={(lugar) => {
                    navigate(`/detalhes/${lugar._id}`);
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