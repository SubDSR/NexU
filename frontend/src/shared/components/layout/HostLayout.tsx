import { Outlet } from 'react-router-dom'
import { HostNavbar } from './HostNavbar'
import { HostSidebar } from './HostSidebar'

export const HostLayout = () => (
  <div className="flex min-h-screen flex-col bg-white dark:bg-gray-900">
    <HostNavbar />
    <div className="mx-auto flex w-full max-w-7xl flex-1 flex-col gap-4 px-4 py-6 md:flex-row md:gap-8 md:py-8">
      <HostSidebar />
      <div className="min-w-0 flex-1">
        <Outlet />
      </div>
    </div>
  </div>
)
