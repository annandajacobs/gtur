import { Marker, Popup } from "react-leaflet";
import L from "leaflet";

const placeIcon = new L.Icon({
  iconUrl: "https://cdn-icons-png.flaticon.com/512/684/684908.png",
  iconSize: [32, 32],
  iconAnchor: [16, 32],
  popupAnchor: [0, -32],
});

const PlaceMarkers = ({ places }) => {
  return (
    <>
      {(places || []).map((place) => {
        const lat = place.latitude;
        const lng = place.longitude;

        if (!lat || !lng) return null;

        const markerKey = place.isPasseio ? `marker-passeio-${place.id}` : `marker-lugar-${place.id}`;

        return (
          <Marker key={markerKey} position={[lat, lng]} icon={placeIcon}>
            <Popup>
              <strong>{place.nome}</strong>
              <br />
              {place.distanceKm
                ? `${place.distanceKm.toFixed(2)} km`
                : "Distância indisponível"}
            </Popup>
          </Marker>
        );
      })}
    </>
  );
};

export default PlaceMarkers;