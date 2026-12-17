import { Link } from 'react-router'
import { useTranslation } from 'react-i18next'
import { modules, ModuleStatus, type Product } from '../components/Modules'
import type { Status } from '../hooks/useStatus'

export function ProductPage({ id, system }: { id: Product; system: Status['system'] }) {
  const { t } = useTranslation()
  const Icon = modules.find((item) => item.id === id)!.icon
  return (
    <section className={'panel detail ' + id}>
      <span className="glyph">
        <Icon />
      </span>
      <h1>{t(id)}</h1>
      <ModuleStatus id={id} system={system} />
      <p>{t(id + 'Note')}</p>
      {id !== 'social' && (
        <>
          <h2>{t('run')}</h2>
          <pre dir="ltr">
            <code>
              uv run --no-sync python -m onenation_sim
              {id === 'research' ? ' | uv run --no-sync python -m onenation_research' : ''}
            </code>
          </pre>
        </>
      )}
      <Link className="refresh" to="/">
        {t('return')}
      </Link>
    </section>
  )
}
