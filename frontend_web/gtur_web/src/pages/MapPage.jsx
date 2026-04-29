import { useEffect, useState, useMemo } from "react";
import { Helmet } from "react-helmet";
import MapContainer from "../components/map/MapaContainer";
import CategoryTabs from "../components/map/CategoryTabs";
import PageTitle from "../components/common/PageTitle";
import { Map } from "lucide-react";
import { getAllPlaces } from "../services/place.service";
import { calcularDistanciaKm, calcularTempo } from "../services/distance.service";
import "leaflet/dist/leaflet.css";
import "../styles/map.css";

const MapPage = () => {
  const [places, setPlaces] = useState([]);
  const [category, setCategory] = useState("praia");
  const [userLocation, setUserLocation] = useState(null);
  const [loading, setLoading] = useState(true);

  const categoryMap = {
    praia: "Praias",
    cultura: "Passeios Culturais",
    lazer: "Lazer",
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
  };

  return (
    <>
    <Helmet>
        <title>Mapa Interativo | Gtur - Explore Alagoas</title>
        <meta name="description" content="Encontre praias, museus e pontos turísticos em Alagoas através do nosso mapa com geolocalização em tempo real." />
        <meta property="og:title" content="Mapa Interativo Gtur" />
        <meta property="og:description" content="Veja a distância e o tempo de chegada aos melhores destinos de Maceió." />
    </Helmet>
    
    <PageTitle title="Mapa" icon={Map} />
    
    <div className="map-page">

      <CategoryTabs selected={category} onSelect={handleCategoryChange} />

      <MapContainer
        places={filteredPlaces}
        userLocation={userLocation}
        loading={loading}
      />

      <div className="places-list">
        {filteredPlaces.map((place) => (
          <div key={place.id} className="place-card">
            <h3 className="place-card-title">{place.nome}</h3>

            <p className="place-card-info place-card-distance">
              Distância: {place.distanceKm?.toFixed(2)} km
            </p>

            <p className="place-card-info place-card-time">
              Tempo estimado de carro: {place.tempoMin} min
            </p>
          </div>
        ))}
      </div>
    </div>
  </>
  );
};

export default MapPage;