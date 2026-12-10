# TechLab

Sistema de gestão para assistência técnica (clientes, ordens de serviço,
estoque, vendas, financeiro e equipe).

## Rodando localmente na rede do PC/loja

O app roda como um único processo: o backend (FastAPI) serve a API **e**
a interface já compilada, tudo na mesma porta (`8000`). Isso significa que
qualquer computador conectado à mesma rede (Wi-Fi ou cabo) consegue acessar
o sistema completo só abrindo o endereço do PC que estiver rodando o app —
sem instalar nada nos outros PCs.

### Pré-requisitos (apenas no PC que vai "hospedar" o app)

- [Python 3.11+](https://www.python.org/downloads/)
- [Node.js 20+](https://nodejs.org/)

### Como iniciar

**Windows:** dê dois cliques em `start.bat` (ou rode-o pelo Prompt de
Comando/PowerShell).

**Linux/Mac:**
```bash
./start.sh
```

Na primeira vez o script instala as dependências e compila a interface;
isso pode levar alguns minutos. Nas próximas vezes é bem mais rápido. No
final ele mostra algo como:

```
Neste PC:            http://localhost:8000
De outro PC na rede: http://192.168.0.12:8000
```

- No próprio PC, acesse `http://localhost:8000`.
- Nos demais PCs da rede, abra o endereço "De outro PC na rede" no navegador.

Login inicial: **admin@techlab.local** / **admin123** (troque a senha pelo
próprio painel, em Controle de Equipe, assim que entrar).

### Liberando no firewall (Windows)

Na primeira vez que rodar, o Firewall do Windows pode perguntar se permite
que o Python/uvicorn aceite conexões de rede — clique em **Permitir
acesso**. Se isso não aparecer e os outros PCs não conseguirem acessar,
libere manualmente a porta `8000` (TCP) no Firewall do Windows Defender.

### Banco de dados

Por padrão o app usa um arquivo SQLite único (`data/techlab.db`, criado
automaticamente) — não precisa instalar nenhum servidor de banco de dados.
Todos os PCs da rede enxergam os mesmos dados porque todos acessam o
*mesmo* processo (o do PC que rodou o `start`), e não uma cópia local.

Se preferir usar um Postgres (local ou na nuvem), basta definir
`DATABASE_URL` no arquivo `.env` dentro de `backend/` — nesse caso o app
usa esse banco em vez do SQLite.

### Desenvolvimento

Para mexer no código do frontend com recarregamento automático:

```bash
# um terminal: backend
cd backend/app && uvicorn main:app --reload --port 8000

# outro terminal: frontend
cd frontend && npm run dev
```

O Vite abre em `http://localhost:5173` e encaminha (`proxy`) as chamadas de
API para o backend em `http://localhost:8000` automaticamente (veja
`frontend/vite.config.js`).
