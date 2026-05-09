/* eslint-disable no-unused-vars */
import { useEffect, useState, useContext } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { Helmet } from "react-helmet"; 
import { getLocalById } from "../services/locais.service";
import { Heart, ArrowLeft, MapPin, Clock, Phone, ChevronRight, ChevronLeft } from "lucide-react";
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
  const { toggleFavorite, isFavorite } = useContext(AppContext);

  const [local, setLocal] = useState(null);
  const [loading, setLoading] = useState(true);
  const [currentPhotoIndex, setCurrentPhotoIndex] = useState(0);

  useEffect(() => {
    const carregar = async () => {
      try {
        const response = await getLocalById(id);
        setLocal(response.data);
      } catch (err) {
        console.error("Erro ao carregar detalhes:", err);
      } finally {
        setLoading(false);
      }
    };

    carregar();
  }, [id]);

  if (loading) {
    return (
      <div className="details-loading">
        <div className="loading-spinner"></div>
        <p>Carregando...</p>
      </div>
    );
  }

  if (!local) {
    return (
      <div className="details-error">
        <p>Local não encontrado.</p>
        <button onClick={() => navigate(-1)} className="back-btn">
          Voltar
        </button>
      </div>
    );
  }

  const latitude = local?.latitude;
  const longitude = local?.longitude;
  const hasCoords = latitude !== undefined && longitude !== undefined && !isNaN(latitude) && !isNaN(longitude);

  const allPhotos = getImageUrls(local.fotos || []);
  const carouselImages = allPhotos.slice(1);

  const favorite = isFavorite(local);

  const handleFavoriteClick = () => {
    toggleFavorite(local);
  };

  const nextPhoto = () => {
    setCurrentPhotoIndex((prev) =>
      prev === allPhotos.length - 1 ? 0 : prev + 1
    );
  };

  const prevPhoto = () => {
    setCurrentPhotoIndex((prev) =>
      prev === 0 ? allPhotos.length - 1 : prev - 1
    );
  };

  return (
    <div className="details-page">
      <Helmet>
        <title>{`${local.nome} | Gtur - Explore Alagoas`}</title>
        <meta name="description" content={local.descricao?.substring(0, 160)} />
      </Helmet>

      <div className="hero-image-container">
        <img
          src={allPhotos[currentPhotoIndex]}
          alt={`${local.nome}`}
          className="hero-image"
        />
        <div className="hero-overlay"></div>
        <button onClick={() => navigate(-1)} className="floating-btn back-button">
          <ArrowLeft size={20} />
        </button>
        <button
          onClick={handleFavoriteClick}
          className="floating-btn favorite-button"
        >
          <Heart
            size={20}
            className={favorite ? 'filled' : ''}
            fill={favorite ? 'currentColor' : 'none'}
          />
        </button>
        {allPhotos.length > 1 && (
          <>
            <button onClick={prevPhoto} className="carousel-nav-btn carousel-nav-prev"><ChevronLeft size={28} /></button>
            <button onClick={nextPhoto} className="carousel-nav-btn carousel-nav-next"><ChevronRight size={28} /></button>
          </>
        )}
        <div className="hero-title-container">
          <h1 className="hero-title">{local.nome}</h1>
        </div>
      </div>

      <div className="content-container">
        {carouselImages.length > 0 && (
          <section className="section">
            <h2 className="section-title">Galeria de Fotos</h2>
            <div className="gallery-scroll-container">
              <div id="gallery-scroll-box" className="photos-carousel">
                {carouselImages.map((img, index) => (
                  <div key={index} className="carousel-item">
                    <img src={img} alt={`${local.nome}`} className="carousel-image" />
                  </div>
                ))}
              </div>
            </div>
          </section>
        )}

        <section className="section">
          <h2 className="section-title">Sobre o Local</h2>
          <p className="description-text">{local.descricao}</p>
        </section>

        <section className="section">
          <h2 className="section-title">Localização</h2>
          {!hasCoords ? (
            <div className="map-unavailable"><MapPin size={48} /><p>Coordenadas não disponíveis</p></div>
          ) : (
            <div className="map-container">
              <MapContainer
                center={[latitude, longitude]}
                zoom={15}
                scrollWheelZoom={false}
                style={{ width: "100%", height: "100%" }}
              >
                <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
                {}
                <Marker position={[latitude, longitude]} icon={customIcon}>
                  <Popup>{local.nome}</Popup>
                </Marker>
              </MapContainer>
            </div>
          )}
        </section>

        <section className="section">
          <h2 className="section-title">Informações Úteis</h2>
          <div className="info-card">
            <div className="info-item">
              <MapPin size={20} />
              <div className="info-content">
                <span className="info-label">Endereço</span>
                <span className="info-value">{local.endereco}</span>
              </div>
            </div>
          </div>
        </section>
      </div>
    </div>
  );
};

export default DetailsPage;