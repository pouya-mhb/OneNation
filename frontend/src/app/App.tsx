import { lazy, Suspense, useEffect } from 'react'
import { LayoutDashboard, Settings2, Terminal } from 'lucide-react'
import { Navigate, NavLink, Route, Routes, Link } from 'react-router'
import { useTranslation } from 'react-i18next'
import { modules } from '../components/Modules'
import { Preferences } from '../components/Preferences'
import { Overview } from '../pages/Overview'
import { ProductPage } from '../pages/ProductPage'
import { useStatus } from '../hooks/useStatus'
import { usePreferences } from '../stores/preferences'
import pkg from '../../package.json'

const Settings = lazy(() => import('../pages/Settings'))

export function App() {
  const { t } = useTranslation()
  const dark = usePreferences((s) => s.dark)
  const status = useStatus()
  useEffect(() => {
    document.documentElement.dataset.theme = dark ? 'dark' : 'light'
  }, [dark])
  const links = [
    { id: 'overview', icon: LayoutDashboard },
    ...modules,
    { id: 'settings', icon: Settings2 },
  ]
  return (
    <>
      <a className="skip" href="#content">
        {t('skip')}
      </a>
      <header>
        <div className="shell top flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link className="brand" dir="ltr" to="/" aria-label={t('home')}>
              <img src="/mark.svg" width="36" height="36" alt="" />
              OneNation
            </Link>
            <span className="env">
              <Terminal size={14} />
              {t('environment')}
            </span>
          </div>
          <Preferences />
        </div>
        <nav className="shell flex" aria-label={t('menu')}>
          {links.map(({ id, icon: Icon }) => (
            <NavLink key={id} to={id === 'overview' ? '/' : '/' + id} end>
              <Icon size={17} />
              {t(id)}
            </NavLink>
          ))}
        </nav>
      </header>
      <main className="shell" id="content" tabIndex={-1}>
        <Routes>
          <Route path="/" element={<Overview status={status} />} />
          {modules.map(({ id }) => (
            <Route
              key={id}
              path={'/' + id}
              element={<ProductPage id={id} system={status.system} />}
            />
          ))}
          <Route
            path="/settings"
            element={
              <Suspense fallback={<p role="status">{t('checking')}</p>}>
                <Settings />
              </Suspense>
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
      <footer className="shell flex items-center justify-between">
        <span dir="ltr">
          OneNation{' '}
          <bdi>
            v{status.system.isError ? pkg.version : (status.system.data?.version ?? pkg.version)}
          </bdi>
        </span>
        <span>
          {t('environment')} · {t('scope')}
        </span>
      </footer>
    </>
  )
}
