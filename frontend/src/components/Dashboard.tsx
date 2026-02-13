import React, { useState, useEffect } from 'react';
import { AlertCircle, TrendingUp, TrendingDown } from 'lucide-react';
import { DashboardData } from '../types';
import APIClient from '../services/apiClient';
import Map from './Map';
import Hydrograph from './Hydrograph';
import KPIs from './KPIs';
import AlertBanner from './AlertBanner';

const Dashboard: React.FC = () => {
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const dashboardData = await APIClient.getDashboard();
        setData(dashboardData);
        setError(null);
      } catch (err) {
        setError('Erreur lors du chargement des données');
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchData();

    // Rafraîchir toutes les 5 minutes
    const interval = setInterval(fetchData, 5 * 60 * 1000);
    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-96">
        <div className="text-center">
          <div className="w-12 h-12 border-4 border-blue-500 border-t-transparent rounded-full animate-spin mx-auto mb-3"></div>
          <p className="text-gray-400">Chargement des données...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-900 border-2 border-red-500 p-6 rounded-lg text-white">
        <div className="flex items-center gap-3 mb-2">
          <AlertCircle size={24} />
          <h2 className="text-xl font-bold">Erreur</h2>
        </div>
        <p>{error}</p>
      </div>
    );
  }

  if (!data) {
    return <div className="text-white">Pas de données disponibles</div>;
  }

  return (
    <div className="space-y-6">
      {/* Alerte si nécessaire */}
      {data.alerts.active_alerts.length > 0 && (
        <AlertBanner alerts={data.alerts} />
      )}

      {/* Vue principale */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Carte (50% sur desktop) */}
        <div className="lg:col-span-2">
          <div className="bg-gray-800 rounded-lg shadow-lg overflow-hidden">
            <div className="h-96 lg:h-[500px]">
              <Map center={data.map_center} currentLevel={data.current_data.level_meters} />
            </div>
          </div>
        </div>

        {/* KPIs et Status (à droite) */}
        <div className="space-y-4">
          <KPIs kpis={data.kpis} />
        </div>
      </div>

      {/* Hydrogramme (pleine largeur) */}
      <div className="bg-gray-800 rounded-lg shadow-lg p-6">
        <h2 className="text-xl font-bold text-white mb-4">Hydrogramme Prédictif</h2>
        <Hydrograph 
          historical={data.historical_data}
          predictions={data.predictions}
        />
      </div>

      {/* Statistiques */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard 
          label="Niveau Actuel"
          value={`${data.current_data.level_meters.toFixed(2)}m`}
          status={data.kpis.level_status}
        />
        <StatCard 
          label="Min 24h"
          value={`${data.kpis.last_24h_min.toFixed(2)}m`}
          status="normal"
        />
        <StatCard 
          label="Max 24h"
          value={`${data.kpis.last_24h_max.toFixed(2)}m`}
          status="normal"
        />
        <StatCard 
          label="Tendance"
          value={data.kpis.trend.symbol}
          status={data.kpis.trend.direction === 'rising' ? 'alert' : 'normal'}
        />
      </div>
    </div>
  );
};

interface StatCardProps {
  label: string;
  value: string;
  status: 'normal' | 'vigilance' | 'alert';
}

const StatCard: React.FC<StatCardProps> = ({ label, value, status }) => {
  const colors = {
    normal: 'border-green-500 bg-green-900/20',
    vigilance: 'border-orange-500 bg-orange-900/20',
    alert: 'border-red-500 bg-red-900/20',
  };

  const textColors = {
    normal: 'text-green-400',
    vigilance: 'text-orange-400',
    alert: 'text-red-400',
  };

  return (
    <div className={`border-l-4 ${colors[status]} p-4 rounded-lg`}>
      <p className="text-gray-400 text-sm">{label}</p>
      <p className={`text-2xl font-bold ${textColors[status]}`}>{value}</p>
    </div>
  );
};

export default Dashboard;
