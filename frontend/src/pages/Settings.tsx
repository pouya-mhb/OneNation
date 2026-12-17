import { useForm } from 'react-hook-form'
import { useTranslation } from 'react-i18next'
import { z } from 'zod'
import { usePreferences } from '../stores/preferences'
import { Preferences } from '../components/Preferences'

const interval = z.number().int().min(10).max(300)

export default function Settings() {
  const { t } = useTranslation()
  const { seconds, setSeconds } = usePreferences()
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitSuccessful, isDirty },
    reset,
  } = useForm({ defaultValues: { seconds } })
  return (
    <section className="panel detail">
      <h1>{t('preferences')}</h1>
      <h2>{t('appearance')}</h2>
      <Preferences />
      <form
        noValidate
        onSubmit={handleSubmit((data) => {
          setSeconds(data.seconds)
          reset(data)
        })}
      >
        <label htmlFor="seconds">{t('seconds')}</label>
        <input
          id="seconds"
          type="number"
          aria-invalid={!!errors.seconds}
          aria-describedby="hint"
          {...register('seconds', {
            valueAsNumber: true,
            validate: (value) => interval.safeParse(value).success,
          })}
        />
        <div id="hint" role="status">
          {errors.seconds ? t('invalid') : isSubmitSuccessful && !isDirty ? t('saved') : ''}
        </div>
        <button className="primary">{t('save')}</button>
      </form>
    </section>
  )
}
