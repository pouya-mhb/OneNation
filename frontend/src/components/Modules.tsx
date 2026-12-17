import { ArrowUpRight, ChartNoAxesCombined, Layers, Users } from 'lucide-react'
import { Link } from 'react-router'
import { useTranslation } from 'react-i18next'
import type { Status } from '../hooks/useStatus'

export const modules = [
  { id: 'social', icon: Users },
  { id: 'simulation', icon: Layers },
  { id: 'research', icon: ChartNoAxesCombined },
] as const
export type Product = (typeof modules)[number]['id']

export function ModuleStatus({ id, system }: { id: Product; system: Status['system'] }) {
  const { t } = useTranslation()
  if (id === 'social') return <span className="tag">{t('planned')}</span>
  const version = system.isError ? null : system.data?.modules[id]
  if (!version) return <span className="tag">{t(system.isPending ? 'checking' : 'unknown')}</span>
  return (
    <span className="tag installed">
      {t('installed')} <bdi dir="ltr">v{version}</bdi>
    </span>
  )
}

export function Modules({ system }: { system: Status['system'] }) {
  const { t } = useTranslation()
  return (
    <section>
      <h2>{t('productsTitle')}</h2>
      <div className="tiles grid md:grid-cols-3 gap-4">
        {modules.map(({ id, icon: Icon }) => (
          <Link className={'panel tile ' + id} key={id} to={'/' + id}>
            <div className="flex items-center justify-between">
              <span className="glyph">
                <Icon size={23} />
              </span>
              <ArrowUpRight className="arrow" size={19} />
            </div>
            <h3>{t(id)}</h3>
            <p>{t(id + 'Desc')}</p>
            <ModuleStatus id={id} system={system} />
          </Link>
        ))}
      </div>
    </section>
  )
}
