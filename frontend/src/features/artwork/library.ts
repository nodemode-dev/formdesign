export interface DrawingResult { svg: string; doc: unknown }

export interface DrawingFonts { families(): string[]; stylesOf(family: string): string[]; aliasesOf(family: string): string }

export interface DrawingOptions {
  svg?: string;
  doc?: unknown;
  width: number;
  height: number;
  unit?: string;
  language?: string;
  fonts?: DrawingFonts;
  storagePrefix?: string;
  onDone(result: DrawingResult): void;
  onCancel(): void;
}

export interface DrawingEditor {
  destroy(): void;
  readonly engine: {
    undo(): boolean;
    redo(): boolean;
    copy(): unknown;
    cut(): unknown;
    paste(): unknown;
    selectAll(): void;
    readonly current: { readonly history: { readonly canUndo: boolean } } | null;
  };
}

export type OpenDrawing = (host: HTMLElement, options: DrawingOptions) => DrawingEditor;

const EDITOR = import.meta.glob<{ openVectorEditor: OpenDrawing }>('@formai/vector/ui/kit/embed.ts');
const STYLES = import.meta.glob('@formai/vector/ui/kit/embed.css');

let opener: Promise<OpenDrawing | null> | null = null;

export function loadDrawing(): Promise<OpenDrawing | null> {
  opener ??= Promise.all([...Object.values(EDITOR), ...Object.values(STYLES)].map((load) => load())).then((parts) => {
    const found = parts.find((p): p is { openVectorEditor: OpenDrawing } => typeof (p as { openVectorEditor?: unknown })?.openVectorEditor === 'function');
    return found?.openVectorEditor ?? null;
  }).catch((err) => { opener = null; throw err; });
  return opener;
}
