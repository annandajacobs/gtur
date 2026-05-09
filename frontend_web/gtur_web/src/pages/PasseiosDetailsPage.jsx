import { useEffect, useState, useContext } from "react";
import { useParams, useNavigate } from "react-router-dom";
import {
  ArrowLeft, Star, MessageCircle, ChevronLeft, ChevronRight,
  MapPin, Clock, Users, Shield, Send, X, ZoomIn, Calendar
} from "lucide-react";
import { getCulturalTourById } from "../services/destination.service";
import { getAvaliacoesPasseio, criarAvaliacaoPasseio } from "../services/avaliacaoPasseios.service";
import AppContext from "../context/AppContext";
import { getImageUrls } from "../utils/imageUrl";
import "../styles/passeiosDetails.css";

const formatPrice = (p) =>
  p != null
    ? new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" }).format(p)
    : null;

const formatDate = (iso) =>
  new Date(iso).toLocaleDateString("pt-BR", { day: "2-digit", month: "short", year: "numeric" });

const avg = (arr) =>
  arr.length ? (arr.reduce((s, a) => s + a.nota, 0) / arr.length).toFixed(1) : null;

function StarRating({ value, onChange, size = 24, readOnly = false }) {
  const [hover, setHover] = useState(0);
  return (
    <div className="star-rating" aria-label={`Nota: ${value} de 5`}>
      {[1, 2, 3, 4, 5].map((n) => (
        <button
          key={n}
          type="button"
          className={`star-btn ${(hover || value) >= n ? "active" : ""}`}
          style={{ fontSize: size }}
          onMouseEnter={() => !readOnly && setHover(n)}
          onMouseLeave={() => !readOnly && setHover(0)}
          onClick={() => !readOnly && onChange?.(n)}
          disabled={readOnly}
          aria-label={`${n} estrela${n > 1 ? "s" : ""}`}
        >
          ★
        </button>
      ))}
    </div>
  );
}

function RatingBar({ label, value }) {
  return (
    <div className="rating-bar-row">
      <span className="rating-bar-label">{label}</span>
      <div className="rating-bar-track">
        <div className="rating-bar-fill" style={{ width: `${(value / 5) * 100}%` }} />
      </div>
      <span className="rating-bar-value">{value}</span>
    </div>
  );
}

export default function PasseioDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useContext(AppContext) || {};

  const [passeio, setPasseio] = useState(null);
  const [avaliacoes, setAvaliacoes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [currentPhotoIndex, setCurrentPhotoIndex] = useState(0);
  const [lightbox, setLightbox] = useState(null);
  const [activeTab, setActiveTab] = useState("descricao");

  const [nota, setNota] = useState(0);
  const [comentario, setComentario] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [submitMsg, setSubmitMsg] = useState(null);

  useEffect(() => {
    const load = async () => {
      try {
        const [tourData, reviewData] = await Promise.all([
          getCulturalTourById(id),
          getAvaliacoesPasseio(id),
        ]);
        setPasseio(tourData);
        setAvaliacoes(Array.isArray(reviewData) ? reviewData : []);
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [id]);

  useEffect(() => {
    if (lightbox === null) return;
    const fotos = passeio?.fotos || [];
    const onKey = (e) => {
      if (e.key === "ArrowRight") setLightbox((i) => (i + 1) % fotos.length);
      if (e.key === "ArrowLeft") setLightbox((i) => (i - 1 + fotos.length) % fotos.length);
      if (e.key === "Escape") setLightbox(null);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [lightbox, passeio]);

  const handleSubmitReview = async (e) => {
    e.preventDefault();
    if (!nota) return setSubmitMsg({ type: "error", text: "Selecione uma nota." });
    setSubmitting(true);
    try {
      const res = await criarAvaliacaoPasseio(id, { nota, comentario });
      setAvaliacoes((prev) => [res, ...prev]);
      setNota(0);
      setComentario("");
      setSubmitMsg({ type: "success", text: "Avaliação enviada! Obrigado." });
    } catch (err) {
      const msg = err?.response?.data?.detail || "Erro ao enviar avaliação. Tente novamente.";
      setSubmitMsg({ type: "error", text: msg });
    } finally {
      setSubmitting(false);
    }
  };

  const handleWhatsApp = () => {
    const msg = `Olá! Gostaria de reservar o passeio: ${passeio.nome}${passeio.preco ? ` - ${formatPrice(passeio.preco)}` : ""}. Pode me passar mais informações?`;
    window.open(`https://wa.me/5582999999999?text=${encodeURIComponent(msg)}`, "_blank");
  };

  if (loading) {
    return (
      <div className="detail-loading">
        <div className="detail-spinner" />
        <p>Carregando passeio...</p>
      </div>
    );
  }

  if (!passeio) {
    return (
      <div className="detail-not-found">
        <p>Passeio não encontrado.</p>
        <button onClick={() => navigate(-1)}>Voltar</button>
      </div>
    );
  }

  const allPhotos = getImageUrls(passeio.fotos || []);
  const media = avg(avaliacoes);
  const distrib = [5, 4, 3, 2, 1].map((n) => ({
    nota: n,
    count: avaliacoes.filter((a) => a.nota === n).length,
  }));

  return (
    <div className="detail-page">

      <div className="hero-image-container">
        <img
          src={allPhotos[currentPhotoIndex]}
          alt={`${passeio.nome} - foto ${currentPhotoIndex + 1}`}
          className="hero-image"
        />
        <div className="hero-overlay"></div>
        <button onClick={() => navigate(-1)} className="floating-btn back-button">
          <ArrowLeft size={20} />
        </button>

        <div className="hero-title-container">
          <h1 className="hero-title">{passeio.nome}</h1>
        </div>
      </div>

      <div className="detail-body">

        <div className="detail-main">

          <div className="detail-header">
            <div>
              <h1 className="detail-title">{passeio.nome}</h1>
              {media && (
                <div className="detail-meta-rating">
                  <StarRating value={Math.round(Number(media))} readOnly size={16} />
                  <span className="meta-avg">{media}</span>
                  <span className="meta-count">({avaliacoes.length} avaliações)</span>
                </div>
              )}
            </div>
          </div>

          <div className="detail-tabs">
            {["descricao", "avaliações"].map((t) => (
              <button
                key={t}
                className={`detail-tab ${activeTab === t ? "active" : ""}`}
                onClick={() => setActiveTab(t)}
              >
                {t.charAt(0).toUpperCase() + t.slice(1)}
                {t === "avaliações" && avaliacoes.length > 0 && (
                  <span className="tab-badge">{avaliacoes.length}</span>
                )}
              </button>
            ))}
          </div>

          {activeTab === "descricao" && (
            <div className="tab-content">
              <p className="detail-description">
                {passeio.descricao || "Descrição não disponível."}
              </p>

              <div className="detail-includes">
                <h3>O que está incluído</h3>
                <div className="includes-grid">
                  {[
                    { icon: Users, text: "Guia bilíngue" },
                    { icon: Shield, text: "Seguro de viagem" },
                    { icon: Clock, text: "Pontualidade garantida" },
                    { icon: Calendar, text: "Flexibilidade de horário" },
                  ].map(({ icon: Icon, text }) => (
                    <div key={text} className="include-item">
                      <Icon size={16} />
                      <span>{text}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {activeTab === "avaliações" && (
            <div className="tab-content">

              {avaliacoes.length > 0 && (
                <div className="reviews-summary">
                  <div className="summary-score">
                    <span className="score-big">{media}</span>
                    <StarRating value={Math.round(Number(media))} readOnly size={20} />
                    <span className="score-sub">{avaliacoes.length} avaliações</span>
                  </div>
                  <div className="summary-bars">
                    {distrib.map(({ nota: n, count }) => (
                      <RatingBar
                        key={n}
                        label={`${n}★`}
                        value={avaliacoes.length ? ((count / avaliacoes.length) * 5).toFixed(1) : 0}
                      />
                    ))}
                  </div>
                </div>
              )}

              <div className="review-form-wrapper">
                <h3>Deixe sua avaliação</h3>

                {!user ? (
                  <div className="review-login-alert">
                    <span>Você precisa estar logado para avaliar este passeio.</span>
                    <button onClick={() => navigate("/login")} className="review-login-btn">
                      Fazer login
                    </button>
                  </div>
                ) : (
                  <form className="review-form" onSubmit={handleSubmitReview}>
                    <div className="form-row">
                      <label>Sua nota</label>
                      <StarRating value={nota} onChange={setNota} size={28} />
                    </div>
                    <div className="form-row">
                      <label htmlFor="comentario">Comentário <span>(opcional)</span></label>
                      <textarea
                        id="comentario"
                        rows={4}
                        placeholder="Conte como foi sua experiência..."
                        value={comentario}
                        onChange={(e) => setComentario(e.target.value)}
                      />
                    </div>
                    {submitMsg && (
                      <div className={`submit-msg ${submitMsg.type}`}>
                        {submitMsg.text}
                        <button type="button" onClick={() => setSubmitMsg(null)}><X size={14} /></button>
                      </div>
                    )}
                    <button type="submit" className="submit-btn" disabled={submitting}>
                      {submitting ? "Enviando..." : <><Send size={15} /> Enviar avaliação</>}
                    </button>
                  </form>
                )}
              </div>

              <div className="reviews-list">
                {avaliacoes.length === 0 ? (
                  <p className="reviews-empty">Nenhuma avaliação ainda. Seja o primeiro!</p>
                ) : (
                  avaliacoes.map((av, i) => (
                    <div key={i} className="review-card">
                      <div className="review-avatar">
                        {(av.usuario?.nome || av.usuario?.username || "U")[0].toUpperCase()}
                      </div>
                      <div className="review-body">
                        <div className="review-top">
                          <span className="reviewer-name">
                            {av.usuario?.nome || av.usuario?.username || "Visitante"}
                          </span>
                          <span className="review-date">{formatDate(av.criado_em)}</span>
                        </div>
                        <StarRating value={av.nota} readOnly size={14} />
                        {av.comentario && <p className="review-comment">{av.comentario}</p>}
                      </div>
                    </div>
                  ))
                )}
              </div>

            </div>
          )}
        </div>

        <aside className="detail-sidebar">
          <div className="booking-card">
            {passeio.preco != null && (
              <div className="booking-price">
                <span className="price-from">A partir de</span>
                <span className="price-valuee">{formatPrice(passeio.preco)}</span>
                <span className="price-per">/ pessoa</span>
              </div>
            )}

            {media && (
              <div className="booking-rating">
                <StarRating value={Math.round(Number(media))} readOnly size={14} />
                <span>{media} · {avaliacoes.length} avaliações</span>
              </div>
            )}

            <button className="booking-cta" onClick={handleWhatsApp}>
              <MessageCircle size={18} />
              Reservar via WhatsApp
            </button>

            <ul className="booking-perks">
              <li><Shield size={14} /> Cancelamento gratuito</li>
              <li><Users size={14} /> Passeio 100% privativo</li>
              <li><Clock size={14} /> Confirmação imediata</li>
            </ul>
          </div>
        </aside>

      </div>

      {lightbox !== null && fotos.length > 0 && (
        <div className="lightbox" onClick={() => setLightbox(null)}>
          <button className="lb-close" onClick={() => setLightbox(null)}><X size={24} /></button>
          <button
            className="lb-arrow lb-prev"
            onClick={(e) => { e.stopPropagation(); setLightbox((lightbox - 1 + fotos.length) % fotos.length); }}
          >
            <ChevronLeft size={32} />
          </button>
          <img
            src={fotos[lightbox].imagem}
            alt={`Foto ${lightbox + 1}`}
            onClick={(e) => e.stopPropagation()}
          />
          <button
            className="lb-arrow lb-next"
            onClick={(e) => { e.stopPropagation(); setLightbox((lightbox + 1) % fotos.length); }}
          >
            <ChevronRight size={32} />
          </button>
          <span className="lb-counter">{lightbox + 1} / {fotos.length}</span>
        </div>
      )}

    </div>
  );
}