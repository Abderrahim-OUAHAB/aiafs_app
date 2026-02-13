import React, { useState, useEffect } from 'react';
import Header from './components/Header';
import Dashboard from './components/Dashboard';
import APIClient from './services/apiClient';

const App: React.FC = () => {
  const [isConnected, setIsConnected] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const checkConnection = async () => {
      try {
        const connected = await APIClient.healthCheck();
        setIsConnected(connected);
      } catch (error) {
        console.error('Erreur de connexion:', error);
        setIsConnected(false);
      } finally {
        setIsLoading(false);
      }
    };

    checkConnection();
  }, []);

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-900">
        <div className="text-center">
          <div className="w-16 h-16 border-4 border-blue-500 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <h1 className="text-2xl font-bold text-white">Chargement...</h1>
          <p className="text-gray-400 mt-2">AIAFS Monitor V1.0</p>
        </div>
      </div>
    );
  }

  if (!isConnected) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-red-900">
        <div className="text-center bg-red-800 p-8 rounded-lg">
          <h1 className="text-3xl font-bold text-white mb-4">🔴 Erreur de Connexion</h1>
          <p className="text-red-100 mb-4">Impossible de se connecter à l'API FastAPI</p>
          <p className="text-red-200 text-sm">
            Assurez-vous que le serveur est démarré: <code className="bg-red-900 px-2 py-1">http://localhost:8000</code>
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-900">
      <Header />
      <main className="container mx-auto px-4 py-6">
        <Dashboard />
      </main>
    </div>
  );
};

export default App;
