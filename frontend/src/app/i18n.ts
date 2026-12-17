import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import en from '../locales/en/translation.json'
import fa from '../locales/fa/translation.json'

function setDocument(language: string) {
  document.documentElement.lang = language
  document.documentElement.dir = language === 'fa' ? 'rtl' : 'ltr'
  localStorage.setItem('onenation-language', language)
  document.title = i18n.t('title') + ' · OneNation'
}
i18n.on('languageChanged', setDocument)
void i18n.use(initReactI18next).init({
  resources: { en: { translation: en }, fa: { translation: fa } },
  lng: localStorage.getItem('onenation-language') === 'en' ? 'en' : 'fa',
  fallbackLng: 'fa',
  interpolation: { escapeValue: false },
})
export default i18n
