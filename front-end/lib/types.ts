export type UserStatus = "active" | "inactive" | "suspended"

export type PlanType = "free" | "basic" | "pro" | "enterprise"

export interface User {
  id: string
  name: string
  email: string
  domain: string
  plan: PlanType
  status: UserStatus
  createdAt: Date
  lastLogin: Date
}

export interface Plan {
  id: string
  name: string
  type: PlanType
  price: number
  features: string[]
  maxUsers: number
  maxStorage: number // in GB
  active: boolean
}

export interface DashboardStats {
  totalUsers: number
  activeUsers: number
  inactiveUsers: number
  suspendedUsers: number
  totalRevenue: number
  planDistribution: {
    free: number
    basic: number
    pro: number
    enterprise: number
  }
}

export interface Note {
  id: string
  title: string
  content: string
  category: string
  createdAt: Date
  updatedAt: Date
}

export interface Category {
  id: string
  name: string
  color: string
}
