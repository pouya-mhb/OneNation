import { create } from 'zustand'
import { persist } from 'zustand/middleware'

type Preferences = {
  dark: boolean
  seconds: number
  toggle: () => void
  setSeconds: (seconds: number) => void
}

export const usePreferences = create<Preferences>()(
  persist(
    (set) => ({
      dark: false,
      seconds: 30,
      toggle: () => set((state) => ({ dark: !state.dark })),
      setSeconds: (seconds) => set({ seconds }),
    }),
    { name: 'onenation-display' },
  ),
)
