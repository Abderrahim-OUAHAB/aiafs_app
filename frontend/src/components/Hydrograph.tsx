import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { WaterLevelData, PredictionsResponse } from '../types';

interface HydrographProps {
  historical: WaterLevelData[];
  predictions: PredictionsResponse;
}

const Hydrograph: React.FC<HydrographProps> = ({ historical, predictions }) => {
  // Préparer les données pour le graphique
  const chartData = [
    // Données historiques
    ...historical.map(h => ({
      time: new Date(h.timestamp).toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' }),
      level: h.level_meters,
      type: 'actual',
    })),
    // Prédictions
    ...predictions.predictions.map(p => ({
      time: new Date(p.predicted_timestamp).toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' }),
      level: p.predicted_level,
      type: 'predicted',
    })),
  ];

  // Obtenir les valeurs min/max pour l'axe Y
  const allLevels = [
    ...historical.map(h => h.level_meters),
    ...predictions.predictions.map(p => p.predicted_level),
  ];
  const minLevel = Math.floor(Math.min(...allLevels) - 0.5);
  const maxLevel = Math.ceil(Math.max(...allLevels) + 0.5);

  return (
    <div className="w-full h-96 bg-gradient-to-b from-gray-700 to-gray-800 p-4 rounded-lg">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={chartData} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#444" />
          <XAxis 
            dataKey="time" 
            stroke="#999"
            angle={-45}
            textAnchor="end"
            height={100}
          />
          <YAxis 
            domain={[minLevel, maxLevel]}
            stroke="#999"
            label={{ value: 'Niveau (m)', angle: -90, position: 'insideLeft' }}
          />
          <Tooltip 
            contentStyle={{ backgroundColor: '#333', border: '1px solid #666' }}
            labelStyle={{ color: '#fff' }}
            formatter={(value: any) => [`${value.toFixed(2)}m`, 'Niveau']}
          />
          <Legend />
          
          {/* Ligne des données historiques (bleue) */}
          <Line
            type="monotone"
            dataKey="level"
            stroke="#3B82F6"
            dot={false}
            strokeWidth={2}
            data={chartData.filter(d => d.type === 'actual')}
            name="Données réelles"
            isAnimationActive={false}
          />
          
          {/* Ligne des prédictions (rouge pointillée) */}
          <Line
            type="monotone"
            dataKey="level"
            stroke="#DC2626"
            dot={false}
            strokeWidth={2}
            strokeDasharray="5 5"
            data={chartData.filter(d => d.type === 'predicted')}
            name="Prédictions ML"
            isAnimationActive={false}
          />

          {/* Seuils*/}
          {/* Seuil d'alerte */}
          <Line
            type="stepAfter"
            dataKey={() => 3.8}
            stroke="#DC2626"
            dot={false}
            strokeWidth={1}
            strokeDasharray="2 2"
            name="Seuil d'alerte (3.8m)"
            isAnimationActive={false}
          />

          {/* Seuil de vigilance */}
          <Line
            type="stepAfter"
            dataKey={() => 3.0}
            stroke="#F97316"
            dot={false}
            strokeWidth={1}
            strokeDasharray="2 2"
            name="Seuil de vigilance (3.0m)"
            isAnimationActive={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};

export default Hydrograph;
