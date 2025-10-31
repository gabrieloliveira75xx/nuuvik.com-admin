/**
 * Serviço de API para comunicação com o back-end
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:16010'

interface RequestOptions extends RequestInit {
  requireAuth?: boolean
}

class ApiError extends Error {
  constructor(
    public status: number,
    public statusText: string,
    message?: string
  ) {
    super(message || statusText)
    this.name = 'ApiError'
  }
}

/**
 * Cliente HTTP para fazer requisições ao back-end
 */
export class ApiClient {
  private baseUrl: string

  constructor(baseUrl: string = API_BASE_URL) {
    this.baseUrl = baseUrl
  }

  /**
   * Obtém o token de autenticação do localStorage
   */
  private getAuthToken(): string | null {
    if (typeof window === 'undefined') return null
    return localStorage.getItem('access_token')
  }

  /**
   * Faz uma requisição HTTP
   */
  private async request<T>(
    endpoint: string,
    options: RequestOptions = {}
  ): Promise<T> {
    const { requireAuth = true, ...fetchOptions } = options

    const headers: HeadersInit = {
      'Content-Type': 'application/json',
      ...fetchOptions.headers,
    }

    // Adiciona token de autenticação se necessário
    if (requireAuth) {
      const token = this.getAuthToken()
      if (token) {
        headers['Authorization'] = `Bearer ${token}`
      }
    }

    const url = `${this.baseUrl}${endpoint.startsWith('/') ? endpoint : `/${endpoint}`}`

    try {
      const response = await fetch(url, {
        ...fetchOptions,
        headers,
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}))
        throw new ApiError(
          response.status,
          response.statusText,
          errorData.detail || errorData.message || 'Erro na requisição'
        )
      }

      // Se a resposta não tem conteúdo, retorna vazio
      if (response.status === 204 || response.headers.get('content-length') === '0') {
        return {} as T
      }

      return await response.json()
    } catch (error) {
      if (error instanceof ApiError) {
        throw error
      }
      throw new Error(`Erro de conexão: ${error instanceof Error ? error.message : 'Erro desconhecido'}`)
    }
  }

  // Métodos HTTP
  async get<T>(endpoint: string, options?: RequestOptions): Promise<T> {
    return this.request<T>(endpoint, { ...options, method: 'GET' })
  }

  async post<T>(endpoint: string, data?: any, options?: RequestOptions): Promise<T> {
    return this.request<T>(endpoint, {
      ...options,
      method: 'POST',
      body: data ? JSON.stringify(data) : undefined,
    })
  }

  async patch<T>(endpoint: string, data?: any, options?: RequestOptions): Promise<T> {
    return this.request<T>(endpoint, {
      ...options,
      method: 'PATCH',
      body: data ? JSON.stringify(data) : undefined,
    })
  }

  async put<T>(endpoint: string, data?: any, options?: RequestOptions): Promise<T> {
    return this.request<T>(endpoint, {
      ...options,
      method: 'PUT',
      body: data ? JSON.stringify(data) : undefined,
    })
  }

  async delete<T>(endpoint: string, options?: RequestOptions): Promise<T> {
    return this.request<T>(endpoint, { ...options, method: 'DELETE' })
  }

  // Método público para requisições customizadas
  async rawRequest<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    return this.request<T>(endpoint, options as RequestOptions)
  }
}

// Instância padrão do cliente
export const apiClient = new ApiClient()

// Serviços específicos da API

export interface LoginCredentials {
  email: string
  password: string
}

export interface LoginResponse {
  access_token: string
  refresh_token: string
  token_type: string
  user: {
    id: string
    email: string
    first_name: string
    last_name: string
  }
  user_status?: any
}

/**
 * Serviço de autenticação
 */
export const authService = {
  /**
   * Faz login do usuário
   */
  async login(credentials: LoginCredentials): Promise<LoginResponse> {
    const response = await apiClient.post<LoginResponse>(
      '/api/auth/login',
      credentials,
      { requireAuth: false }
    )

    // Salva o token no localStorage
    if (typeof window !== 'undefined' && response.access_token) {
      localStorage.setItem('access_token', response.access_token)
      if (response.refresh_token) {
        localStorage.setItem('refresh_token', response.refresh_token)
      }
    }

    return response
  },

  /**
   * Faz logout
   */
  async logout(): Promise<void> {
    await apiClient.post('/api/auth/logout')
    if (typeof window !== 'undefined') {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
    }
  },

  /**
   * Obtém informações do usuário atual
   */
  async getCurrentUser(): Promise<any> {
    return apiClient.get('/api/auth/me')
  },

  /**
   * Renova o access token
   */
  async refreshToken(): Promise<{ access_token: string }> {
    const refreshToken = typeof window !== 'undefined' 
      ? localStorage.getItem('refresh_token') 
      : null

    if (!refreshToken) {
      throw new Error('Refresh token não encontrado')
    }

    const response = await apiClient.post<{ access_token: string }>(
      '/api/auth/refresh-token',
      { refresh_token: refreshToken },
      { requireAuth: false }
    )

    if (typeof window !== 'undefined' && response.access_token) {
      localStorage.setItem('access_token', response.access_token)
    }

    return response
  },
}

/**
 * Serviço de usuários (Admin)
 */
export const usersService = {
  /**
   * Lista todos os usuários
   */
  async list(): Promise<any[]> {
    return apiClient.get('/api/admin/users')
  },

  /**
   * Obtém um usuário por ID
   */
  async getById(id: string): Promise<any> {
    return apiClient.get(`/api/admin/users/${id}`)
  },

  /**
   * Cria um novo usuário
   */
  async create(data: any): Promise<any> {
    return apiClient.post('/api/admin/users', data)
  },

  /**
   * Atualiza um usuário
   */
  async update(id: string, data: Partial<any>): Promise<any> {
    return apiClient.patch(`/api/admin/users/${id}`, data)
  },

  /**
   * Deleta um usuário
   */
  async delete(id: string): Promise<void> {
    return apiClient.delete(`/api/admin/users/${id}`)
  },

  /**
   * Deleta múltiplos usuários
   */
  async deleteBulk(ids: string[]): Promise<void> {
    return apiClient.post('/api/admin/users/bulk-delete', ids)
  },

  /**
   * Altera a senha de um usuário
   */
  async changePassword(id: string, newPassword: string): Promise<void> {
    return apiClient.patch(`/api/admin/users/${id}/password`, { password: newPassword })
  },
}

/**
 * Serviço de planos (Admin)
 */
export const plansService = {
  /**
   * Lista todos os planos
   */
  async list(): Promise<any[]> {
    return apiClient.get('/api/admin/plans')
  },

  /**
   * Obtém um plano por ID
   */
  async getById(id: string): Promise<any> {
    return apiClient.get(`/api/admin/plans/${id}`)
  },

  /**
   * Cria um novo plano
   */
  async create(data: any): Promise<any> {
    return apiClient.post('/api/admin/plans', data)
  },

  /**
   * Atualiza um plano
   */
  async update(id: string, data: Partial<any>): Promise<any> {
    return apiClient.patch(`/api/admin/plans/${id}`, data)
  },
}

/**
 * Serviço de estatísticas (Admin)
 */
export const statsService = {
  /**
   * Obtém estatísticas do dashboard
   */
  async getStats(): Promise<any> {
    return apiClient.get('/api/admin/stats')
  },
}


/**
 * Serviço de dashboard
 */
export const dashboardService = {
  /**
   * Obtém o perfil do usuário
   */
  async getProfile(): Promise<any> {
    return apiClient.get('/api/dashboard/profile')
  },

  /**
   * Atualiza o perfil do usuário
   */
  async updateProfile(data: Partial<any>): Promise<any> {
    return apiClient.patch('/api/dashboard/profile', data)
  },
}

/**
 * Serviço de status do usuário
 */
export const userStatusService = {
  /**
   * Obtém o status do usuário
   */
  async getStatus(): Promise<any> {
    return apiClient.get('/api/user-status/status')
  },

  /**
   * Atualiza o status do usuário
   */
  async updateStatus(data: Partial<any>): Promise<any> {
    return apiClient.patch('/api/user-status/update', data)
  },

  /**
   * Obtém o progresso do usuário
   */
  async getProgress(): Promise<any> {
    return apiClient.get('/api/user-status/progress')
  },
}
