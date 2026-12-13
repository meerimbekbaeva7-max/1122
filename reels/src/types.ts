// Timeline produced by scripts/build_timeline.py (all times in seconds, paths relative to public/)
export type Word = {text: string; start: number; end: number};
export type Scene = {src: string; start: number; end: number; motion?: 'in' | 'out' | 'left' | 'right' | 'up'; focusY?: number};
export type Title = {words: Word[]; end: number; pos?: 'top' | 'center'; color?: string};
export type Subtitle = {words: Word[]; start: number; end: number};
export type EndCard = {start: number; bg?: string; bgColor?: string; product?: string; logo?: string; cta: string; sub?: string; accent?: string; subColor?: string};
export type Timeline = {
  duration: number; audio?: string; music?: string;
  scenes: Scene[]; titles?: Title[]; subtitles?: Subtitle[]; end?: EndCard;
  brandColor?: string; safeZone?: boolean;
};
