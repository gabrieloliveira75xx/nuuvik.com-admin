"use client"

import { createContext, useContext, useState, useEffect, useCallback, type ReactNode } from "react"
import type { User, Plan, DashboardStats } from "@/lib/types"
import {
  usersService,
  plansService,
  statsService,
} from "@/lib/api"

interface AdminContextType {
  users: User[]
  plans: Plan[]
  stats: DashboardStats
  loading: boolean
  refreshUsers: () => Promise<void>
  refreshPlans: () => Promise<void>
  refreshStats: () => Promise<void>
  updateUser: (id: string, updates: Partial<User>) => Promise<void>
  deleteUser: (id: string) => Promise<void>
  deleteBulkUsers: (ids: string[]) => Promise<void>
  updatePlan: (id: string, updates: Partial<Plan>) => Promise<void>
  changeUserPassword: (id: string, newPassword: string) => Promise<void>
}

const AdminContext = createContext<AdminContextType | undefined>(undefined)

// Estatísticas padrão
const defaultStats: DashboardStats = {
  totalUsers: 0,
  activeUsers: 0,
  inactiveUsers: 0,
  suspendedUsers: 0,
  totalRevenue: 0,
  planDistribution: {
    free: 0,
    basic: 0,
    pro: 0,
    enterprise: 0,
  },
}

export function AdminProvider({ children }: { children: ReactNode }) {
  const [users, setUsers] = useState<User[]>([])
  const [plans, setPlans] = useState<Plan[]>([])
  const [stats, setStats] = useState<DashboardStats>(defaultStats)
  const [loading, setLoading] = useState<boolean>(true)

  // Funções de refresh
  const refreshUsers = useCallback(async () => {
    const data = await usersService.list()
    const formatted = data.map((user: any) => ({
      ...user,
      createdAt: user.createdAt ? new Date(user.createdAt) : new Date(),
      lastLogin: user.lastLogin ? new Date(user.lastLogin) : new Date(),
    }))
    setUsers(formatted)
  }, [])

  const refreshPlans = useCallback(async () => {
    const data = await plansService.list()
    setPlans(data)
  }, [])

  const refreshStats = useCallback(async () => {
    const data = await statsService.getStats()
    setStats(data)
  }, [])

  // Carrega dados iniciais
  useEffect(() => {
    const loadData = async () => {
      setLoading(true)
      try {
        await Promise.all([
          refreshUsers(),
          refreshPlans(),
          refreshStats(),
        ])
      } catch (err) {
        console.error("Erro ao carregar dados:", err)
      } finally {
        setLoading(false)
      }
    }
    loadData()
  }, [refreshUsers, refreshPlans, refreshStats])

  // Operações de usuários
  const updateUser = useCallback(async (id: string, updates: Partial<User>) => {
    await usersService.update(id, updates)
    await refreshUsers()
    await refreshStats()
  }, [refreshUsers, refreshStats])

  const deleteUser = useCallback(async (id: string) => {
    await usersService.delete(id)
    await refreshUsers()
    await refreshStats()
  }, [refreshUsers, refreshStats])

  const deleteBulkUsers = useCallback(async (ids: string[]) => {
    await usersService.deleteBulk(ids)
    await refreshUsers()
    await refreshStats()
  }, [refreshUsers, refreshStats])

  const changeUserPassword = useCallback(async (id: string, newPassword: string) => {
    await usersService.changePassword(id, newPassword)
  }, [])

  // Operações de planos
  const updatePlan = useCallback(async (id: string, updates: Partial<Plan>) => {
    await plansService.update(id, updates)
    await refreshPlans()
    await refreshStats()
  }, [refreshPlans, refreshStats])

  return (
    <AdminContext.Provider
      value={{
        users,
        plans,
        stats,
        loading,
        refreshUsers,
        refreshPlans,
        refreshStats,
        updateUser,
        deleteUser,
        deleteBulkUsers,
        updatePlan,
        changeUserPassword,
      }}
    >
      {children}
    </AdminContext.Provider>
  )
}

export function useAdmin() {
  const context = useContext(AdminContext)
  if (!context) {
    throw new Error("useAdmin must be used within AdminProvider")
  }
  return context
}