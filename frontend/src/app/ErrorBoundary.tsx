import { Component, type ReactNode } from 'react'
import i18n from './i18n'

export class ErrorBoundary extends Component<{ children: ReactNode }> {
  state = { failed: false }
  static getDerivedStateFromError() {
    return { failed: true }
  }
  render() {
    return this.state.failed ? (
      <main role="alert">
        <h1>{i18n.t('error')}</h1>
        <button className="primary" onClick={() => window.location.reload()}>
          {i18n.t('retry')}
        </button>
      </main>
    ) : (
      this.props.children
    )
  }
}
