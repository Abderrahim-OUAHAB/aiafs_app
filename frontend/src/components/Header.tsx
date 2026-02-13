import React from 'react';
import { AlertTriangle, MapPin, Clock } from 'lucide-react';

interface HeaderProps {
  title?: string;
  station?: string;
}

const Header: React.FC<HeaderProps> = ({
  title = 'AIAFS Monitor',
  station = 'Liane à Boulogne-sur-Mer'
}) => {
  const currentTime = new Date().toLocaleTimeString('fr-FR', { 
    hour: '2-digit', 
    minute: '2-digit',
    second: '2-digit'
  });

  return (
    <header className="bg-gradient-to-r from-blue-900 to-blue-800 text-white shadow-lg">
      <div className="container mx-auto px-4 py-6">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-3">
            <AlertTriangle size={32} className="text-yellow-400" />
            <div>
              <h1 className="text-3xl font-bold">{title}</h1>
              <p className="text-blue-100 text-sm">V1.0 - Tableau de Bord de Prévision des Crues</p>
            </div>
          </div>
          <div className="text-right">
            <div className="flex items-center gap-2 text-sm text-blue-100 mb-1">
              <Clock size={16} />
              {currentTime}
            </div>
            <div className="flex items-center gap-2 text-sm text-blue-100">
              <MapPin size={16} />
              {station}
            </div>
          </div>
        </div>
        
        <div className="h-0.5 bg-blue-700 rounded-full"></div>
      </div>
    </header>
  );
};

export default Header;
