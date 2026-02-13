#!/bin/bash

# Script de démarrage complet pour AIAFS Monitor
# Démarre backend FastAPI + frontend React

echo "======================================"
echo "AIAFS Monitor V1.0 - Démarrage"
echo "======================================"

# Couleurs pour le terminal
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Fonction pour arrêter proprement
cleanup() {
    echo -e "\n${YELLOW}Arrêt des serveurs...${NC}"
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo -e "${GREEN}Services arrêtés${NC}"
}

trap cleanup EXIT

# Vérifier PostgreSQL
echo -e "${YELLOW}Vérification de PostgreSQL...${NC}"
if ! pg_isready -h localhost -p 5432 > /dev/null 2>&1; then
    echo -e "${RED}✗ PostgreSQL ne semble pas actif${NC}"
    echo "Démarrer PostgreSQL avant de continuer"
    exit 1
fi
echo -e "${GREEN}✓ PostgreSQL est actif${NC}"

# Démarrer le backend
echo -e "\n${YELLOW}Démarrage du Backend FastAPI...${NC}"
cd backend
python app.py &
BACKEND_PID=$!
sleep 2

if ! curl -s http://localhost:8000/health > /dev/null; then
    echo -e "${RED}✗ Le backend n'a pas démarré${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Backend démarré (PID: $BACKEND_PID)${NC}"

# Démarrer le frontend
echo -e "\n${YELLOW}Démarrage du Frontend React...${NC}"
cd ../frontend
npm start &
FRONTEND_PID=$!
sleep 5

echo -e "${GREEN}✓ Frontend démarré (PID: $FRONTEND_PID)${NC}"

echo -e "\n${GREEN}======================================"
echo "Tous les services sont opérationnels!"
echo "======================================"
echo -e "API: ${YELLOW}http://localhost:8000${NC}"
echo -e "Docs API: ${YELLOW}http://localhost:8000/api/docs${NC}"
echo -e "Frontend: ${YELLOW}http://localhost:3000${NC}"
echo -e "\nAppuyez sur Ctrl+C pour arrêter${NC}\n"

# Wait for processes
wait
