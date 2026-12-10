#!/usr/bin/env bash
# Prepara e inicia o TechLab como um app local, acessível por outros PCs
# da mesma rede. Uso: ./start.sh
set -e

cd "$(dirname "$0")"

echo "== TechLab: preparando backend =="
cd backend
if [ ! -d venv ]; then
  python3 -m venv venv
fi
source venv/bin/activate
pip install -q -r requirements.txt

echo "== TechLab: preparando frontend =="
cd ../frontend
if [ ! -d node_modules ]; then
  npm install
fi
npm run build

cd ../backend/app

IP=$( (hostname -I 2>/dev/null || ipconfig getifaddr en0 2>/dev/null || true) | awk '{print $1}')

echo ""
echo "=================================================================="
echo " TechLab rodando!"
echo ""
echo " Neste PC:            http://localhost:8000"
if [ -n "$IP" ]; then
  echo " De outro PC na rede: http://$IP:8000"
fi
echo ""
echo " Primeiro acesso -> admin@techlab.local / admin123 (troque a senha)"
echo "=================================================================="
echo ""

exec uvicorn main:app --host 0.0.0.0 --port 8000
