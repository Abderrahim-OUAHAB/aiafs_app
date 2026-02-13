import React from 'react';
import { TrendingUp, TrendingDown, AlertCircle, Clock } from 'lucide-react';
import { KPI } from '../types';

interface KPIsProps {
  kpis: KPI;
}

const KPIs: React.FC<KPIsProps> = ({ kpis }) => {
  const statusColors = {
    normal: { bg: 'bg-green-900/30', border: 'border-green-500', text: 'text-green-400' },
    vigilance: { bg: 'bg-orange-900/30', border: 'border-orange-500', text: 'text-orange-400' },
    alert: { bg: 'bg-red-900/30', border: 'border-red-500', text: 'text-red-400' },
  };

  const statusMessages = {
    normal: '🟢 Normal',
    vigilance: '🟠 Vigilance',
    alert: '🔴 ALERTE',
  };

  const colors = statusColors[kpis.level_status];

  return (
    <div className={`border-l-4 ${colors.border} ${colors.bg} p-6 rounded-lg space-y-4`}>
      {/* Titre */}
      <h3 className={`text-xl font-bold ${colors.text}`}>
        {statusMessages[kpis.level_status]}
      </h3>

      {/* Niveau d'eau */}
      <div className="flex items-center justify-between">
        <span className="text-gray-400">Niveau Actuel</span>
        <span className={`text-3xl font-bold ${colors.text}`}>
          {kpis.current_level.toFixed(2)}m
        </span>
      </div>

      {/* Tendance */}
      <div className="flex items-center justify-between bg-gray-900/50 p-3 rounded">
        <div className="flex items-center gap-2">
          {kpis.trend.direction === 'rising' ? (
            <TrendingUp size={20} className="text-red-400" />
          ) : kpis.trend.direction === 'falling' ? (
            <TrendingDown size={20} className="text-green-400" />
          ) : (
            <span className="text-2xl">→</span>
          )}
          <span className="text-gray-300">Tendance</span>
        </div>
        <span className={`font-bold ${
          kpis.trend.direction === 'rising' ? 'text-red-400' :
          kpis.trend.direction === 'falling' ? 'text-green-400' :
          'text-gray-400'
        }`}>
          {kpis.trend.symbol} {kpis.trend.percentage > 0 ? '+' : ''}{kpis.trend.percentage}%
        </span>
      </div>

      {/* Vitesse de changement */}
      <div className="flex items-center justify-between bg-gray-900/50 p-3 rounded">
        <span className="text-gray-300">Vitesse de Changement</span>
        <span className={`font-bold ${
          kpis.rate_of_change > 0 ? 'text-orange-400' : 'text-blue-400'
        }`}>
          {kpis.rate_of_change > 0 ? '+' : ''}{kpis.rate_of_change.toFixed(3)} m/h
        </span>
      </div>

      {/* Pic estimé */}
      {kpis.estimated_peak_time && (
        <div className="flex items-center gap-2 bg-blue-900/30 p-3 rounded border-l-2 border-blue-500">
          <Clock size={18} className="text-blue-400 flex-shrink-0" />
          <div>
            <p className="text-sm text-gray-400">Pic estimé</p>
            <p className="text-blue-400 font-bold">{kpis.estimated_peak_time}</p>
          </div>
        </div>
      )}

      {/* Min/Max 24h */}
      <div className="grid grid-cols-2 gap-2">
        <div className="bg-gray-900/50 p-3 rounded text-center">
          <p className="text-xs text-gray-500">Min 24h</p>
          <p className="text-blue-400 font-bold">{kpis.last_24h_min.toFixed(2)}m</p>
        </div>
        <div className="bg-gray-900/50 p-3 rounded text-center">
          <p className="text-xs text-gray-500">Max 24h</p>
          <p className="text-orange-400 font-bold">{kpis.last_24h_max.toFixed(2)}m</p>
        </div>
      </div>

      {/* Mise à jour */}
      <p className="text-xs text-gray-500 text-center">
        Mise à jour : {new Date(kpis.last_updated).toLocaleTimeString('fr-FR')}
      </p>
    </div>
  );
};

export default KPIs;
