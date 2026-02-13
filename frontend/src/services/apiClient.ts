/**
 * Client API pour communiquer avec le backend FastAPI
 */
import axios, { AxiosInstance } from 'axios';
import { DashboardData, KPI, AlertsResponse, PredictionsResponse, StatusLevel } from '../types';

class APIClient {
  private client: AxiosInstance;
  private baseURL: string;

  constructor(baseURL: string = 'http://localhost:8000') {
    this.baseURL = baseURL;
    this.client = axios.create({
      baseURL: baseURL,
      headers: {
        'Content-Type': 'application/json',
      },
      timeout: 10000,
    });
  }

  /**
   * Récupère les données complètes du dashboard
   */
  async getDashboard(): Promise<DashboardData> {
    try {
      const response = await this.client.get('/api/dashboard');
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la récupération du dashboard:', error);
      throw error;
    }
  }

  /**
   * Récupère le niveau d'eau actuel
   */
  async getCurrentLevel() {
    try {
      const response = await this.client.get('/api/data/current');
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la récupération du niveau actuel:', error);
      throw error;
    }
  }

  /**
   * Récupère les données historiques (24h par défaut)
   */
  async getHistoricalData(hours: number = 24) {
    try {
      const response = await this.client.get('/api/data/historical', {
        params: { hours },
      });
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la récupération des données historiques:', error);
      throw error;
    }
  }

  /**
   * Récupère les prédictions pour les 5 prochaines heures
   */
  async getPredictions5Hours(): Promise<PredictionsResponse> {
    try {
      const response = await this.client.get('/api/predictions/5hours');
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la récupération des prédictions:', error);
      throw error;
    }
  }

  /**
   * Récupère les KPIs
   */
  async getKPIs(): Promise<KPI> {
    try {
      const response = await this.client.get('/api/kpis');
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la récupération des KPIs:', error);
      throw error;
    }
  }

  /**
   * Récupère le statut actuel
   */
  async getStatus(): Promise<StatusLevel> {
    try {
      const response = await this.client.get('/api/kpis/status');
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la récupération du statut:', error);
      throw error;
    }
  }

  /**
   * Récupère les alertes actives
   */
  async getAlerts(): Promise<AlertsResponse> {
    try {
      const response = await this.client.get('/api/alerts');
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la récupération des alertes:', error);
      throw error;
    }
  }

  /**
   * Testeur de connexion à l'API
   */
  async healthCheck(): Promise<boolean> {
    try {
      await this.client.get('/health');
      return true;
    } catch {
      return false;
    }
  }
}

export default new APIClient();
