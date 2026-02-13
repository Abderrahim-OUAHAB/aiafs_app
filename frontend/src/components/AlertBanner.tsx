import React, { useEffect, useState } from 'react';
import { AlertTriangle, XCircle } from 'lucide-react';
import { AlertsResponse } from '../types';

interface AlertBannerProps {
  alerts: AlertsResponse;
}

const AlertBanner: React.FC<AlertBannerProps> = ({ alerts }) => {
  const [isVisible, setIsVisible] = useState(true);

  if (!isVisible || alerts.active_alerts.length === 0) {
    return null;
  }

  const highestAlert = alerts.highest_alert_level;
  
  const alertConfig = {
    info: { bg: 'bg-blue-900', border: 'border-blue-500', text: 'text-blue-100' },
    vigilance: { bg: 'bg-orange-900', border: 'border-orange-500', text: 'text-orange-100' },
    alert: { bg: 'bg-red-900', border: 'border-red-500', text: 'text-red-100' },
  };

  const config = alertConfig[highestAlert || 'info'];

  return (
    <div className={`border-l-4 ${config.border} ${config.bg} p-4 rounded-lg ${config.text} flex items-start justify-between`}>
      <div className="flex items-start gap-3 flex-1">
        <AlertTriangle 
          size={24} 
          className={highestAlert === 'alert' ? 'animate-pulse' : ''}
        />
        <div>
          <h3 className="font-bold text-lg">
            {highestAlert === 'alert' && '🔴 ALERTE CRUE'}
            {highestAlert === 'vigilance' && '🟠 VIGILANCE'}
            {highestAlert === 'info' && '🔵 INFORMATION'}
          </h3>
          <div className="space-y-1 mt-2">
            {alerts.active_alerts.map((alert) => (
              <p key={alert.id} className="text-sm">
                {alert.message}
              </p>
            ))}
          </div>
        </div>
      </div>
      <button
        onClick={() => setIsVisible(false)}
        className="text-gray-300 hover:text-white transition-colors flex-shrink-0"
      >
        <XCircle size={20} />
      </button>
    </div>
  );
};

export default AlertBanner;
