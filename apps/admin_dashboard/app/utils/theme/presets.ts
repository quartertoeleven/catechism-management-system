import type { StyleOptions, ThemePreset } from './types'

const tintedNeutralBase = {
  '--ui-bg': { light: 50 },
  '--ui-bg-muted': { light: 100 },
  '--ui-text-inverted': { light: 50 },
  '--ui-text-highlighted': { dark: 50 },
  '--ui-bg-inverted': { dark: 50 },
  '--ui-border-inverted': { dark: 50 }
} satisfies StyleOptions['tokenShades']

const tintedNeutral = (): NonNullable<StyleOptions['tokenShades']> => structuredClone(tintedNeutralBase)

export const presets: ThemePreset[] = [{
  id: 'default',
  name: 'Mặc định',
  description: 'Giao diện gốc hiện tại.',
  doc: {
    colors: {
      primary: 'green',
      neutral: 'slate'
    }
  }
}, {
  id: 'mono',
  name: 'Đơn sắc',
  description: 'Đen trên nền xám thuần, bo góc lớn, bề mặt tối giản.',
  doc: {
    blackAsPrimary: true,
    colors: {
      neutral: 'neutral'
    },
    radius: 0.5,
    font: { sans: 'Geist', mono: 'Geist Mono' },
    style: {
      defaults: {
        variants: {
          inputs: 'subtle'
        }
      },
      tokenShades: {
        '--ui-bg': { dark: 950 },
        '--ui-bg-muted': { light: 100, dark: 900 },
        '--ui-bg-elevated': { light: 100, dark: 900 },
        '--ui-bg-accented': { light: 200, dark: 800 },
        '--ui-text': { light: 900, dark: 100 },
        '--ui-text-highlighted': { light: 950, dark: 50 }
      }
    }
  }
}, {
  id: 'cobalt',
  name: 'Coban',
  description: 'Xanh tiện ích trên xám lạnh, góc bo chặt, bề mặt viền phẳng.',
  doc: {
    palettes: {
      'cobalt': {
        shades: {
          50: 'oklch(95.3% 0.022 260.723)',
          100: 'oklch(90.8% 0.045 258.763)',
          200: 'oklch(81.6% 0.091 257.776)',
          300: 'oklch(72.9% 0.14 258.068)',
          400: 'oklch(64.7% 0.186 258.256)',
          500: 'oklch(57.8% 0.228 260.025)',
          600: 'oklch(49.2% 0.19 259.799)',
          700: 'oklch(40.2% 0.152 259.656)',
          800: 'oklch(30.7% 0.109 258.934)',
          900: 'oklch(20.4% 0.063 257.52)',
          950: 'oklch(14.7% 0.037 249.929)'
        }
      },
      'cobalt-gray': {
        shades: {
          50: 'oklch(99.1% 0 0)',
          100: 'oklch(98.2% 0.002 247.839)',
          200: 'oklch(94.2% 0.005 247.879)',
          300: 'oklch(91.1% 0.007 247.901)',
          400: 'oklch(86.7% 0.011 247.949)',
          500: 'oklch(76.9% 0.015 248.017)',
          600: 'oklch(55.8% 0.016 244.893)',
          700: 'oklch(42.8% 0.015 248.172)',
          800: 'oklch(34.5% 0.013 248.212)',
          900: 'oklch(26.2% 0.009 248.19)',
          950: 'oklch(20.7% 0.008 248.192)'
        }
      }
    },
    colors: {
      primary: 'cobalt',
      secondary: 'cobalt-gray',
      info: 'cyan',
      warning: 'amber',
      neutral: 'cobalt-gray'
    },
    radius: 0.125,
    font: { sans: 'Roboto' },
    tokens: {
      light: {
        '--ui-secondary': 'var(--ui-color-secondary-600)',
        '--ui-bg-muted': 'var(--ui-color-neutral-200)',
        '--ui-text': 'var(--ui-color-neutral-800)',
        '--ui-border': 'var(--ui-color-neutral-400)',
        '--ui-border-muted': 'var(--ui-color-neutral-300)',
        '--ui-bg': 'var(--ui-color-neutral-100)',
        '--ui-text-toned': 'var(--ui-color-neutral-700)',
        '--ui-text-muted': 'var(--ui-color-neutral-600)',
        '--ui-text-dimmed': 'var(--ui-color-neutral-600)',
        '--ui-bg-elevated': 'var(--ui-color-neutral-200)',
        '--ui-bg-accented': 'var(--ui-color-neutral-300)'
      },
      dark: {
        '--ui-primary': 'var(--ui-color-primary-500)',
        '--ui-secondary': 'var(--ui-color-secondary-500)',
        '--ui-success': 'var(--ui-color-success-500)',
        '--ui-info': 'var(--ui-color-info-500)',
        '--ui-warning': 'var(--ui-color-warning-500)',
        '--ui-error': 'var(--ui-color-error-500)',
        '--ui-bg-muted': 'var(--ui-color-neutral-700)',
        '--ui-text': 'var(--ui-color-neutral-300)'
      }
    }
  }
}, {
  id: 'sky',
  name: 'Bầu trời',
  description: 'Xanh trời trên nền xám sương, màu pastel khắp nơi, chữ thoáng.',
  doc: {
    colors: {
      primary: 'sky',
      neutral: 'mist'
    },
    radius: 0.75,
    font: { sans: 'Figtree', lineHeight: 1.6 },
    style: {
      defaults: { variants: { buttons: 'soft', inputs: 'soft' } },
      tokenShades: tintedNeutral()
    }
  }
}, {
  id: 'mint',
  name: 'Bạc hà',
  description: 'Xanh ngọc trên nền ô liu, nút và ô nhập bo tròn, chữ đậm bo tròn.',
  doc: {
    colors: {
      primary: 'teal',
      neutral: 'olive'
    },
    radius: 0.75,
    font: { sans: 'Nunito', weights: { normal: 500, medium: 600, semibold: 700, bold: 800 } },
    style: {
      defaults: { variants: { inputs: 'soft' } },
      tokenShades: tintedNeutral()
    },
    components: {
      button: { slots: { base: 'rounded-full' } },
      input: { slots: { base: 'rounded-full' } },
      select: { slots: { base: 'rounded-full' } },
      selectMenu: { slots: { base: 'rounded-full' } },
      inputMenu: { slots: { base: 'rounded-full' } }
    }
  }
}, {
  id: 'iris',
  name: 'Diên vĩ',
  description: 'Viền tím trên nền xám hồng, phụ màu hồng cánh sen, ô nhập nhuộm màu.',
  doc: {
    colors: {
      primary: 'violet',
      secondary: 'fuchsia',
      neutral: 'mauve'
    },
    radius: 0.5,
    font: { sans: 'Manrope', letterSpacing: -0.01 },
    style: {
      defaults: { variants: { buttons: 'outline', inputs: 'subtle' } },
      tokenShades: tintedNeutral()
    }
  }
}, {
  id: 'crimson',
  name: 'Đỏ thắm',
  description: 'Đỏ điện ảnh trên xám thuần, góc vuông, ô nhập tô nền, chế độ tối gần đen.',
  doc: {
    colors: {
      primary: 'red',
      neutral: 'neutral'
    },
    radius: 0,
    font: { sans: 'Inter', weights: { semibold: 700, bold: 800 } },
    style: {
      defaults: { variants: { inputs: 'soft' } },
      tokenShades: {
        ...tintedNeutral(),
        '--ui-primary': { light: 600, dark: 500 },
        '--ui-bg': { light: 50, dark: 950 },
        '--ui-bg-muted': { light: 100, dark: 900 },
        '--ui-bg-elevated': { dark: 900 },
        '--ui-bg-accented': { dark: 800 }
      }
    }
  }
}, {
  id: 'coral',
  name: 'San hô',
  description: 'Hồng trên nền đá ấm, thẻ nổi bằng bóng đổ, xanh ngọc cho thành công.',
  doc: {
    colors: {
      primary: 'rose',
      success: 'teal',
      neutral: 'stone'
    },
    radius: 0.5,
    font: { sans: 'Plus Jakarta Sans' },
    style: {
      defaults: { colors: { inputs: 'neutral' } },
      tokenShades: tintedNeutral()
    },
    components: {
      card: { compoundVariants: [{ variant: 'outline', class: { root: 'ring-0 dark:ring shadow-xl shadow-black/5' } }] }
    }
  }
}, {
  id: 'sunset',
  name: 'Hoàng hôn',
  description: 'Cam trên nền xám ấm, nút phát sáng, phụ màu vàng, bảng màu nhẹ.',
  doc: {
    colors: {
      primary: 'orange',
      secondary: 'yellow',
      neutral: 'taupe'
    },
    radius: 0.625,
    font: { sans: 'Bricolage Grotesque' },
    style: {
      defaults: { variants: { panels: 'subtle' } },
      tokenShades: {
        ...tintedNeutral(),
        '--ui-primary': { light: 600 }
      }
    },
    components: {
      button: { compoundVariants: [{ color: 'primary', variant: 'solid', class: 'shadow-md shadow-primary/30' }] }
    }
  }
}, {
  id: 'carbon',
  name: 'Cacbon',
  description: 'Hổ phách trên nền carbon ấm, viền mực đậm khắp nơi.',
  doc: {
    palettes: {
      carbon: {
        shades: {
          50: 'oklch(98.5% 0.017 447.457)',
          100: 'oklch(95.9% 0.036 438.639)',
          200: 'oklch(92.6% 0.054 428.8)',
          300: 'oklch(87% 0.053 417.734)',
          400: 'oklch(70.5% 0.032 405.184)',
          500: 'oklch(55.3% 0.014 390.836)',
          600: 'oklch(44.7% 0.001 374.343)',
          700: 'oklch(35.9% 0 0)',
          800: 'oklch(28% 0 0)',
          900: 'oklch(20.8% 0 0)',
          950: 'oklch(14.1% 0.005 285.805)'
        }
      }
    },
    colors: {
      primary: 'amber',
      secondary: 'yellow',
      neutral: 'carbon'
    },
    radius: 0.5,
    font: { sans: 'Outfit' },
    style: {
      defaults: { variants: { buttons: 'solid', panels: 'subtle', inputs: 'subtle' } },
      tokenShades: {
        '--ui-bg': { light: 50, dark: 800 },
        '--ui-bg-muted': { light: 300, dark: 700 },
        '--ui-bg-elevated': { light: 300, dark: 700 },
        '--ui-bg-accented': { light: 400, dark: 600 },
        '--ui-bg-inverted': { light: 900, dark: 50 },
        '--ui-text-inverted': { light: 50 },
        '--ui-text-dimmed': { light: 500, dark: 400 },
        '--ui-text-muted': { light: 800, dark: 300 },
        '--ui-text-toned': { light: 900 },
        '--ui-text': { light: 900 },
        '--ui-text-highlighted': { light: 950, dark: 100 },
        '--ui-border': { light: 950, dark: 600 },
        '--ui-border-muted': { light: 400 },
        '--ui-border-accented': { light: 950, dark: 500 },
        '--ui-border-inverted': { light: 500, dark: 50 }
      }
    }
  }
}, {
  id: 'bubblegum',
  name: 'Kẹo bong bóng',
  description: 'Hồng pastel mềm với xám pha hồng tím.',
  doc: {
    palettes: {
      'saturated-mauve': {
        shades: {
          50: 'oklch(96.1% 0.021 325.68)',
          100: 'oklch(92.4% 0.039 325.829)',
          200: 'oklch(88% 0.057 325.83)',
          300: 'oklch(81.2% 0.073 325.398)',
          400: 'oklch(66.1% 0.084 323.292)',
          500: 'oklch(52.4% 0.079 322.443)',
          600: 'oklch(42.7% 0.064 322.128)',
          700: 'oklch(34.6% 0.048 322.004)',
          800: 'oklch(27.4% 0.034 321.983)',
          900: 'oklch(20.7% 0.02 322.028)',
          950: 'oklch(14.5% 0.008 322.12)'
        }
      }
    },
    colors: {
      primary: 'pink',
      secondary: 'violet',
      neutral: 'saturated-mauve'
    },
    radius: 0.375,
    font: { sans: 'Poppins' },
    tokens: {
      light: {
        '--ui-bg': 'var(--ui-color-neutral-50)',
        '--ui-text-inverted': 'var(--ui-color-neutral-50)',
        '--ui-bg-muted': 'var(--ui-color-neutral-100)'
      },
      dark: {
        '--ui-bg-inverted': 'var(--ui-color-neutral-50)',
        '--ui-text-highlighted': 'var(--ui-color-neutral-50)',
        '--ui-border-inverted': 'var(--ui-color-neutral-50)'
      }
    }
  }
}, {
  id: 'parchment',
  name: 'Giấy da',
  description: 'Nền giấy ấm với màu chính đất sét như bìa vải.',
  doc: {
    palettes: {
      clay: {
        shades: {
          50: 'oklch(97.4% 0.009 48.308)',
          100: 'oklch(94.2% 0.019 52.207)',
          200: 'oklch(88.5% 0.036 51.142)',
          300: 'oklch(82.1% 0.058 50.392)',
          400: 'oklch(74.1% 0.094 47.255)',
          500: 'oklch(67.2% 0.131 38.798)',
          600: 'oklch(58.9% 0.138 37.63)',
          700: 'oklch(51.4% 0.123 37.45)',
          800: 'oklch(44.4% 0.103 36.916)',
          900: 'oklch(38.8% 0.086 36.46)',
          950: 'oklch(25.9% 0.054 38.197)'
        }
      },
      parchment: {
        shades: {
          50: 'oklch(98% 0.006 100)',
          100: 'oklch(96.5% 0.011 99)',
          200: 'oklch(93.6% 0.014 97.348)',
          300: 'oklch(85.8% 0.018 100)',
          400: 'oklch(72.1% 0.015 102.54)',
          500: 'oklch(57.8% 0.008 88.877)',
          600: 'oklch(43.2% 0.006 91.526)',
          700: 'oklch(38.2% 0.003 84.572)',
          800: 'oklch(29.3% 0.003 106.588)',
          900: 'oklch(21.7% 0.002 106.561)',
          950: 'oklch(14.6% 0 0)'
        }
      }
    },
    colors: {
      primary: 'clay',
      neutral: 'parchment'
    },
    radius: 0.375,
    font: { sans: 'DM Sans', serif: 'Source Serif 4' },
    tokens: {
      light: {
        '--ui-bg': 'var(--ui-color-neutral-100)',
        '--ui-bg-muted': 'var(--ui-color-neutral-200)',
        '--ui-bg-elevated': 'var(--ui-color-neutral-200)',
        '--ui-bg-accented': 'var(--ui-color-neutral-300)',
        '--ui-border': 'var(--ui-color-neutral-300)',
        '--ui-border-muted': 'var(--ui-color-neutral-300)',
        '--ui-border-accented': 'var(--ui-color-neutral-400)'
      },
      dark: {
        '--ui-primary': 'var(--ui-color-primary-500)',
        '--ui-bg-accented': 'var(--ui-color-neutral-800)'
      }
    }
  }
}] satisfies ThemePreset[]
