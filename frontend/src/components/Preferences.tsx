import { Languages, Moon, Sun } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { usePreferences } from '../stores/preferences'

export function Preferences() {
  const { t, i18n } = useTranslation()
  const { dark, toggle } = usePreferences()
  return (
    <div className="controls flex items-center gap-2">
      <button
        className="language"
        onClick={() => void i18n.changeLanguage(i18n.language === 'en' ? 'fa' : 'en')}
      >
        <Languages size={18} />
        <span lang={i18n.language === 'en' ? 'fa' : 'en'}>{t('switchLang')}</span>
      </button>
      <button
        className="square"
        onClick={toggle}
        aria-label={t(dark ? 'light' : 'dark')}
        title={t(dark ? 'light' : 'dark')}
      >
        {dark ? <Sun size={19} /> : <Moon size={19} />}
      </button>
    </div>
  )
}
