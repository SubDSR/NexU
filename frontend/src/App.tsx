import { RouterProvider } from 'react-router-dom'
import { AuthProvider } from '@/core/auth/AuthContext'
import { router } from '@/core/router'
import { FavoritesSync } from '@/core/store/FavoritesSync'

export default function App() {
  return (
    <AuthProvider>
      <FavoritesSync />
      <RouterProvider router={router} />
    </AuthProvider>
  )
}
