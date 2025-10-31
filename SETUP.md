# Guia de Configuração Rápida

## Pré-requisitos

- Docker e Docker Compose instalados
- Acesso ao servidor onde a aplicação será executada
- MongoDB Atlas já configurado (dados já existem)

## Passo a Passo

### 1. Configurar Back-end

```bash
cd back-end
cp env.exemplo .env
```

Edite `back-end/.env` e configure:
- `ALLOWED_ORIGINS`: URLs permitidas para CORS
  - Exemplo para IP privado: `http://192.168.1.100:3000`
  - Exemplo para domínio privado: `http://admin.nuuvik.local`

**Importante:** O `MONGODB_URL` já está configurado, não altere.

### 2. Configurar Front-end

```bash
cd front-end
cp env.example .env.local
```

Edite `front-end/.env.local`:
```env
NEXT_PUBLIC_API_URL=http://IP_DO_SERVIDOR:16010
```

Substitua `IP_DO_SERVIDOR` pelo IP real do servidor ou use domínio privado.

### 3. Executar com Docker

```bash
# Na raiz do projeto
docker-compose up -d
```

### 4. Verificar

```bash
# Ver logs
docker-compose logs -f

# Verificar status
docker-compose ps

# Testar health check
curl http://localhost:16010/health
```

### 5. Acessar

- Frontend: `http://IP_DO_SERVIDOR:3000`
- Backend: `http://IP_DO_SERVIDOR:16010`

## Configuração para IP Privado

Se estiver usando IP privado (ex: `192.168.1.100`):

1. **Back-end `.env`:**
   ```
   ALLOWED_ORIGINS=http://192.168.1.100:3000
   ```

2. **Front-end `.env.local`:**
   ```
   NEXT_PUBLIC_API_URL=http://192.168.1.100:16010
   ```

3. **Acesse:**
   - Frontend: `http://192.168.1.100:3000`
   - Backend: `http://192.168.1.100:16010`

## Configuração para Domínio Privado

Se estiver usando domínio privado (ex: `admin.nuuvik.local`):

1. Configure no `/etc/hosts` (ou equivalente):
   ```
   192.168.1.100  admin.nuuvik.local
   192.168.1.100  backend.nuuvik.local
   ```

2. **Back-end `.env`:**
   ```
   ALLOWED_ORIGINS=http://admin.nuuvik.local
   ```

3. **Front-end `.env.local`:**
   ```
   NEXT_PUBLIC_API_URL=http://backend.nuuvik.local:16010
   ```

4. **Acesse:**
   - Frontend: `http://admin.nuuvik.local:3000`
   - Backend: `http://backend.nuuvik.local:16010`

## Troubleshooting

### CORS Error

Verifique se `ALLOWED_ORIGINS` no back-end inclui exatamente a URL que você está usando para acessar o front-end.

### Frontend não conecta ao Backend

Verifique:
1. Backend está rodando: `curl http://localhost:16010/health`
2. `NEXT_PUBLIC_API_URL` está correto no `.env.local`
3. Rede Docker está funcionando: `docker-compose ps`

### Portas já em uso

Se as portas 3000 ou 16010 estiverem ocupadas, edite `docker-compose.yml`:
```yaml
ports:
  - "3001:3000"  # Mude a porta externa
```
