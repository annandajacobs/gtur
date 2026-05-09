import { useEffect, useState, useMemo } from "react";
import { Helmet } from "react-helmet";
import MapContainer from "../components/map/MapaContainer";
import CategoryTabs from "../components/map/CategoryTabs";
import { Map, Navigation, Clock, MapPin, ChevronRight } from "lucide-react";
import { getAllPlaces } from "../services/place.service";
import { calcularDistanciaKm, calcularTempo } from "../services/distance.service";
import "leaflet/dist/leaflet.css";
import "../styles/map.css";

const MapPage = () => {
  const [places, setPlaces] = useState([]);
  const [category, setCategory] = useState("praia");
  const [userLocation, setUserLocation] = useState(null);
  const [loading, setLoading] = useState(true);
  const [selectedPlace, setSelectedPlace] = useState(null);

  const categoryMap = {
    praia: "Praias",
    cultura: "Passeios Culturais",
    lazer: "Lazer",
    nossos_passeios: "Nossos Passeios"
  };

  useEffect(() => {
    const fetchPlaces = async () => {
      try {
        const response = await getAllPlaces();
        setPlaces(response);
      } catch (err) {
        console.error("Erro ao buscar lugares:", err);
      }
    };
    fetchPlaces();
  }, []);

  useEffect(() => {
    if (!navigator.geolocation) {
      console.warn("Geolocalização não suportada");
      Promise.resolve().then(() => setLoading(false));
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setUserLocation({
          lat: pos.coords.latitude,
          lng: pos.coords.longitude,
        });
        setLoading(false);
      },
      (err) => {
        console.error("Erro ao obter localização:", err);
        setLoading(false);
      },
      { enableHighAccuracy: true }
    );
  }, []);

  const placesWithDistance = useMemo(() => {
    if (!userLocation) return places.map(p => ({ ...p, distanceKm: null, tempoMin: null }));

    return places.map((place) => {
      const distanciaKm = calcularDistanciaKm(
        userLocation, {
          lat: place.latitude,
          lng: place.longitude
        });
      const tempoMin = calcularTempo(distanciaKm);
      return { ...place, distanceKm: distanciaKm, tempoMin };
    });
  }, [places, userLocation]);

  const filteredPlaces = useMemo(() => {
    const filtered = placesWithDistance.filter(
      (p) => p.categoria.nome === categoryMap[category]
    );

    return filtered.sort((a, b) => {
      if (a.distanceKm === null || b.distanceKm === null) return 0;
      return a.distanceKm - b.distanceKm;
    });
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [placesWithDistance, category]);

  const handleCategoryChange = (cat) => {
    setCategory(cat);
    setSelectedPlace(null);
  };

  const handlePlaceClick = (place) => {
    setSelectedPlace(selectedPlace?.id === place.id ? null : place);
  };

  const openInMaps = (place) => {
    const url = `https://www.google.com/maps/dir/?api=1&destination=${place.latitude},${place.longitude}`;
    window.open(url, "_blank");
  };

  return (
    <>
      <Helmet>
        <title>Mapa Interativo | Gtur </title>
        <meta name="description" content="Encontre praias, museus e pontos turísticos em Alagoas através do nosso mapa com geolocalização em tempo real." />
        <meta property="og:title" content="Mapa Interativo Gtur" />
        <meta property="og:description" content="Veja a distância e o tempo de chegada aos melhores destinos de Maceió." />
      </Helmet>
      
      {/* <PageTitle title="Mapa" icon={Map} /> */}
      
      <div className="map-page">
        <div className="map-header">
          <div className="map-header-info">
            <span className="places-count">{filteredPlaces.length} lugares</span>
            {userLocation && (
              <span className="location-status">
                <span className="location-dot"></span>
                Localização ativa
              </span>
            )}
          </div>
        </div>

        <CategoryTabs selected={category} onSelect={handleCategoryChange} />

        <div className="map-wrapper">
          <MapContainer
            places={filteredPlaces}
            userLocation={userLocation}
            loading={loading}
          />
        </div>

        <div className="places-section">
          <h2 className="places-section-title">Lugares Próximos</h2>
          
          <div className="places-list">
            {filteredPlaces.map((place, index) => (
              <div 
                key={place.id} 
                className={`place-card ${selectedPlace?.id === place.id ? 'place-card-selected' : ''}`}
                onClick={() => handlePlaceClick(place)}
                style={{ animationDelay: `${index * 0.05}s` }}
              >
                <div className="place-card-header">
                  <div className="place-card-icon">
                    <MapPin size={18} />
                  </div>
                  <div className="place-card-content">
                    <h3 className="place-card-title">{place.nome}</h3>
                    <div className="place-card-meta">
                      <span className="place-card-distance">
                        <Navigation size={14} />
                        {place.distanceKm?.toFixed(1)} km
                      </span>
                      <span className="place-card-time">
                        <Clock size={14} />
                        {place.tempoMin} min
                      </span>
                    </div>
                  </div>
                  <ChevronRight 
                    size={20} 
                    className={`place-card-arrow ${selectedPlace?.id === place.id ? 'rotated' : ''}`} 
                  />
                </div>
                
                {selectedPlace?.id === place.id && (
                  <div className="place-card-actions">
                    <button 
                      className="btn-route"
                      onClick={(e) => {
                        e.stopPropagation();
                        openInMaps(place);
                      }}
                    >
                      <Navigation size={16} />
                      Abrir rota no Maps
                    </button>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>
    </>
  );
};

export default MapPage;