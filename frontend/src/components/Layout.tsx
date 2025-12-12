import { Outlet, Link, useLocation } from 'react-router-dom'
import { 
  Home, 
  Database, 
  Upload, 
  MessageSquare, 
  Settings, 
  Bell,
  Menu,
  X
} from 'lucide-react'
import { useState } from 'react'

export default function Layout() {
  const location = useLocation()
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)

  const navigation = [
    { name: 'Dashboard', path: '/dashboard', icon: Home },
    { name: 'Catalog', path: '/catalog', icon: Database },
    { name: 'Trends', path: '/trends', icon: 'trending_up' },
    { name: 'Compare', path: '/compare', icon: 'compare_arrows' },
    { name: 'History', path: '/history', icon: 'history' },
    { name: 'Ingest Data', path: '/ingest', icon: Upload },
    { name: 'Chat', path: '/chat', icon: MessageSquare },
  ]

  const isActive = (path: string) => location.pathname === path

  return (
    <div className="relative flex min-h-screen w-full flex-col">
      {/* Header */}
      <header className="sticky top-0 z-20 flex items-center justify-between border-b border-gray-200 dark:border-gray-700 bg-white dark:bg-background-dark/80 backdrop-blur-sm px-4 md:px-8 lg:px-16 py-3">
        <div className="flex items-center gap-4">
          <span className="material-symbols-outlined text-primary text-2xl">all_inclusive</span>
          <h2 className="text-primary dark:text-white text-lg font-bold tracking-tight">
            DataVault
          </h2>
        </div>

        {/* Desktop Navigation */}
        <nav className="hidden md:flex items-center gap-8">
          {navigation.map((item) => (
            <Link
              key={item.path}
              to={item.path}
              className={`text-sm font-medium transition-colors ${
                isActive(item.path)
                  ? 'text-primary dark:text-secondary font-bold border-b-2 border-primary dark:border-secondary pb-1'
                  : 'text-gray-600 dark:text-gray-400 hover:text-primary dark:hover:text-white'
              }`}
            >
              {item.name}
            </Link>
          ))}
        </nav>

        {/* Right Actions */}
        <div className="flex items-center gap-2 md:gap-4">
          <Link to="/settings" className="flex h-10 w-10 items-center justify-center rounded-lg bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400 hover:bg-primary/10 dark:hover:bg-primary/20 transition-colors">
            <Settings className="h-5 w-5" />
          </Link>
          <button className="flex h-10 w-10 items-center justify-center rounded-lg bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400 hover:bg-primary/10 dark:hover:bg-primary/20 transition-colors">
            <Bell className="h-5 w-5" />
          </button>
          <div className="h-10 w-10 rounded-full bg-gradient-to-br from-primary to-secondary flex items-center justify-center text-white font-bold">
            U
          </div>

          {/* Mobile Menu Button */}
          <button
            className="md:hidden flex h-10 w-10 items-center justify-center rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800"
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          >
            {mobileMenuOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>
      </header>

      {/* Mobile Navigation */}
      {mobileMenuOpen && (
        <div className="md:hidden absolute top-16 left-0 right-0 z-10 bg-white dark:bg-background-dark border-b border-gray-200 dark:border-gray-700 shadow-lg">
          <nav className="flex flex-col p-4 gap-2">
            {navigation.map((item) => {
              const Icon = item.icon
              return (
                <Link
                  key={item.path}
                  to={item.path}
                  onClick={() => setMobileMenuOpen(false)}
                  className={`flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
                    isActive(item.path)
                      ? 'bg-primary text-white'
                      : 'text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800'
                  }`}
                >
                  <Icon className="h-5 w-5" />
                  <span className="font-medium">{item.name}</span>
                </Link>
              )
            })}
          </nav>
        </div>
      )}

      {/* Main Content */}
      <main className="flex-1 w-full max-w-screen-2xl mx-auto px-4 md:px-8 lg:px-16 py-8">
        <Outlet />
      </main>

      {/* Footer */}
      <footer className="border-t border-gray-200 dark:border-gray-700 px-4 md:px-8 lg:px-16 py-6">
        <div className="max-w-screen-2xl mx-auto flex flex-col md:flex-row justify-between items-center gap-4 text-sm text-gray-600 dark:text-gray-400">
          <p>© 2025 DataVault. Powered by Groq AI (Free).</p>
          <div className="flex gap-6">
            <a href="#" className="hover:text-primary dark:hover:text-secondary transition-colors">
              Documentation
            </a>
            <a href="#" className="hover:text-primary dark:hover:text-secondary transition-colors">
              API
            </a>
            <a href="https://github.com" className="hover:text-primary dark:hover:text-secondary transition-colors">
              GitHub
            </a>
          </div>
        </div>
      </footer>
    </div>
  )
}
