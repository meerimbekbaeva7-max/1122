import React from 'react';
import {AbsoluteFill, Audio, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import type {Timeline, Scene, Title, Subtitle, EndCard} from './types';

// Instagram Reels safe zone: buttons on the right, caption + nickname at the bottom, header at the top
export const SAFE = {left: 60, right: 1080 - 150, top: 230, bottom: 1920 - 420};
const XFADE = 0.45; // seconds of cross-fade between photos

const fontFaces = `
@font-face{font-family:'ReelBlack';src:url('${staticFile('fonts/InterDisplay-Black.otf')}')}
@font-face{font-family:'ReelBold';src:url('${staticFile('fonts/InterDisplay-ExtraBold.otf')}')}
@font-face{font-family:'ReelText';src:url('${staticFile('fonts/Inter-SemiBold.otf')}')}`;

const Photo: React.FC<{s: Scene; first: boolean}> = ({s, first}) => {
  const frame = useCurrentFrame(); const {fps} = useVideoConfig();
  const len = (s.end - s.start + XFADE) * fps; const p = Math.min(1, frame / len);
  const e = Easing.inOut(Easing.quad)(p);
  const m = s.motion || 'in';
  const scale = m === 'out' ? 1.14 - 0.12 * e : 1.02 + 0.12 * e;
  const tx = m === 'left' ? 40 - 80 * e : m === 'right' ? -40 + 80 * e : 0;
  const ty = m === 'up' ? 50 - 100 * e : 0;
  const op = first ? 1 : interpolate(frame, [0, XFADE * fps], [0, 1], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{opacity: op, overflow: 'hidden'}}>
      <Img src={staticFile(s.src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: `50% ${(s.focusY ?? 0.5) * 100}%`, transform: `translate(${tx}px,${ty}px) scale(${scale})`}} />
    </AbsoluteFill>
  );
};

// headline: each word pops in exactly when the voice says it
const TitleView: React.FC<{t: Title; brand: string}> = ({t, brand}) => {
  const frame = useCurrentFrame(); const {fps} = useVideoConfig(); const now = frame / fps + (t.words[0]?.start || 0);
  const out = interpolate(now, [t.end - 0.25, t.end], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const top = t.pos === 'center' ? 760 : SAFE.top + 40;
  return (
    <div style={{position: 'absolute', left: SAFE.left, width: SAFE.right - SAFE.left, top, display: 'flex', flexWrap: 'wrap', gap: '6px 18px', opacity: out}}>
      {t.words.map((w, i) => {
        const k = spring({frame: Math.round((now - w.start) * fps), fps, config: {damping: 14, stiffness: 180}});
        if (now < w.start) return null;
        return <span key={i} style={{fontFamily: 'ReelBlack', fontSize: 92, lineHeight: 1.05, color: i === t.words.length - 1 ? (t.color || brand) : '#fff',
          transform: `translateY(${(1 - k) * 40}px) scale(${0.9 + 0.1 * k})`, opacity: k, textShadow: '0 4px 24px rgba(0,0,0,.55), 0 2px 4px rgba(0,0,0,.6)', letterSpacing: '-0.02em'}}>{w.text}</span>;
      })}
    </div>
  );
};

// subtitles: the current phrase, the word being spoken highlighted
const SubView: React.FC<{s: Subtitle; brand: string}> = ({s, brand}) => {
  const frame = useCurrentFrame(); const {fps} = useVideoConfig(); const now = frame / fps + s.start;
  return (
    <div style={{position: 'absolute', left: SAFE.left, width: SAFE.right - SAFE.left, top: SAFE.bottom - 170, display: 'flex', justifyContent: 'center'}}>
      <div style={{background: 'rgba(10,10,12,.62)', borderRadius: 22, padding: '14px 26px', fontFamily: 'ReelBold', fontSize: 50, lineHeight: 1.2, color: '#fff', textAlign: 'center', maxWidth: '100%'}}>
        {s.words.map((w, i) => <span key={i} style={{color: now >= w.start && now < w.end + 0.08 ? brand : '#fff'}}>{w.text}{i < s.words.length - 1 ? ' ' : ''}</span>)}
      </div>
    </div>
  );
};

const EndView: React.FC<{e: EndCard; brand: string}> = ({e, brand}) => {
  const frame = useCurrentFrame(); const {fps} = useVideoConfig();
  const fly = spring({frame: frame - 4, fps, config: {damping: 12, stiffness: 90}});
  const txt = spring({frame: frame - 16, fps, config: {damping: 16}});
  const bgIn = interpolate(frame, [0, 10], [0, 1], {extrapolateRight: 'clamp'});
  const accent = e.accent || brand;
  return (
    <AbsoluteFill style={{opacity: bgIn, background: e.bgColor || '#f3ede2'}}>
      {e.bg ? <Img src={staticFile(e.bg)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /> : null}
      {e.logo ? <Img src={staticFile(e.logo)} style={{position: 'absolute', top: SAFE.top, left: '50%', width: 300, transform: 'translateX(-50%)', opacity: txt}} /> : null}
      {e.product ? <Img src={staticFile(e.product)} style={{position: 'absolute', left: '50%', top: 470, width: 640, transform: `translate(-50%, ${(1 - fly) * 900}px) rotate(${(1 - fly) * -12}deg)`, filter: 'drop-shadow(0 40px 50px rgba(0,0,0,.35))'}} /> : null}
      <div style={{position: 'absolute', left: SAFE.left, width: SAFE.right - SAFE.left, top: SAFE.bottom - 330, textAlign: 'center', opacity: txt, transform: `translateY(${(1 - txt) * 40}px)`}}>
        <div style={{display: 'inline-block', background: accent, color: '#fff', fontFamily: 'ReelBlack', fontSize: 76, padding: '18px 40px', borderRadius: 28, boxShadow: '0 12px 30px rgba(0,0,0,.25)'}}>{e.cta}</div>
        {e.sub ? <div style={{marginTop: 22, fontFamily: 'ReelBold', fontSize: 46, color: e.subColor || '#1d1d1f'}}>{e.sub}</div> : null}
      </div>
    </AbsoluteFill>
  );
};

export const Reel: React.FC<Timeline> = (t) => {
  const {fps} = useVideoConfig(); const brand = t.brandColor || '#f2a20c';
  const F = (s: number) => Math.round(s * fps);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <style>{fontFaces}</style>
      {t.scenes.map((s, i) => (
        <Sequence key={'s' + i} from={F(s.start)} durationInFrames={Math.max(1, F(s.end - s.start + (i < t.scenes.length - 1 ? XFADE : 0)))}>
          <Photo s={s} first={i === 0} />
        </Sequence>
      ))}
      {/* soft dark gradient so white text stays readable */}
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,.45) 0%, rgba(0,0,0,0) 28%, rgba(0,0,0,0) 62%, rgba(0,0,0,.5) 100%)'}} />
      {(t.titles || []).map((ti, i) => ti.words.length ? (
        <Sequence key={'t' + i} from={F(ti.words[0].start)} durationInFrames={Math.max(1, F(ti.end - ti.words[0].start))}><TitleView t={ti} brand={brand} /></Sequence>) : null)}
      {(t.subtitles || []).map((su, i) => (
        <Sequence key={'u' + i} from={F(su.start)} durationInFrames={Math.max(1, F(su.end - su.start))}><SubView s={su} brand={brand} /></Sequence>))}
      {t.end ? <Sequence from={F(t.end.start)}><EndView e={t.end} brand={brand} /></Sequence> : null}
      {t.audio ? <Audio src={staticFile(t.audio)} /> : null}
      {t.safeZone ? <div style={{position: 'absolute', left: SAFE.left, top: SAFE.top, width: SAFE.right - SAFE.left, height: SAFE.bottom - SAFE.top, border: '6px solid red', boxSizing: 'border-box'}} /> : null}
    </AbsoluteFill>
  );
};
