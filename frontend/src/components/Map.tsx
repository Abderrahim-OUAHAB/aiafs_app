import React from 'react';
import { MapContainer, TileLayer, Marker, Popup, Circle } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

// Icônes personnalisées
const getIcon = (status: 'normal' | 'vigilance' | 'alert') => {
  const colors = {
    normal: '#22C55E',
    vigilance: '#F97316',
    alert: '#DC2626',
  };

  return L.divIcon({
    className: 'custom-marker',
    html: `<div style="background-color: ${colors[status]}; width: 30px; height: 30px; border-radius: 50%; display: flex; align-items: center; justify-content: center; border: 3px solid white; box-shadow: 0 0 10px rgba(0,0,0,0.3);">
      <span style="color: white; font-weight: bold; font-size: 18px;">💧</span>
    </div>`,
    iconSize: [30, 30],
    iconAnchor: [15, 15],
  });
};

interface MapProps {
  center: {
    lat: number;
    lng: number;
    zoom: number;
  };
  currentLevel: number;
}

const Map: React.FC<MapProps> = ({ center, currentLevel }) => {
  // Déterminer le statut basé sur le niveau
  let status: 'normal' | 'vigilance' | 'alert' = 'normal';
  if (currentLevel >= 3.8) {
    status = 'alert';
  } else if (currentLevel >= 3.0) {
    status = 'vigilance';
  }

  return (
    <MapContainer
      center={[center.lat, center.lng]}
      zoom={center.zoom}
      style={{ width: '100%', height: '100%' }}
    >
      <TileLayer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
      />
      
      {/* Marqueur principal */}
      <Marker
        position={[center.lat, center.lng]}
        icon={getIcon(status)}
      >
        <Popup>
          <div className="font-bold">
            Liane à Boulogne-sur-Mer
            <br />
            <span className={
              status === 'alert' ? 'text-red-600' :
              status === 'vigilance' ? 'text-orange-600' :
              'text-green-600'
            }>
              {currentLevel.toFixed(2)}m
            </span>
          </div>
        </Popup>
      </Marker>

      {/* Zone de vigilance (cercle) */}
      {status !== 'normal' && (
        <Circle
          center={[center.lat, center.lng]}
          radius={2000}
          pathOptions={{
            color: status === 'alert' ? '#DC2626' : '#F97316',
            fillColor: status === 'alert' ? '#DC2626' : '#F97316',
            fillOpacity: 0.1,
            weight: 2,
            dashArray: '5, 5',
          }}
        />
      )}
    </MapContainer>
  );
};

export default Map;
