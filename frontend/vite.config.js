import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// URL do backend local durante o desenvolvimento (`npm run dev`).
const BACKEND_URL = 'http://localhost:8000'

// Prefixos de rota da API (vistos nos routers do backend). Precisam ficar
// aqui porque as rotas não têm um prefixo comum (ex: "/api") — se um novo
// router com um novo prefixo for criado no backend, adicione-o também aqui.
const API_PATHS = [
  '/token', '/login', '/usuarios', '/clientes', '/produtos',
  '/solicitacoes', '/ordens-servico', '/vendas', '/dashboard',
  '/financeiro', '/lojas', '/uploads',
]

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    host: true, // permite acessar o servidor de dev a partir de outros PCs da rede
    proxy: Object.fromEntries(API_PATHS.map((path) => [path, BACKEND_URL])),
  },
})
