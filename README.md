# Nuuvik Admin Panel

Painel administrativo para gerenciamento de SaaS com backend FastAPI e frontend Next.js.

## Estrutura do Projeto

```
nuuvik.com-admin/
├── back-end/          # API FastAPI
├── front-end/         # Interface Next.js
├── docker-compose.yml # Orquestração dos serviços
└── README.md
```

## Configuração para Ambiente Privado/Isolado

Este projeto é configurado para ser acessado apenas via IP do servidor ou domínio privado, não sendo público na internet.

### Variáveis de Ambiente

#### Back-end (`back-end/.env`)

1. Copie `env.exemplo` para `.env`:
   ```bash
   cp back-end/env.exemplo back-end/.env
   ```

2. Configure as variáveis principais:
   - `MONGODB_URL`: URL de conexão do MongoDB Atlas
   - `JWT_SECRET_KEY`: Chave secreta para JWT (gere uma chave segura)
   - `ALLOWED_ORIGINS`: Origens permitidas para CORS (separadas por vírgula)
     - Exemplo: `http://192.168.1.100:3000,http://admin.nuuvik.local`

#### Front-end (`front-end/.env.local`)

```env
NEXT_PUBLIC_API_URL=http://IP_DO_SERVIDOR:16010
# ou se usar domínio privado:
# NEXT_PUBLIC_API_URL=http://backend.nuuvik.local:16010
```

## Instalação e Execução

### Opção 1: Docker Compose (Recomendado)

1. Configure os arquivos `.env` conforme descrito acima:
   ```bash
   # Back-end
   cp back-end/env.exemplo back-end/.env
   # Edite back-end/.env com suas configurações
   
   # Front-end
   cp front-end/env.example front-end/.env.local
   # Edite front-end/.env.local com a URL da API
   ```

2. (Opcional) Crie um arquivo `.env` na raiz para configurar variáveis do docker-compose:
   ```bash
   cp .env.example .env
   # Edite .env se necessário
   ```

3. Execute com Docker Compose:
   ```bash
   docker-compose up -d
   ```

4. Verifique os logs:
   ```bash
   docker-compose logs -f
   ```

5. Acesse:
   - Frontend: `http://IP_DO_SERVIDOR:3000` ou `http://localhost:3000`
   - Backend API: `http://IP_DO_SERVIDOR:16010` ou `http://localhost:16010`
   - Health Check: `http://IP_DO_SERVIDOR:16010/health` ou `http://localhost:16010/health`

**Importante:** Para acesso via IP privado, certifique-se de que:
- O firewall permite conexões nas portas 3000 e 16010
- O `ALLOWED_ORIGINS` no back-end inclui o IP que você está usando
- O `NEXT_PUBLIC_API_URL` no front-end aponta para o IP correto do backend

### Opção 2: Execução Manual

#### Back-end

```bash
cd back-end
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 16010
```

#### Front-end

```bash
cd front-end
pnpm install
pnpm build
pnpm start
```

## Configuração de CORS

O backend está configurado para aceitar requisições apenas das origens especificadas em `ALLOWED_ORIGINS`.

Para ambiente privado, configure com:
- IP do servidor: `http://192.168.1.100:3000`
- Domínio privado: `http://admin.nuuvik.local`

Múltiplas origens devem ser separadas por vírgula:
```
ALLOWED_ORIGINS=http://192.168.1.100:3000,http://admin.nuuvik.local
```

## Segurança

- ✅ Ambiente privado/isolado (não público)
- ✅ CORS configurado para origens específicas
- ✅ Autenticação via JWT
- ✅ Variáveis sensíveis em arquivos `.env`

## API Endpoints

### Autenticação
- `POST /api/auth/login` - Login
- `POST /api/auth/logout` - Logout
- `POST /api/auth/refresh-token` - Renovar token
- `GET /api/auth/me` - Dados do usuário atual

### Dashboard
- `GET /api/dashboard/profile` - Perfil do usuário
- `PATCH /api/dashboard/profile` - Atualizar perfil

### User Status
- `GET /api/user-status/status` - Status do usuário
- `PATCH /api/user-status/update` - Atualizar status
- `GET /api/user-status/progress` - Progresso do usuário

### Health Check
- `GET /health` - Status da API

## Desenvolvimento

### Back-end
```bash
cd back-end
uvicorn main:app --reload --host 0.0.0.0 --port 16010
```

### Front-end
```bash
cd front-end
pnpm dev
```

## Build para Produção

```bash
# Back-end
docker build -t nuuvik-backend ./back-end

# Front-end
docker build -t nuuvik-frontend ./front-end
```

## Notas

- O MongoDB Atlas já está configurado e os dados existem
- As variáveis de ambiente do banco já estão no back-end
- O ambiente é privado/isolado - acessível apenas via IP ou domínio privado
