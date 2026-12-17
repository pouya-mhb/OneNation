import {
  Activity,
  BookOpen,
  Braces,
  Database,
  RefreshCw,
  Server,
  Layers3,
  Workflow,
  AlertCircle,
} from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { Modules } from '../components/Modules'
import type { Status } from '../hooks/useStatus'
import { baseURL } from '../services/api'

export function Overview({ status }: { status: Status }) {
  const { t, i18n } = useTranslation()
  const { api, ready, system, checking, checked, refresh } = status
  const checks = ready.isError ? undefined : ready.data
  const state = (value: boolean | null | undefined) =>
    ready.isPending ? 'checking' : value == null ? 'unknown' : value ? 'ready' : 'unavailable'
  const services = [
    {
      label: 'api',
      icon: Server,
      value: api.isPending ? 'checking' : api.isError ? 'unavailable' : 'online',
    },
    { label: 'db', icon: Database, value: state(checks?.database) },
    { label: 'redis', icon: Layers3, value: state(checks?.redis) },
    { label: 'worker', icon: Workflow, value: state(checks?.worker) },
  ]
  return (
    <>
      <section className="hero">
        <img src="/globe.svg" className="globe" alt="" />
        <div className="relative">
          <div className="eyebrow">
            <span />
            {t('phase')}
          </div>
          <h1>{t('title')}</h1>
          <p>{t('intro')}</p>
          <div className="flex flex-wrap gap-3">
            <a className="primary" href={new URL('../docs/', baseURL).href}>
              <BookOpen size={17} />
              {t('docs')}
            </a>
            <a className="secondary" href={new URL('../schema/', baseURL).href}>
              <Braces size={17} />
              {t('schema')}
            </a>
          </div>
        </div>
      </section>
      <section aria-labelledby="status">
        <div className="heading flex flex-wrap items-center justify-between gap-2">
          <h2 id="status">
            <Activity size={21} />
            {t('status')}
          </h2>
          <div className="flex gap-4 items-center">
            {checked > 0 && (
              <span className="time">
                {t('last')}{' '}
                <bdi>
                  {new Date(checked).toLocaleTimeString(i18n.language, {
                    hour: '2-digit',
                    minute: '2-digit',
                    second: '2-digit',
                  })}
                </bdi>
              </span>
            )}
            <button className="refresh" disabled={checking} onClick={() => void refresh()}>
              <RefreshCw size={15} className={checking ? 'spin' : ''} />
              {t('refresh')}
            </button>
          </div>
        </div>
        {api.isError && (
          <p className="warning" role="alert">
            <AlertCircle size={18} />
            {t('failure')}
          </p>
        )}
        <div className="panel services grid grid-cols-2 lg:grid-cols-4" aria-live="polite">
          {services.map(({ icon: Icon, label, value }) => (
            <div key={label} className="service">
              <div className="flex items-center gap-2">
                <Icon size={17} />
                {t(label)}
              </div>
              <strong className={'state ' + value}>
                <span />
                {t(value)}
              </strong>
            </div>
          ))}
        </div>
        <p className="note">{t('workerNote')}</p>
      </section>
      <Modules system={system} />
    </>
  )
}
