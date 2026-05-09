/* eslint-disable no-unused-vars */
import { useEffect, useState, useContext } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { Helmet } from "react-helmet"; 
import { getLocalById } from "../services/locais.service";
import { getAvaliacoesLugar, criarAvaliacaoLugar } from "../services/avaliacoes.service";
import { Heart, ArrowLeft, MapPin, Clock, Phone, ChevronRight, ChevronLeft, Star, MessageSquare, Send, User } from "lucide-react";
import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import AppContext from "../context/AppContext";
import { getImageUrls } from "../utils/imageUrl";
import "leaflet/dist/leaflet.css";
import L from "leaflet";
import "../styles/details.css";

const customIcon = new L.Icon({
  iconUrl: "https://cdn-icons-png.flaticon.com/512/684/684908.png",
  iconSize: [32, 32],
  iconAnchor: [16, 32],
  popupAnchor: [0, -32],
});

const DetailsPage = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { toggleFavorite, isFavorite, user } = useContext(AppContext);

  const [local, setLocal] = useState(null);
  const [loading, setLoading] = useState(true);
  const [currentPhotoIndex, setCurrentPhotoIndex] = useState(0);

  const [avaliacoes, setAvaliacoes] = useState([]);
  const [nota, setNota] = useState(0);
  const [hoverNota, setHoverNota] = useState(0);
  const [comentario, setComentario] = useState("");
  const [enviando, setEnviando] = useState(false);

  useEffect(() => {
    const carregarTudo = async () => {
      try {
        const [localRes, avalRes] = await Promise.all([
          getLocalById(id),
          getAvaliacoesLugar(id).catch(() => ({ data: [] }))
        ]);
        setLocal(localRes.data);
        setAvaliacoes(Array.isArray(avalRes.data) ? avalRes.data : []);
      } catch (err) {
        console.error("Erro ao carregar dados:", err);
      } finally {
        setLoading(false);
      }
    };
    carregarTudo();
  }, [id]);

  const handleEnviarAvaliacao = async (e) => {
    e.preventDefault();
    if (!user) return navigate("/login");
    if (nota === 0) return alert("Por favor, selecione uma nota.");

    try {
      setEnviando(true);
      const res = await criarAvaliacaoLugar({
        lugar_id: id,
        nota: nota,
        comentario: comentario
      });
      setAvaliacoes([res.data, ...avaliacoes]);
      setNota(0);
      setComentario("");
      alert("Avaliação enviada com sucesso!");
    } catch (err) {
      alert(err.response?.data?.detail || "Erro ao enviar avaliação.");
    } finally {
      setEnviando(false);
    }
  };

  if (loading) return <div className="details-loading"><div className="loading-spinner"></div><p>Carregando...</p></div>;
  if (!local) return <div className="details-error"><p>Local não encontrado.</p><button onClick={() => navigate(-1)} className="back-btn">Voltar</button></div>;

  const allPhotos = getImageUrls(local.fotos || []);
  const carouselImages = allPhotos.slice(1);
  const favorite = isFavorite(local);

  const nextPhoto = () => setCurrentPhotoIndex((prev) => prev === allPhotos.length - 1 ? 0 : prev + 1);
  const prevPhoto = () => setCurrentPhotoIndex((prev) => prev === 0 ? allPhotos.length - 1 : prev - 1);

  return (
    <div className="details-page">
      <Helmet><title>{`${local.nome} | Gtur`}</title></Helmet>

      {/* Hero Section Restaurada */}
      <div className="hero-image-container">
        <img src={allPhotos[currentPhotoIndex]} alt={local.nome} className="hero-image" />
        <div className="hero-overlay"></div>
        
        <button onClick={() => navigate(-1)} className="floating-btn back-button">
          <ArrowLeft size={20} />
        </button>

        <button onClick={() => toggleFavorite(local)} className="floating-btn favorite-button">
          <Heart size={20} className={favorite ? 'filled' : ''} fill={favorite ? 'currentColor' : 'none'} />
        </button>

        {allPhotos.length > 1 && (
          <>
            <button onClick={prevPhoto} className="carousel-nav-btn carousel-nav-prev"><ChevronLeft size={28} /></button>
            <button onClick={nextPhoto} className="carousel-nav-btn carousel-nav-next"><ChevronRight size={28} /></button>
            <div className="photo-indicators">
              {allPhotos.map((_, index) => (
                <button key={index} className={`photo-indicator ${index === currentPhotoIndex ? 'active' : ''}`} />
              ))}
            </div>
          </>
        )}
        <div className="hero-title-container"><h1 className="hero-title">{local.nome}</h1></div>
      </div>

      <div className="content-container">
        {/* Sobre o Local */}
        <section className="section">
          <h2 className="section-title">Sobre o Local</h2>
          <p className="description-text">{local.descricao}</p>
        </section>

        {/* Galeria Restaurada */}
        {carouselImages.length > 0 && (
          <section className="section">
            <div className="section-header">
              <h2 className="section-title">Galeria de Fotos</h2>
            </div>
            <div className="gallery-scroll-container">
              <button className="gallery-scroll-btn gallery-scroll-prev" onClick={() => document.getElementById("gallery-scroll-box").scrollLeft -= 300}>
                <ChevronLeft size={22} />
              </button>
              <button className="gallery-scroll-btn gallery-scroll-next" onClick={() => document.getElementById("gallery-scroll-box").scrollLeft += 300}>
                <ChevronRight size={22} />
              </button>
              <div id="gallery-scroll-box" className="photos-carousel">
                {carouselImages.map((img, index) => (
                  <div key={index} className="carousel-item">
                    <img src={img} alt={`${local.nome} - foto ${index + 2}`} className="carousel-image" />
                  </div>
                ))}
              </div>
            </div>
          </section>
        )}

        {/* Avaliações Restauradas e Corrigidas */}
        <section className="section reviews-section">
          <h2 className="section-title"><MessageSquare size={24} /> Avaliações e Comentários</h2>
          
          <div className="review-form-container">
            <h3>Deixe sua opinião</h3>
            {user ? (
              <form onSubmit={handleEnviarAvaliacao} className="review-form">
                <div className="star-rating">
                  {[1, 2, 3, 4, 5].map((star) => (
                    <Star
                      key={star}
                      size={32}
                      className={`star-icon ${(hoverNota || nota) >= star ? 'active' : ''}`}
                      onClick={() => setNota(star)}
                      onMouseEnter={() => setHoverNota(star)}
                      onMouseLeave={() => setHoverNota(0)}
                      fill={(hoverNota || nota) >= star ? "currentColor" : "none"}
                    />
                  ))}
                  {/* Restaurado o Label de nota */}
                  <span className="rating-label">{nota > 0 ? `${nota} estrelas` : "Selecione uma nota"}</span>
                </div>
                <textarea
                  placeholder="Conte sua experiência neste lugar..."
                  value={comentario}
                  onChange={(e) => setComentario(e.target.value)}
                  required
                />
                <button type="submit" disabled={enviando} className="submit-review-btn">
                  {enviando ? "Enviando..." : <>Enviar Comentário <Send size={18} /></>}
                </button>
              </form>
            ) : (
              <div className="login-prompt">
                <p>Você precisa estar logado para avaliar este lugar.</p>
                <button onClick={() => navigate("/login")} className="back-btn">Fazer Login</button>
              </div>
            )}
          </div>

          <div className="reviews-list">
            {avaliacoes.length > 0 ? (
              avaliacoes.map((av) => (
                <div key={av.id} className="review-card">
                  <div className="review-header-wrapper">
                    <div className="user-meta">
                      <div className="user-avatar-small"><User size={16} /></div>
                      <span className="user-email-text">{av.usuario_email || av.usuario}</span>
                    </div>
                    <div className="review-rating-date">
                      <div className="posted-stars-row">
                        {[...Array(5)].map((_, i) => (
                          <Star key={i} size={16} fill={i < av.nota ? "#f59e0b" : "none"} color={i < av.nota ? "#f59e0b" : "#d1d5db"} />
                        ))}
                      </div>
                      <span className="posted-date-text">{new Date(av.criado_em).toLocaleDateString('pt-BR')}</span>
                    </div>
                  </div>
                  <p className="posted-review-text">{av.comentario}</p>
                </div>
              ))
            ) : (
              <p className="no-reviews">Este lugar ainda não possui avaliações. Seja o primeiro!</p>
            )}
          </div>
        </section>

        {/* Localização ao final */}
        <section className="section">
          <h2 className="section-title">Localização</h2>
          {local.latitude && local.longitude && (
            <div className="map-container">
              <MapContainer center={[local.latitude, local.longitude]} zoom={15} style={{ width: "100%", height: "100%" }}>
                <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
                <Marker position={[local.latitude, local.longitude]} icon={customIcon}><Popup>{local.nome}</Popup></Marker>
              </MapContainer>
            </div>
          )}
        </section>

        {/* Informações Úteis Restauradas */}
        <section className="section">
          <h2 className="section-title">Informações Úteis</h2>
          <div className="info-card">
            <div className="info-item">
              <div className="info-icon-wrapper"><MapPin size={20} /></div>
              <div className="info-content">
                <span className="info-label">Endereço</span>
                <span className="info-value">{local.endereco}</span>
              </div>
            </div>
            {local.funcionamento && (
              <div className="info-item">
                <div className="info-icon-wrapper"><Clock size={20} /></div>
                <div className="info-content">
                  <span className="info-label">Funcionamento</span>
                  <span className="info-value">{local.funcionamento}</span>
                </div>
              </div>
            )}
            {local.contato && (
              <div className="info-item">
                <div className="info-icon-wrapper"><Phone size={20} /></div>
                <div className="info-content">
                  <span className="info-label">Contato</span>
                  <span className="info-value">{local.contato}</span>
                </div>
              </div>
            )}
          </div>
        </section>
      </div>
    </div>
  );
};

export default DetailsPage;