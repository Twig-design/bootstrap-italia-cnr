/**
 * --------------------------------------------------------------------------
 * Bootstrap Italia (https://italia.github.io/bootstrap-italia/)
 * Authors: https://github.com/italia/bootstrap-italia/blob/main/AUTHORS
 * Licensed under BSD-3-Clause license (https://github.com/italia/bootstrap-italia/blob/main/LICENSE)
 * --------------------------------------------------------------------------
 */

import Dropdown from './dropdown'

const SELECTOR_AUDIENCE_TOGGLE = '.it-header-audience-pills [data-bs-toggle="dropdown"], .it-header-audience-extra [data-bs-toggle="dropdown"]'
const SELECTOR_AUDIENCE_CONTENT = '.it-header-audience-content'
const SELECTOR_AUDIENCE_PILLS = '.it-header-audience-pills'
const MOBILE_BREAKPOINT = '(max-width: 767.98px)'

/**
 * Align the audience-bar dropdown menu to the full width and bottom of the
 * `.it-header-audience-content` container. The small notch (:before) is kept
 * horizontally centred on the clicked toggle.
 *
 * On mobile, pills submenus open inline below each item (no popup): the
 * dropdown is created with `display: 'static'` so Popper is disabled.
 */
const initHeaderAudienceDropdowns = () => {
  if (typeof document === 'undefined') {
    return
  }

  const mediaQuery = window.matchMedia(MOBILE_BREAKPOINT)
  const toggles = document.querySelectorAll(SELECTOR_AUDIENCE_TOGGLE)

  toggles.forEach((toggle) => {
    const content = toggle.closest(SELECTOR_AUDIENCE_CONTENT)

    if (!content) {
      return
    }

    const isPill = !!toggle.closest(SELECTOR_AUDIENCE_PILLS)

    const createInstance = () => {
      const existing = Dropdown.getInstance(toggle)

      if (existing) {
        existing.dispose()
      }

      // Mobile pills: submenus open inline below each item, without Popper
      if (isPill && mediaQuery.matches) {
        new Dropdown(toggle, { display: 'static' })
        return
      }

      // Desktop / departments: popup menu aligned to the content block
      new Dropdown(toggle, {
        reference: content,
        offset: () => {
          const menu = toggle.parentElement.querySelector('.dropdown-menu')

          if (!menu) {
            return [0, 0]
          }

          const contentRect = content.getBoundingClientRect()
          const toggleRect = toggle.getBoundingClientRect()
          const notchSize = parseFloat(getComputedStyle(menu).getPropertyValue('--bsi-dropdown-notch-base-size')) || 18

          // Make the menu as wide as the content block
          menu.style.width = `${contentRect.width}px`

          // Keep the notch horizontally centred above the clicked toggle
          const notchX = toggleRect.left + toggleRect.width / 2 - contentRect.left - notchSize / 2
          menu.style.setProperty('--bsi-dropdown-notch-position-x', `${notchX}px`)

          // Keep the notch protruding 8px above the menu top
          menu.style.setProperty('--bsi-dropdown-notch-position-y', '-8px')

          return [0, 0]
        },
      })
    }

    createInstance()

    // Re-create the instance when crossing the mobile breakpoint
    mediaQuery.addEventListener('change', createInstance)
  })
}

if (typeof document !== 'undefined') {
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initHeaderAudienceDropdowns)
  } else {
    initHeaderAudienceDropdowns()
  }
}

export default initHeaderAudienceDropdowns
