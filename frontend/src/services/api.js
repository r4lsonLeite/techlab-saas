// Por padrão as chamadas são relativas ao próprio host que serviu a página.
// Isso é o que permite o app rodar localmente e ser acessado por outros PCs
// da rede sem nenhuma configuração: o backend serve a interface e a API na
// mesma porta, então "relativo" já aponta pro lugar certo em qualquer PC.
// Em desenvolvimento (`npm run dev`), o proxy do Vite (vite.config.js)
// encaminha essas mesmas chamadas para o backend local na porta 8000.
// Só é preciso definir VITE_API_URL se a interface for hospedada separada
// do backend (ex.: voltar a usar Vercel + Render).
export const API_BASE_URL = import.meta.env.VITE_API_URL || '';
const API_URL = API_BASE_URL;

// ==============================
// CORREÇÃO: FUNÇÃO EXCLUSIVA PARA LOGIN
// ==============================
// Esta função não exige token e formata os dados no padrão OAuth2 do FastAPI.
export const loginFetch = async (endpoint, email, senha) => {
  const params = new URLSearchParams();
  params.append('username', email); // FastAPI exige o nome 'username'
  params.append('password', senha);

  const res = await fetch(`${API_URL}${endpoint}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded', // Padrão obrigatório de login do FastAPI
    },
    body: params
  });

  if (!res.ok) {
    const errorText = await res.text();
    throw new Error(errorText || "Erro de comunicação com o servidor.");
  }

  return res.json();
};

// ==============================
// FUNÇÃO PARA AS DEMAIS ROTAS (MANTIDA A PROTEÇÃO)
// ==============================
export const apiFetch = async (endpoint, options = {}) => {
  const token = localStorage.getItem('techlab_token');

  if (!token) {
    // Retirado o window.location.href automático para evitar loops na tela de erro
    throw new Error("Sessão expirada. Faça login novamente.");
  }

  const res = await fetch(`${API_URL}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`,
      ...(options.headers || {})
    }
  });

  if (!res.ok) {
    const errorText = await res.text();
    throw new Error(errorText || "Erro de comunicação com o servidor.");
  }

  if (res.status === 204) return null;

  return res.json();
};

export const apiUpload = async (endpoint, formData) => {
  const token = localStorage.getItem('techlab_token');
  if (!token) throw new Error("Sessão expirada.");

  const res = await fetch(`${API_URL}${endpoint}`, {
    method: 'POST',
    headers: { 'Authorization': `Bearer ${token}` },
    body: formData
  });

  if (!res.ok) throw new Error(await res.text());
  return res.json();
};

