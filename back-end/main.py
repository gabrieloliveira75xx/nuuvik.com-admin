from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from modules.auth import login_router, password_reset_router
from modules.dashboard import router as dashboard_router
from modules.user_status import router as user_status_router
from modules.admin import users_router, plans_router, stats_router
import os
import json
import logging
import asyncio
import datetime

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Nuuvik API")

# Configuração do CORS usando CORSMiddleware
# Ambiente privado/isolado - permite acesso via IP ou domínio privado
# Pode ser configurado via variável de ambiente ALLOWED_ORIGINS
allowed_origins_env = os.getenv("ALLOWED_ORIGINS", "*")
# Se ALLOWED_ORIGINS contém vírgula, trata como lista, senão como regex ou string
if "," in allowed_origins_env:
    allowed_origins = [origin.strip() for origin in allowed_origins_env.split(",")]
else:
    allowed_origins = allowed_origins_env if allowed_origins_env != "*" else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,
)

# Middleware customizado para logging e adicionar DB ao request
@app.middleware("http")
async def custom_middleware(request: Request, call_next):
    try:
        # Log da requisição
        logger.info(f"Request: {request.method} {request.url}")
        origin = request.headers.get("origin")
        logger.info(f"Headers: {request.headers}")
        
        # Adiciona o banco de dados ao state do request se disponível
        if hasattr(app, 'mongodb'):
            request.state.db = app.mongodb
        
        # Continua com a requisição
        response = await call_next(request)
        
        logger.info(f"Response headers: {response.headers}")
        logger.info(f"Response status: {response.status_code}")
        return response
    except Exception as e:
        logger.error(f"[MIDDLEWARE] ERROR: {str(e)}", exc_info=True)
        return Response(status_code=500, content=f"Middleware error: {str(e)}")

# Configuração do MongoDB Atlas
@app.on_event("startup")
async def startup_db_client():
    try:
        # Configurações do MongoDB Atlas
        mongodb_url = os.getenv("MONGODB_URL")
        if not mongodb_url:
            raise ValueError("MONGODB_URL environment variable is required")

        mongodb_ssl = os.getenv("MONGODB_SSL", "true").lower() == "true"
        mongodb_retry_writes = os.getenv("MONGODB_RETRY_WRITES", "true").lower() == "true"
        mongodb_retry_reads = os.getenv("MONGODB_RETRY_READS", "true").lower() == "true"
        mongodb_max_pool_size = int(os.getenv("MONGODB_MAX_POOL_SIZE", "50"))
        mongodb_min_pool_size = int(os.getenv("MONGODB_MIN_POOL_SIZE", "5"))
        mongodb_max_idle_time_ms = int(os.getenv("MONGODB_MAX_IDLE_TIME_MS", "60000"))
        mongodb_connect_timeout_ms = int(os.getenv("MONGODB_CONNECT_TIMEOUT_MS", "60000"))
        mongodb_socket_timeout_ms = int(os.getenv("MONGODB_SOCKET_TIMEOUT_MS", "60000"))
        mongodb_server_selection_timeout_ms = int(os.getenv("MONGODB_SERVER_SELECTION_TIMEOUT_MS", "60000"))
        mongodb_heartbeat_frequency_ms = int(os.getenv("MONGODB_HEARTBEAT_FREQUENCY_MS", "10000"))
        mongodb_wait_queue_timeout_ms = int(os.getenv("MONGODB_WAIT_QUEUE_TIMEOUT_MS", "30000"))

        # Configuração do cliente MongoDB com parâmetros otimizados
        app.mongodb_client = AsyncIOMotorClient(
            mongodb_url,
            ssl=mongodb_ssl,
            retryWrites=mongodb_retry_writes,
            retryReads=mongodb_retry_reads,
            maxPoolSize=mongodb_max_pool_size,
            minPoolSize=mongodb_min_pool_size,
            maxIdleTimeMS=mongodb_max_idle_time_ms,
            connectTimeoutMS=mongodb_connect_timeout_ms,
            socketTimeoutMS=mongodb_socket_timeout_ms,
            serverSelectionTimeoutMS=mongodb_server_selection_timeout_ms,
            heartbeatFrequencyMS=mongodb_heartbeat_frequency_ms,
            waitQueueTimeoutMS=mongodb_wait_queue_timeout_ms,
            # Configurações adicionais para melhorar a estabilidade
            directConnection=False,
            maxConnecting=10
        )
        
        # Testa a conexão com retry
        max_retries = 3
        retry_delay = 5
        
        for attempt in range(max_retries):
            try:
                await app.mongodb_client.admin.command('ping')
                logger.info("Successfully connected to MongoDB Atlas")
                break
            except Exception as e:
                if attempt < max_retries - 1:
                    logger.warning(f"MongoDB connection attempt {attempt + 1} failed: {e}. Retrying in {retry_delay} seconds...")
                    await asyncio.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff
                else:
                    logger.error(f"Failed to connect to MongoDB Atlas after {max_retries} attempts: {e}")
                    raise
        
        app.mongodb = app.mongodb_client[os.getenv("DATABASE_NAME", "nuuvik")]
        
        # Cria índices para a coleção user_status
        await _create_user_status_indexes()
        
        # Inicia o monitoramento de conexão
        asyncio.create_task(_monitor_connection())
        
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB Atlas: {e}")
        raise

async def _create_user_status_indexes():
    """
    Cria índices necessários para a coleção user_status.
    """
    try:
        db = app.mongodb
        collection = db.user_status
        
        # Índice único no user_id
        await collection.create_index("user_id", unique=True)
        
        # Índice no status para consultas rápidas
        await collection.create_index("status")
        
        # Índice no access_level para consultas rápidas
        await collection.create_index("access_level")
        
        # Índice composto para consultas de progresso
        await collection.create_index([
            ("introduction_completed", 1),
            ("setup_completed", 1),
            ("profile_completed", 1)
        ])
        
        logger.info("User status indexes created successfully")
        
    except Exception as e:
        logger.error(f"Failed to create user status indexes: {e}")
        # Não falha a aplicação se os índices não puderem ser criados

async def _monitor_connection():
    """
    Monitora a saúde da conexão MongoDB periodicamente.
    """
    while True:
        try:
            await asyncio.sleep(30)  # Verifica a cada 30 segundos
            if hasattr(app, 'mongodb_client'):
                await app.mongodb_client.admin.command('ping')
                logger.debug("MongoDB connection health check passed")
        except Exception as e:
            logger.warning(f"MongoDB connection health check failed: {e}")
            # Tenta reconectar se necessário
            try:
                await app.mongodb_client.admin.command('ping')
                logger.info("MongoDB connection recovered")
            except Exception as reconnect_error:
                logger.error(f"MongoDB reconnection failed: {reconnect_error}")

@app.on_event("shutdown")
async def shutdown_db_client():
    if hasattr(app, 'mongodb_client'):
        app.mongodb_client.close()
        logger.info("MongoDB connection closed")

# Rotas de autenticação
app.include_router(login_router, prefix="/api/auth", tags=["Authentication"])
app.include_router(password_reset_router, prefix="/api/auth", tags=["Authentication"])

# Inclui os routers dos módulos de manipulação de dados da conta
app.include_router(dashboard_router, tags=["Dashboard"])
app.include_router(user_status_router, prefix="/api", tags=["User Status"])

# Inclui os routers dos módulos administrativos
app.include_router(users_router)
app.include_router(plans_router)
app.include_router(stats_router)

# Rota de health check (também disponível em /api/health para compatibilidade)
@app.get("/health")
@app.get("/api/health")
async def health_check():
    try:
        # Verifica se o MongoDB está conectado
        if hasattr(app, 'mongodb_client'):
            await app.mongodb_client.admin.command('ping')
            mongodb_status = "connected"
        else:
            mongodb_status = "not_initialized"
    except Exception as e:
        mongodb_status = f"error: {str(e)}"
    
    return {
        "status": "healthy" if mongodb_status == "connected" else "degraded",
        "message": "Nuuvik API is running",
        "mongodb": mongodb_status,
        "timestamp": datetime.datetime.utcnow().isoformat()
    }

# Rota raiz
@app.get("/")
async def root():
    return {"message": "Welcome to Nuuvik API", "version": "1.0.0"} 