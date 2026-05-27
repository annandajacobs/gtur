import { useEffect, useState, useMemo } from "react";
import { Helmet } from "react-helmet";
import MapContainer from "../components/map/MapaContainer";
import CategoryTabs from "../components/map/CategoryTabs";
import { Map, Navigation, Clock, MapPin, ChevronRight } from "lucide-react";
import { getAllPlaces } from "../services/place.service";
import { getPasseios } from "../services/locais.service"; 
import { calcularDistanciaKm, calcularTempo } from "../services/distance.service";
import "leaflet/dist/leaflet.css";
import "../styles/map.css";

const MapPage = () => {
  const [places, setPlaces] = useState([]);
  const [category, setCategory] = useState("praia");
  const [userLocation, setUserLocation] = useState(null);
  const [loadingPlaces, setLoadingPlaces] = useState(true);
  const [loadingLocation, setLoadingLocation] = useState(true);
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
        const [lugaresResponse, passeiosResponse] = await Promise.all([
          getAllPlaces().catch(() => []),
          getPasseios().catch(() => ({ data: [] }))
        ]);
        
        const listaLugaresRaw = Array.isArray(lugaresResponse) ? lugaresResponse : [];
        const listaLugares = listaLugaresRaw.map(l => ({ ...l, isPasseio: false }));
        
        let listaPasseiosRaw = [];
        if (passeiosResponse && passeiosResponse.data) {
          listaPasseiosRaw = Array.isArray(passeiosResponse.data) ? passeiosResponse.data : [];
        }
        
        const listaPasseios = listaPasseiosRaw.map(p => {
          const lat = p.latitude ?? p.lugar?.latitude;
          const lng = p.longitude ?? p.lugar?.longitude;
          return {
            ...p,
            isPasseio: true,
            latitude: lat ? Number(lat) : undefined,
            longitude: lng ? Number(lng) : undefined
          };
        });
        
        setPlaces([...listaLugares, ...listaPasseios]);
      } catch (err) {
        console.error("Erro ao buscar lugares e passeios:", err);
      } finally {
        setLoadingPlaces(false);
      }
    };
    fetchPlaces();
  }, []);

  useEffect(() => {
    if (!navigator.geolocation) {
      console.warn("Geolocalização não suportada");
      setLoadingLocation(false);
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setUserLocation({
          lat: pos.coords.latitude,
          lng: pos.coords.longitude,
        });
        setLoadingLocation(false);
      },
      (err) => {
        console.error("Erro ao obter localização:", err);
        setLoadingLocation(false);
      },
      { enableHighAccuracy: true }
    );
  }, []);

  const placesWithDistance = useMemo(() => {
    const listaValida = Array.isArray(places) ? places : [];

    if (!userLocation) return listaValida.map(p => ({ ...p, distanceKm: null, tempoMin: null }));

    return listaValida.map((place) => {
      if (!place || place.latitude === undefined || place.longitude === undefined || place.latitude === null || place.longitude === null) {
        return { ...place, distanceKm: null, tempoMin: null };
      }

      const distanciaKm = calcularDistanciaKm(userLocation, { lat: place.latitude, lng: place.longitude });
      const tempoMin = calcularTempo(distanciaKm);
      return { ...place, distanceKm: distanciaKm, tempoMin };
    });
  }, [places, userLocation]);

  const filteredPlaces = useMemo(() => {
    return placesWithDistance.filter((p) => {
      if (!p) return false;
      if (category === "nossos_passeios") return p.isPasseio === true;
      return p.isPasseio === false && p.categoria?.nome === categoryMap[category];
    }).sort((a, b) => {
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
    const currentUniqueId = place.isPasseio ? `passeio-${place.id}` : `lugar-${place.id}`;
    const selectedUniqueId = selectedPlace ? (selectedPlace.isPasseio ? `passeio-${selectedPlace.id}` : `lugar-${selectedPlace.id}`) : null;
    setSelectedPlace(currentUniqueId === selectedUniqueId ? null : place);
  };

  const openInMaps = (place) => {
    if (!place || place.latitude === undefined || place.longitude === undefined || place.latitude === null || place.longitude === null) return;
    const url = `https://www.google.com/maps/search/?api=1&query=${place.latitude},${place.longitude}`;
    window.open(url, "_blank");
  };

  const isCardSelected = (place) => {
    if (!selectedPlace || !place) return false;
    const currentUniqueId = place.isPasseio ? `passeio-${place.id}` : `lugar-${place.id}`;
    const selectedUniqueId = selectedPlace.isPasseio ? `passeio-${selectedPlace.id}` : `lugar-${selectedPlace.id}`;
    return currentUniqueId === selectedUniqueId;
  };

  return (
    <>
      <Helmet>
        <title>Mapa Interativo | Gtur </title>
        <meta name="description" content="Encontre praias, museus e pontos turísticos em Alagoas através do nosso mapa com geolocalização em tempo real." />
        <meta property="og:title" content="Mapa Interativo Gtur" />
        <meta property="og:description" content="Veja a distância e o tempo de chegada aos melhores destinos de Maceió." />
      </Helmet>
      
      <div className="map-page">
        <div className="map-header">
          <div className="map-header-info">
            <span className="places-count">
              {loadingPlaces ? "Carregando..." : `${filteredPlaces.length} lugares`}
            </span>
            {!loadingLocation && userLocation && (
              <span className="location-status">
                <span className="location-dot"></span>
                Localização ativa
              </span>
            )}
            {loadingLocation && (
              <span className="location-status">
                <span className="location-dot" style={{ background: "#f59e0b" }}></span>
                Obtendo localização...
              </span>
            )}
          </div>
        </div>

        <CategoryTabs selected={category} onSelect={handleCategoryChange} />

        <div className="map-wrapper">
          <MapContainer
            places={filteredPlaces}
            userLocation={userLocation}
            loading={loadingLocation}
          />
        </div>

        <div className="places-section">
          <h2 className="places-section-title">Lugares Próximos</h2>
          
          <div className="places-list">
            {loadingPlaces ? (
              <>
                <div className="skeleton-carousel" style={{ height: "80px", marginBottom: "0.75rem" }} />
                <div className="skeleton-carousel" style={{ height: "80px", marginBottom: "0.75rem" }} />
                <div className="skeleton-carousel" style={{ height: "80px", marginBottom: "0.75rem" }} />
              </>
            ) : filteredPlaces.length === 0 ? (
              <p className="no-places-msg" style={{ padding: "1rem", color: "#6b7280", textAlign: "center" }}>
                Nenhum local ou passeio disponível para esta categoria.
              </p>
            ) : (
              filteredPlaces.map((place, index) => {
                const cardKey = place.isPasseio ? `passeio-${place.id}` : `lugar-${place.id}`;
                const cardSelected = isCardSelected(place);

                return (
                  <div 
                    key={cardKey} 
                    className={`place-card ${cardSelected ? 'place-card-selected' : ''}`}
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
                            {place.distanceKm !== null && place.distanceKm !== undefined ? `${place.distanceKm.toFixed(1)} km` : "-- km"}
                          </span>
                          <span className="place-card-time">
                            <Clock size={14} />
                            {place.tempoMin !== null && place.tempoMin !== undefined ? `${place.tempoMin} min` : "-- min"}
                          </span>
                        </div>
                      </div>
                      <ChevronRight 
                        size={20} 
                        className={`place-card-arrow ${cardSelected ? 'rotated' : ''}`} 
                      />
                    </div>
                    
                    {cardSelected && (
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
                );
              })
            )}
          </div>
        </div>
      </div>
    </>
  );
};

export default MapPage;