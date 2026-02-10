import { create } from 'zustand';

type ThemeMode = 'light' | 'dark' | 'system';

interface UiState {
  themeMode: ThemeMode;
  setThemeMode: (mode: ThemeMode) => void;
}

export const useUiStore = create<UiState>((set) => ({
  themeMode: 'system',
  setThemeMode: (themeMode) => set({ themeMode })
}));
